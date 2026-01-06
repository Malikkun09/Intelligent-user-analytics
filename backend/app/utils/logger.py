import logging
import sys
from datetime import datetime


def setup_logger(name: str = "app"):
    """Configure application logger"""
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(log_format))
    logger.addHandler(handler)

    return logger


logger = setup_logger()
