# AgentCore Gateway Tools Infrastructure

# Secrets for external system credentials
resource "aws_secretsmanager_secret" "salesforce" {
  name = "agentcore-gateway/salesforce-credentials-${var.environment}"
  
  tags = merge(local.common_tags, {
    Connector = "salesforce"
  })
}

resource "aws_secretsmanager_secret" "confluence" {
  name = "agentcore-gateway/confluence-credentials-${var.environment}"
  
  tags = merge(local.common_tags, {
    Connector = "confluence"
  })
}

resource "aws_secretsmanager_secret" "servicenow" {
  name = "agentcore-gateway/servicenow-credentials-${var.environment}"
  
  tags = merge(local.common_tags, {
    Connector = "servicenow"
  })
}

resource "aws_secretsmanager_secret" "billing" {
  name = "agentcore-gateway/billing-mtls-cert-${var.environment}"
  
  tags = merge(local.common_tags, {
    Connector = "billing"
  })
}

# IAM Role for Gateway Connectors
resource "aws_iam_role" "gateway_connector" {
  name = "agentcore-gateway-connector-${var.environment}"
  
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "bedrock.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
  
  tags = local.common_tags
}

# Secrets Manager Access Policy
resource "aws_iam_role_policy" "gateway_secrets" {
  name = "secrets-access"
  role = aws_iam_role.gateway_connector.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "SecretsManagerAccess"
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue",
          "secretsmanager:DescribeSecret"
        ]
        Resource = [
          aws_secretsmanager_secret.salesforce.arn,
          aws_secretsmanager_secret.confluence.arn,
          aws_secretsmanager_secret.servicenow.arn,
          aws_secretsmanager_secret.billing.arn
        ]
      }
    ]
  })
}

# CloudWatch Logs Policy
resource "aws_iam_role_policy" "gateway_logs" {
  name = "cloudwatch-logs"
  role = aws_iam_role.gateway_connector.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "CloudWatchLogs"
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogGroups",
          "logs:DescribeLogStreams"
        ]
        Resource = "arn:aws:logs:${var.aws_region}:${local.account_id}:log-group:/aws/agentcore/gateway/*"
      }
    ]
  })
}

# VPC Network Access Policy
resource "aws_iam_role_policy" "gateway_vpc" {
  name = "vpc-access"
  role = aws_iam_role.gateway_connector.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "VPCNetworkAccess"
        Effect = "Allow"
        Action = [
          "ec2:CreateNetworkInterface",
          "ec2:DescribeNetworkInterfaces",
          "ec2:DeleteNetworkInterface",
          "ec2:AssignPrivateIpAddresses",
          "ec2:UnassignPrivateIpAddresses",
          "ec2:DescribeVpcEndpoints",
          "ec2:DescribeSubnets",
          "ec2:DescribeSecurityGroups"
        ]
        Resource = "*"
      }
    ]
  })
}

# Lambda Invoke Policy (for validation tools)
resource "aws_iam_role_policy" "gateway_lambda" {
  name = "lambda-invoke"
  role = aws_iam_role.gateway_connector.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "LambdaInvoke"
        Effect = "Allow"
        Action = [
          "lambda:InvokeFunction"
        ]
        Resource = [
          "arn:aws:lambda:${var.aws_region}:${local.account_id}:function:security-validation-*",
          "arn:aws:lambda:${var.aws_region}:${local.account_id}:function:agentcore-gateway-*"
        ]
      }
    ]
  })
}

# KMS Decrypt Policy (for encrypted secrets)
resource "aws_iam_role_policy" "gateway_kms" {
  name = "kms-decrypt"
  role = aws_iam_role.gateway_connector.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "KMSDecrypt"
        Effect = "Allow"
        Action = [
          "kms:Decrypt",
          "kms:GenerateDataKey"
        ]
        Resource = "*"
        Condition = {
          StringEquals = {
            "kms:ViaService" = "secretsmanager.${var.aws_region}.amazonaws.com"
          }
        }
      }
    ]
  })
}

# CloudWatch Log Groups for Gateway Connectors
resource "aws_cloudwatch_log_group" "gateway_salesforce" {
  name              = "/aws/agentcore/gateway/salesforce-${var.environment}"
  retention_in_days = var.log_retention_days
  
  tags = merge(local.common_tags, {
    Connector = "salesforce"
  })
}

resource "aws_cloudwatch_log_group" "gateway_confluence" {
  name              = "/aws/agentcore/gateway/confluence-${var.environment}"
  retention_in_days = var.log_retention_days
  
  tags = merge(local.common_tags, {
    Connector = "confluence"
  })
}

resource "aws_cloudwatch_log_group" "gateway_billing" {
  name              = "/aws/agentcore/gateway/billing-${var.environment}"
  retention_in_days = var.log_retention_days
  
  tags = merge(local.common_tags, {
    Connector = "billing"
  })
}

resource "aws_cloudwatch_log_group" "gateway_servicenow" {
  name              = "/aws/agentcore/gateway/servicenow-${var.environment}"
  retention_in_days = var.log_retention_days
  
  tags = merge(local.common_tags, {
    Connector = "servicenow"
  })
}

resource "aws_cloudwatch_log_group" "gateway_validation" {
  name              = "/aws/agentcore/gateway/validation-${var.environment}"
  retention_in_days = var.log_retention_days
  
  tags = merge(local.common_tags, {
    Connector = "validation"
  })
}

# Security Group for Gateway Connectors
resource "aws_security_group" "gateway_connector" {
  name        = "agentcore-gateway-connector-${var.environment}"
  description = "Security group for AgentCore Gateway connectors"
  vpc_id      = aws_vpc.main.id
  
  # Outbound HTTPS to external systems
  egress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS to external systems"
  }
  
  # Outbound to VPC endpoints
  egress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
    description = "HTTPS to VPC endpoints"
  }
  
  tags = merge(local.common_tags, {
    Name = "agentcore-gateway-connector-sg-${var.environment}"
  })
}

# Outputs
output "gateway_connector_role_arn" {
  description = "Gateway connector IAM role ARN"
  value       = aws_iam_role.gateway_connector.arn
}

output "gateway_secrets" {
  description = "Gateway secrets ARNs"
  value = {
    salesforce = aws_secretsmanager_secret.salesforce.arn
    confluence = aws_secretsmanager_secret.confluence.arn
    servicenow = aws_secretsmanager_secret.servicenow.arn
    billing    = aws_secretsmanager_secret.billing.arn
  }
}

output "gateway_log_groups" {
  description = "Gateway CloudWatch log groups"
  value = {
    salesforce = aws_cloudwatch_log_group.gateway_salesforce.name
    confluence = aws_cloudwatch_log_group.gateway_confluence.name
    billing    = aws_cloudwatch_log_group.gateway_billing.name
    servicenow = aws_cloudwatch_log_group.gateway_servicenow.name
    validation = aws_cloudwatch_log_group.gateway_validation.name
  }
}

output "gateway_security_group_id" {
  description = "Gateway connector security group ID"
  value       = aws_security_group.gateway_connector.id
}
