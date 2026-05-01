# DynamoDB Table for AgentCore Memory Module

resource "aws_dynamodb_table" "agent_memory" {
  name           = "security-agent-memory-${var.environment}"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "pk"
  range_key      = "sk"
  
  attribute {
    name = "pk"
    type = "S"
  }
  
  attribute {
    name = "sk"
    type = "S"
  }
  
  attribute {
    name = "session_id"
    type = "S"
  }
  
  attribute {
    name = "customer_id"
    type = "S"
  }
  
  # Global Secondary Index for session queries
  global_secondary_index {
    name            = "session-index"
    hash_key        = "session_id"
    range_key       = "sk"
    projection_type = "ALL"
  }
  
  # Global Secondary Index for customer queries
  global_secondary_index {
    name            = "customer-index"
    hash_key        = "customer_id"
    range_key       = "sk"
    projection_type = "ALL"
  }
  
  # TTL for automatic cleanup
  ttl {
    attribute_name = "ttl"
    enabled        = true
  }
  
  # Point-in-time recovery
  point_in_time_recovery {
    enabled = true
  }
  
  # Server-side encryption
  server_side_encryption {
    enabled = true
  }
  
  tags = merge(local.common_tags, {
    Name = "security-agent-memory-${var.environment}"
  })
}

output "memory_table_name" {
  description = "DynamoDB table name for agent memory"
  value       = aws_dynamodb_table.agent_memory.name
}

output "memory_table_arn" {
  description = "DynamoDB table ARN for agent memory"
  value       = aws_dynamodb_table.agent_memory.arn
}
