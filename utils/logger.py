import logging
import os
import sys


def setup_logger(file_name: str):
    """
    Sets up a logger for a specific file with both file and console handlers.
    """
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    # Above line builds a path for the log directory relative to the current script
    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(log_dir, f"{file_name}_logs.log")

    logger = logging.getLogger(file_name)
    logger.setLevel(logging.INFO)

    if not logger.hasHandlers():
        formatter = logging.Formatter("%(asctime)s:%(levelname)s:%(name)s:%(message)s")

        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
    
    return logger