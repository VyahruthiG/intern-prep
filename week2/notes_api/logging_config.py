import logging
import os

import config

LOG_FILE = os.path.join(os.path.dirname(__file__), "app.log")


def setup_logging():
    logger = logging.getLogger("notes_api")
    if logger.handlers:
        return logger

    logger.setLevel(config.LOG_LEVEL)
    logger.propagate = False

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger