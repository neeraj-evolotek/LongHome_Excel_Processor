# file name : excel_processor_modules\precheck\precheck_module.py

import os
import pandas as pd
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("precheck")

# Default expected mandatory columns for standard data files
REQUIRED_COLUMNS = ["Company Code", "File Number", "Full Name", "Total Pay"]


def file_size_check(file_path: str, max_size_mb: int = 50):
    """Check if file size is within the limit."""
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > max_size_mb:
        raise ValueError(
            f"File '{file_path}' is too large ({size_mb:.2f} MB > {max_size_mb} MB)."
        )
    logger.info(f"File size OK: {file_path} ({size_mb:.2f} MB)")


def header_check(df: pd.DataFrame, file_name: str, required_columns=None):
    """
    Check if required headers exist.
    Args:
        df (pd.DataFrame): DataFrame to check (already loaded with correct headers).
        file_name (str): File name for logging.
        required_columns (list, optional): Custom columns to validate.
    """
    columns_to_check = required_columns if required_columns else REQUIRED_COLUMNS
    # Case-insensitive check against the DataFrame columns
    df_cols_lower = {c.strip().lower() for c in df.columns}
    missing_cols = [col for col in columns_to_check if col.strip().lower() not in df_cols_lower]
    if missing_cols:
        raise ValueError(f"Missing required columns in {file_name}: {missing_cols}")
    logger.info(f"Header check passed for {file_name}")


def duplicate_column_check(df: pd.DataFrame, file_name: str):
    """Check for duplicate column names."""
    duplicated_cols = df.columns[df.columns.duplicated()].tolist()
    if duplicated_cols:
        raise ValueError(f"Duplicate columns found in {file_name}: {duplicated_cols}")
    logger.info(f"No duplicate column names in {file_name}")


def duplicate_row_check(df: pd.DataFrame, file_name: str):
    """Check for duplicate rows within the same file."""
    dup_rows = df[df.duplicated()]
    if not dup_rows.empty:
        logger.warning(f"{len(dup_rows)} duplicate rows found in {file_name}")
    else:
        logger.info(f"No duplicate rows found in {file_name}")


def run_prechecks(file_path: str, df: pd.DataFrame, required_columns=None):
    """
    Run all prechecks on a single Excel file.

    Args:
        file_path (str): Path of the Excel file.
        df (pd.DataFrame): Loaded DataFrame.
        required_columns (list, optional): Custom header requirements.
    """
    file_name = os.path.basename(file_path)
    logger.info(f"--- Running prechecks for {file_name} ---")

    # 1. File size check
    file_size_check(file_path)

    # 2. Header check (default or custom)
    header_check(df, file_name, required_columns)

    # 3. Duplicate column names
    duplicate_column_check(df, file_name)

    # 4. Duplicate rows
    duplicate_row_check(df, file_name)

    logger.info(f"All prechecks passed for {file_name}\n")