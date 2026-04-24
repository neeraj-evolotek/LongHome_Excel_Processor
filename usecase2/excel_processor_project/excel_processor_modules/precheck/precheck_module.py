import os
import pandas as pd
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("precheck")

REQUIRED_HEADERS_TYPE1 = [
    "Position ID", "Name", "Market", "Status",
    "Training Pay", "Graduation Bonus", "Gas Bonus"
]

REQUIRED_HEADERS_EMP_CENSUS = [
    "Full Name", "Position ID", "Position Status", "Location"
]


def file_size_check(file_path: str, max_size_mb: int = 50):
    """Check if file size is within the allowed limit."""
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > max_size_mb:
        raise ValueError(
            f"File '{os.path.basename(file_path)}' is too large "
            f"({size_mb:.2f} MB > {max_size_mb} MB)."
        )
    logger.info(f"✅ File size OK: {file_path} ({size_mb:.2f} MB)")


def missing_column_check(df: pd.DataFrame, required: list, file_label: str):
    """
    Verifies all required columns are present (case-insensitive).
    Raises ValueError with clear message if any are missing.
    """
    actual_lower = {c.strip().lower(): c for c in df.columns}
    missing = [c for c in required if c.strip().lower() not in actual_lower]
    if missing:
        raise ValueError(
            f"Missing required column(s) in {file_label}: {missing}. "
            f"Please fix your file and try again."
        )
    logger.info(f"✅ All required columns present in {file_label}")


def duplicate_column_check(df: pd.DataFrame, file_label: str):
    """Check for duplicate column names."""
    duplicated_cols = df.columns[df.columns.duplicated()].tolist()
    if duplicated_cols:
        raise ValueError(f"Duplicate columns found in {file_label}: {duplicated_cols}")
    logger.info(f"✅ No duplicate column names in {file_label}")


def duplicate_row_check(df: pd.DataFrame, file_label: str):
    """Log any duplicate rows found (warning only, does not stop processing)."""
    dup_rows = df[df.duplicated()]
    if not dup_rows.empty:
        logger.warning(f"⚠️ {len(dup_rows)} duplicate rows found in {file_label}")
    else:
        logger.info(f"✅ No duplicate rows found in {file_label}")


def run_prechecks_type1(file_path: str, df: pd.DataFrame):
    """Runs all prechecks for File Type 1. Raises on any failure."""
    file_name = os.path.basename(file_path)
    logger.info(f"--- Running prechecks for {file_name} (File Type 1) ---")

    file_size_check(file_path)
    missing_column_check(df, REQUIRED_HEADERS_TYPE1, "File Type 1")
    duplicate_column_check(df, "File Type 1")
    duplicate_row_check(df, "File Type 1")

    logger.info(f"✅ All prechecks passed for {file_name}\n")


def run_prechecks_emp_census(file_path: str, df: pd.DataFrame):
    """Runs all prechecks for Employee Census file. Raises on any failure."""
    file_name = os.path.basename(file_path)
    logger.info(f"--- Running prechecks for {file_name} (Employee Census) ---")

    file_size_check(file_path)
    missing_column_check(df, REQUIRED_HEADERS_EMP_CENSUS, "Employee Census")
    duplicate_column_check(df, "Employee Census")
    duplicate_row_check(df, "Employee Census")

    logger.info(f"✅ All prechecks passed for {file_name}\n")