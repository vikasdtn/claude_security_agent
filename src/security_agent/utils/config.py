"""Configuration utilities."""

import os
import json
from typing import Dict, Any, Optional


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from file or environment.
    
    Args:
        config_path: Optional path to config file
        
    Returns:
        Configuration dictionary
    """
    config = get_env_config()
    
    if config_path and os.path.exists(config_path):
        with open(config_path, "r") as f:
            file_config = json.load(f)
            config.update(file_config)
    
    return config


def get_env_config() -> Dict[str, Any]:
    """
    Get configuration from environment variables.
    
    Returns:
        Configuration dictionary from environment
    """
    return {
        "model_id": os.getenv(
            "BEDROCK_MODEL_ID",
            "anthropic.claude-3-5-sonnet-20241022-v2:0"
        ),
        "aws_region": os.getenv("AWS_REGION", "us-east-1"),
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "agentcore_gateway_url": os.getenv("AGENTCORE_GATEWAY_URL", ""),
        "memory_table": os.getenv("MEMORY_TABLE", "security-agent-memory"),
    }
