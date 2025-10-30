import os
import pandas as pd
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("precheck")

# Expected headers
REQUIRED_HEADERS_TYPE1 = [
    "Position ID", "Name", "Market", "Status",
    "Training Pay", "Graduation Bonus", "Gas Bonus"
]

REQUIRED_HEADERS_EMP_STATUS = [
    "Full Name", "Position ID", "Position Status"
]


def file_size_check(file_path: str, max_size_mb: int = 50):
    """Check if file size is within the allowed limit."""
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > max_size_mb:
        raise ValueError(
            f"❌ File '{file_path}' is too large ({size_mb:.2f} MB > {max_size_mb} MB)."
        )
    logger.info(f"✅ File size OK: {file_path} ({size_mb:.2f} MB)")


def header_check_type1(file_path: str):
    """
    Validates headers for File Type 1.
    Reads the 'Current' sheet and checks row 2 for header names.
    """
    try:
        # Read only header row (row index 1 → second row)
        df_header = pd.read_excel(
            file_path, sheet_name="Current", header=1, nrows=0, engine="openpyxl"
        )
        actual_headers = list(df_header.columns)
        missing_cols = [col for col in REQUIRED_HEADERS_TYPE1 if col not in actual_headers]
        if missing_cols:
            raise ValueError(f"❌ Missing required columns in File Type 1: {missing_cols}")
        logger.info("✅ Header check passed for File Type 1 (sheet 'Current', row 2)")
    except Exception as e:
        raise RuntimeError(f"Failed to validate headers for File Type 1: {e}")


def header_check_emp_status(df: pd.DataFrame):
    """Validates headers for Employee Status file."""
    missing_cols = [col for col in REQUIRED_HEADERS_EMP_STATUS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"❌ Missing required columns in Employee Status file: {missing_cols}")
    logger.info("✅ Header check passed for Employee Status file")


def duplicate_column_check(df: pd.DataFrame, file_label: str):
    """Check for duplicate column names."""
    duplicated_cols = df.columns[df.columns.duplicated()].tolist()
    if duplicated_cols:
        raise ValueError(f"❌ Duplicate columns found in {file_label}: {duplicated_cols}")
    logger.info(f"✅ No duplicate column names in {file_label}")


def duplicate_row_check(df: pd.DataFrame, file_label: str):
    """Log any duplicate rows found."""
    dup_rows = df[df.duplicated()]
    if not dup_rows.empty:
        logger.warning(f"⚠️ {len(dup_rows)} duplicate rows found in {file_label}")
    else:
        logger.info(f"✅ No duplicate rows found in {file_label}")


def run_prechecks_type1(file_path: str, df: pd.DataFrame):
    """Runs all prechecks for File Type 1."""
    file_name = os.path.basename(file_path)
    logger.info(f"--- Running prechecks for {file_name} (File Type 1) ---")

    file_size_check(file_path)
    header_check_type1(file_path)
    duplicate_column_check(df, "File Type 1")
    duplicate_row_check(df, "File Type 1")

    logger.info(f"✅ All prechecks passed for {file_name}\n")


def run_prechecks_emp_status(file_path: str, df: pd.DataFrame):
    """Runs all prechecks for Employee Status file."""
    file_name = os.path.basename(file_path)
    logger.info(f"--- Running prechecks for {file_name} (Employee Status) ---")

    file_size_check(file_path)
    header_check_emp_status(df)
    duplicate_column_check(df, "Employee Status")
    duplicate_row_check(df, "Employee Status")

    logger.info(f"✅ All prechecks passed for {file_name}\n")
