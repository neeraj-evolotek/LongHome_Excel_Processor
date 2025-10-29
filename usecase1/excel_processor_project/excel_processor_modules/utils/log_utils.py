import logging
import os

def get_logger(name: str, log_subfolder: str = None):
    """
    Creates and returns a logger that writes to both console and file.

    Args:
        name (str): Logger name (usually module name)
        log_subfolder (str, optional): Folder inside 'logs/' for module-specific logs.
    """
    # Base log directory
    base_log_dir = os.path.join(os.getcwd(), "logs")

    # If subfolder (like usecase_A) is given, use it
    if log_subfolder:
        log_dir = os.path.join(base_log_dir, log_subfolder)
    else:
        log_dir = base_log_dir

    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(log_dir, f"{name}.log")

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers
    if not logger.handlers:
        # File handler
        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter("%(levelname)s: %(message)s")
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    return logger