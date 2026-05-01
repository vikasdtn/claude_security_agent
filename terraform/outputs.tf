# Terraform Outputs

output "deployment_info" {
  description = "Deployment information summary"
  value = {
    environment           = var.environment
    region                = var.aws_region
    vpc_id                = aws_vpc.main.id
    ecr_repository        = aws_ecr_repository.security_agent.repository_url
    memory_table          = aws_dynamodb_table.agent_memory.name
    agentcore_service     = "security-agent-${var.environment}"
    agentcore_endpoint    = "https://security-agent-${var.environment}.agentcore.${var.aws_region}.amazonaws.com"
    agentcore_config      = aws_ssm_parameter.agentcore_config.name
    execution_role_arn    = aws_iam_role.agentcore_execution.arn
  }
}
