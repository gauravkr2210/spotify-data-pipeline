
import logging
from pathlib import Path
from datetime import datetime
import uuid


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Log directory
LOG_DIR = BASE_DIR / "logs"

# Create log directory if it does not exist
LOG_DIR.mkdir(parents=True, exist_ok=True)


# Configure pipeline logger
def setup_logger():

    log_file = LOG_DIR / (
        f"pipeline_{datetime.now():%Y-%m-%d}.log"
    )

    logger = logging.getLogger("spotify_pipeline")

    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )

        # Save logs to file
        file_handler = logging.FileHandler(
            log_file,
            encoding="utf-8"
        )

        file_handler.setFormatter(formatter)

        # Display logs in terminal
        console_handler = logging.StreamHandler()

        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


# Generate unique batch ID
def generate_batch_id():

    return uuid.uuid4()


# Test utility functions
if __name__ == "__main__":

    logger = setup_logger()

    batch_id = generate_batch_id()

    logger.info("Logger initialized successfully")

    logger.info(f"Generated batch ID: {batch_id}")
