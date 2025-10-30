import pandas as pd
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("io_utils")

def load_excel_to_dataframe(file_path: str, sheet_name: str = None, header: int = 0) -> pd.DataFrame:
    """
    Loads an Excel file into a pandas DataFrame while preserving leading zeros
    and ensuring text columns are clean.

    Args:
        file_path (str): Path to Excel file
        sheet_name (str, optional): Name of the sheet to load. Defaults to the first sheet.
        header (int, optional): Row index to use as column headers. Defaults to 0.

    Returns:
        pd.DataFrame
    """
    try:
        # Read all columns as text to preserve formats like "000623"
        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            engine="openpyxl",
            dtype=str,
            header=header
        )

        # If multiple sheets are returned (e.g., sheet_name=None gives dict)
        if isinstance(df, dict):
            # Take the first sheet automatically
            df = next(iter(df.values()))

        # Strip whitespace, carriage returns, and newlines from text columns
        df = df.apply(lambda col: col.str.strip() if col.dtype == "object" else col)

        logger.info(f"✅ Loaded file: {file_path} | Sheet: {sheet_name or 'default'} | Shape: {df.shape}")
        return df

    except Exception as e:
        logger.exception(f"❌ Failed to read Excel file {file_path}: {e}")
        raise RuntimeError(f"Failed to read Excel file {file_path}: {e}")
