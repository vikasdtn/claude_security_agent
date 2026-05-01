# Terraform Variables for Security Agent

variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
  default     = "dev"
  
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "bedrock_model_id" {
  description = "Bedrock model ID for Claude"
  type        = string
  default     = "anthropic.claude-3-5-sonnet-20241022-v2:0"
}

variable "ecr_repository_name" {
  description = "ECR repository name for agent container"
  type        = string
  default     = "security-agent"
}

variable "agent_memory_size" {
  description = "Memory size for agent runtime (MB)"
  type        = number
  default     = 1024
}

variable "agent_timeout" {
  description = "Timeout for agent execution (seconds)"
  type        = number
  default     = 300
}

variable "log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

variable "enable_xray" {
  description = "Enable X-Ray tracing"
  type        = bool
  default     = true
}

variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "private_subnet_cidrs" {
  description = "CIDR blocks for private subnets"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24"]
}

variable "public_subnet_cidrs" {
  description = "CIDR blocks for public subnets"
  type        = list(string)
  default     = ["10.0.101.0/24", "10.0.102.0/24"]
}

variable "acm_certificate_arn" {
  description = "ACM certificate ARN for HTTPS listener (optional - uses self-signed if not provided)"
  type        = string
  default     = ""
}

variable "create_private_dns" {
  description = "Create private Route53 hosted zone for custom DNS"
  type        = bool
  default     = false
}
