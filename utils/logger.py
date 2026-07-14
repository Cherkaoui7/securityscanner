import logging
import sys
from config import LOGS_DIR

def setup_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Console Handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    console_format = logging.Formatter('%(levelname)s - %(message)s')
    ch.setFormatter(console_format)

    # File Handler
    fh = logging.FileHandler(LOGS_DIR / "scanner.log")
    fh.setLevel(logging.DEBUG)
    file_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    fh.setFormatter(file_format)

    if not logger.handlers:
        logger.addHandler(ch)
        logger.addHandler(fh)

    return logger
