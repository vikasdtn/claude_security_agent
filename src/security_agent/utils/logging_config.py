"""Logging configuration."""

import logging
import sys
from typing import Optional


def setup_logging(level: Optional[str] = None) -> logging.Logger:
    """
    Setup logging configuration.
    
    Args:
        level: Log level string (DEBUG, INFO, WARNING, ERROR)
        
    Returns:
        Configured logger
    """
    log_level = getattr(logging, (level or "INFO").upper(), logging.INFO)
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
        ]
    )
    
    # Get security agent logger
    logger = logging.getLogger("security_agent")
    logger.setLevel(log_level)
    
    return logger
