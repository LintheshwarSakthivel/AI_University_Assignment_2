import logging
import sys

def setup_logging():
    """
    Configures the root logger for the application.
    
    This setup provides a standardized format for log messages and directs
    them to the standard output.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - [%(name)s] - %(message)s",
        stream=sys.stdout,
    )
    # Suppress overly verbose logs from third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("langchain_community").setLevel(logging.WARNING)

# Get a logger instance for this module
logger = logging.getLogger(__name__)
