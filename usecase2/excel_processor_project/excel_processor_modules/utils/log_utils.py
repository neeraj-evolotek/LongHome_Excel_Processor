# file name : excel_processor_modules\utils\log_utils.py

import logging
import os


APP_NAME = "TrainingGasBonus"


def get_log_dir() -> str:
    """
    Returns the log directory path under the Windows AppData Local folder.
    Falls back to a local logs folder if AppData is not available.
    """
    app_data = os.environ.get("LOCALAPPDATA")  # C:\Users\<user>\AppData\Local
    if app_data:
        log_dir = os.path.join(app_data, APP_NAME, "logs")
    else:
        # Fallback for non-Windows or missing env var
        log_dir = os.path.join(os.getcwd(), "logs")

    os.makedirs(log_dir, exist_ok=True)
    return log_dir


def get_logger(name: str):
    """
    Creates and returns a logger that writes to both console and a log file
    stored in AppData/Local/CallCenterBonus/logs/.
    """
    log_dir = get_log_dir()
    log_file = os.path.join(log_dir, f"{name}.log")

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers on repeated calls
    if not logger.handlers:
        # File handler — writes to AppData
        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        ))
        logger.addHandler(file_handler)

        # Console handler — for developer/debugging convenience
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        logger.addHandler(console_handler)

    return logger