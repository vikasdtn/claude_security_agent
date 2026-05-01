"""Main entry point for Security Agent."""

import json
import sys
from .agent.security_agent import SecurityAgent
from .utils.config import load_config
from .utils.logging_config import setup_logging


def main():
    """Main entry point for CLI usage."""
    logger = setup_logging()
    config = load_config()
    
    logger.info("Starting Security Agent")
    
    # Initialize agent
    agent = SecurityAgent(
        model_id=config.get("model_id"),
        region=config.get("aws_region"),
    )
    
    # Read input from stdin if available
    if not sys.stdin.isatty():
        input_data = sys.stdin.read()
        try:
            payload = json.loads(input_data)
            result = agent.process_request(payload)
            print(json.dumps(result, indent=2))
        except json.JSONDecodeError:
            print(json.dumps({"error": "Invalid JSON input"}))
            sys.exit(1)
    else:
        print("Security Agent initialized. Provide JSON payload via stdin.")
        print("Example: echo '{\"mode\": \"intent_verification\", ...}' | python -m security_agent")


if __name__ == "__main__":
    main()
