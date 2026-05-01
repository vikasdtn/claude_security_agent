#!/bin/bash
# Deploy Security Agent to AWS AgentCore Runtime
# This script deploys the containerized agent to AgentCore managed service

set -e

ENVIRONMENT=${1:-dev}
AWS_REGION=${2:-us-east-1}

echo "Deploying Security Agent to AgentCore Runtime"
echo "Environment: $ENVIRONMENT"
echo "Region: $AWS_REGION"

# Get configuration from SSM
CONFIG_PARAM="/agentcore/security-agent/${ENVIRONMENT}/runtime-config"
echo "Fetching AgentCore configuration from: $CONFIG_PARAM"

CONFIG=$(aws ssm get-parameter \
  --name "$CONFIG_PARAM" \
  --with-decryption \
  --region "$AWS_REGION" \
  --query 'Parameter.Value' \
  --output text)

# Parse configuration
SERVICE_NAME=$(echo "$CONFIG" | jq -r '.service_name')
CONTAINER_IMAGE=$(echo "$CONFIG" | jq -r '.container_image')
DESIRED_COUNT=$(echo "$CONFIG" | jq -r '.desired_count')
CPU=$(echo "$CONFIG" | jq -r '.cpu')
MEMORY=$(echo "$CONFIG" | jq -r '.memory')
EXECUTION_ROLE=$(echo "$CONFIG" | jq -r '.execution_role_arn')
TASK_ROLE=$(echo "$CONFIG" | jq -r '.task_role_arn')
TARGET_GROUP=$(echo "$CONFIG" | jq -r '.load_balancer.target_group_arn')

echo "Service Name: $SERVICE_NAME"
echo "Container Image: $CONTAINER_IMAGE"
echo "Desired Count: $DESIRED_COUNT"

# Deploy to AgentCore Runtime using AWS CLI
# Note: This uses the AgentCore service API (hypothetical - adjust based on actual AWS service)
echo "Deploying container to AgentCore Runtime..."

# Create or update AgentCore service
aws agentcore create-service \
  --service-name "$SERVICE_NAME" \
  --container-image "$CONTAINER_IMAGE" \
  --cpu "$CPU" \
  --memory "$MEMORY" \
  --desired-count "$DESIRED_COUNT" \
  --execution-role-arn "$EXECUTION_ROLE" \
  --task-role-arn "$TASK_ROLE" \
  --target-group-arn "$TARGET_GROUP" \
  --vpc-configuration "$(echo "$CONFIG" | jq -c '.vpc_configuration')" \
  --environment-variables "$(echo "$CONFIG" | jq -c '.environment_variables')" \
  --log-configuration "$(echo "$CONFIG" | jq -c '.log_configuration')" \
  --region "$AWS_REGION" \
  2>/dev/null || \
aws agentcore update-service \
  --service-name "$SERVICE_NAME" \
  --container-image "$CONTAINER_IMAGE" \
  --desired-count "$DESIRED_COUNT" \
  --region "$AWS_REGION"

echo "Waiting for service to become stable..."
aws agentcore wait service-stable \
  --service-name "$SERVICE_NAME" \
  --region "$AWS_REGION"

echo "✓ AgentCore deployment complete!"
echo ""
echo "Service Name: $SERVICE_NAME"
echo "Service Endpoint: https://${SERVICE_NAME}.agentcore.${AWS_REGION}.amazonaws.com"
