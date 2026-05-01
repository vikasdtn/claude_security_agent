# AWS AgentCore Runtime Configuration
# AgentCore is a managed containerized runtime service for deploying custom agents
# Provides direct HTTPS endpoint for agent invocation

# Security Group for AgentCore Runtime Containers
resource "aws_security_group" "agentcore" {
  name        = "security-agent-agentcore-${var.environment}"
  description = "Security group for AgentCore runtime containers"
  vpc_id      = aws_vpc.main.id
  
  # Inbound HTTPS from VPC
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
    description = "HTTPS for AgentCore invocations"
  }
  
  # Outbound to AWS services
  egress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS for AWS services"
  }
  
  tags = merge(local.common_tags, {
    Name = "security-agent-agentcore-sg-${var.environment}"
  })
}

# CloudWatch Log Group for AgentCore
resource "aws_cloudwatch_log_group" "agentcore" {
  name              = "/aws/agentcore/security-agent-${var.environment}"
  retention_in_days = var.log_retention_days
  
  tags = local.common_tags
}

# SSM Parameter for AgentCore Runtime Configuration
resource "aws_ssm_parameter" "agentcore_config" {
  name  = "/agentcore/security-agent/${var.environment}/runtime-config"
  type  = "SecureString"
  value = jsonencode({
    service_name       = "security-agent-${var.environment}"
    container_image    = "${aws_ecr_repository.security_agent.repository_url}:latest"
    container_port     = 8080
    desired_count      = var.environment == "prod" ? 2 : 1
    cpu                = 1024
    memory             = var.agent_memory_size
    execution_role_arn = aws_iam_role.agentcore_execution.arn
    task_role_arn      = aws_iam_role.agentcore_execution.arn
    
    vpc_configuration = {
      subnets         = aws_subnet.private[*].id
      security_groups = [aws_security_group.agentcore.id]
      assign_public_ip = false
    }
    
    environment_variables = {
      AWS_REGION       = var.aws_region
      BEDROCK_MODEL_ID = var.bedrock_model_id
      MEMORY_TABLE     = aws_dynamodb_table.agent_memory.name
      LOG_LEVEL        = "INFO"
    }
    
    log_configuration = {
      log_driver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.agentcore.name
        "awslogs-region"        = var.aws_region
        "awslogs-stream-prefix" = "agentcore"
      }
    }
    
    health_check = {
      path                = "/health"
      interval_seconds    = 30
      timeout_seconds     = 5
      healthy_threshold   = 2
      unhealthy_threshold = 3
    }
  })
  
  tags = local.common_tags
}

# VPC Endpoint for Bedrock Runtime
resource "aws_vpc_endpoint" "bedrock_runtime" {
  vpc_id              = aws_vpc.main.id
  service_name        = "com.amazonaws.${var.aws_region}.bedrock-runtime"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = aws_subnet.private[*].id
  security_group_ids  = [aws_security_group.agentcore.id]
  private_dns_enabled = true
  
  tags = merge(local.common_tags, {
    Name = "security-agent-bedrock-runtime-endpoint-${var.environment}"
  })
}

# VPC Endpoint for AgentCore Service (for management API)
resource "aws_vpc_endpoint" "agentcore_service" {
  vpc_id              = aws_vpc.main.id
  service_name        = "com.amazonaws.${var.aws_region}.agentcore"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = aws_subnet.private[*].id
  security_group_ids  = [aws_security_group.agentcore.id]
  private_dns_enabled = true
  
  tags = merge(local.common_tags, {
    Name = "security-agent-agentcore-service-endpoint-${var.environment}"
  })
}

# Route53 Private Hosted Zone (optional - for custom DNS)
resource "aws_route53_zone" "agentcore_private" {
  count = var.create_private_dns ? 1 : 0
  
  name = "agentcore.internal"
  
  vpc {
    vpc_id = aws_vpc.main.id
  }
  
  tags = local.common_tags
}

# Route53 Record for AgentCore Service Endpoint
resource "aws_route53_record" "agentcore" {
  count = var.create_private_dns ? 1 : 0
  
  zone_id = aws_route53_zone.agentcore_private[0].zone_id
  name    = "security-agent-${var.environment}"
  type    = "CNAME"
  ttl     = 300
  
  # Points to AgentCore service endpoint (managed by AWS)
  records = ["security-agent-${var.environment}.agentcore.${var.aws_region}.amazonaws.com"]
}

# Outputs
output "agentcore_service_name" {
  description = "AgentCore service name"
  value       = "security-agent-${var.environment}"
}

output "agentcore_endpoint" {
  description = "AgentCore Runtime HTTPS endpoint (AWS-managed)"
  value       = "https://security-agent-${var.environment}.agentcore.${var.aws_region}.amazonaws.com"
}

output "agentcore_custom_dns" {
  description = "AgentCore custom DNS name (if enabled)"
  value       = var.create_private_dns ? "https://security-agent-${var.environment}.agentcore.internal" : null
}

output "agentcore_security_group_id" {
  description = "AgentCore container security group ID"
  value       = aws_security_group.agentcore.id
}

output "agentcore_config_parameter" {
  description = "AgentCore runtime configuration SSM parameter"
  value       = aws_ssm_parameter.agentcore_config.name
}

output "agentcore_log_group" {
  description = "AgentCore CloudWatch log group"
  value       = aws_cloudwatch_log_group.agentcore.name
}
