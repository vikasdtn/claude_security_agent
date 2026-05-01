"""AWS Lambda/AgentCore handler for Security Agent."""

import json
import logging
from typing import Dict, Any

from .agent.security_agent import SecurityAgent
from .utils.config import get_env_config
from .utils.logging_config import setup_logging

# Initialize logging
logger = setup_logging()

# Initialize agent (singleton for warm starts)
_agent: SecurityAgent = None


def get_agent() -> SecurityAgent:
    """Get or create Security Agent instance."""
    global _agent
    if _agent is None:
        config = get_env_config()
        _agent = SecurityAgent(
            model_id=config["model_id"],
            region=config["aws_region"],
        )
    return _agent


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda/AgentCore handler function.
    
    Args:
        event: Incoming event payload
        context: Lambda/AgentCore context
        
    Returns:
        Response dictionary
    """
    logger.info(f"Received event: {json.dumps(event)[:500]}")
    
    try:
        # Parse body if string
        body = event.get("body", event)
        if isinstance(body, str):
            body = json.loads(body)
        
        # Get agent and process request
        agent = get_agent()
        result = agent.process_request(body)
        
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
            },
            "body": json.dumps(result),
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid JSON payload"}),
        }
    except Exception as e:
        logger.error(f"Handler error: {e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }


# AgentCore runtime entry point
def agentcore_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AgentCore runtime handler.
    
    This is the entry point for AgentCore runtime invocations.
    """
    return handler(event, context)
