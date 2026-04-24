# file name : excel_processor_modules\utils\io_utils.py

import pandas as pd
import openpyxl
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("io_utils")

# Required columns for standard input files (case-insensitive matching)
INPUT_REQUIRED_COLUMNS = ["Company Code", "File Number", "Full Name", "Total Pay"]

# Required columns for employee census file (case-insensitive matching)
CENSUS_REQUIRED_COLUMNS = ["Position ID", "Full Name", "Position Status"]

MAX_INPUT_SHEETS = 5  # Cap only for input files; census file scans all visible sheets


def _get_visible_sheet_names(file_path: str) -> list:
    """
    Returns only the names of visible (unhidden) sheets in the workbook.
    Skips sheets with sheet_state 'hidden' or 'veryHidden'.

    Args:
        file_path (str): Path to Excel file.
    Returns:
        list: Names of visible sheets in their original order.
    """
    wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
    visible = [ws.title for ws in wb.worksheets if ws.sheet_state == "visible"]
    wb.close()
    return visible


def _normalize_col(col: str) -> str:
    """Lowercase and strip a column name for case-insensitive comparison."""
    return col.strip().lower()


def _find_header_row(raw_df: pd.DataFrame, required_cols: list) -> int:
    """
    Detect whether the header row is at row index 0 (row 1) or row index 1 (row 2).
    Returns the detected header row index, or -1 if not found in either.

    Args:
        raw_df (pd.DataFrame): Raw DataFrame read without a header.
        required_cols (list): Required column names to look for (case-insensitive).
    Returns:
        int: 0 or 1 if header found, -1 if not found.
    """
    normalized_required = {_normalize_col(c) for c in required_cols}

    for row_idx in [0, 1]:
        if row_idx >= len(raw_df):
            continue
        row_values = {_normalize_col(str(v)) for v in raw_df.iloc[row_idx].values if pd.notna(v)}
        if normalized_required.issubset(row_values):
            return row_idx

    return -1


def _build_df_from_sheet(raw_df: pd.DataFrame, header_row_idx: int, required_cols: list) -> pd.DataFrame:
    """
    Given a raw DataFrame and the detected header row index, rebuild the DataFrame
    with proper headers and filter to only the required columns (case-insensitive).

    Args:
        raw_df (pd.DataFrame): Raw DataFrame read without a header.
        header_row_idx (int): The row index (0 or 1) where the header lives.
        required_cols (list): Columns to keep (canonical casing preserved in output).
    Returns:
        pd.DataFrame: Cleaned DataFrame with only required columns.
    """
    new_header = raw_df.iloc[header_row_idx].astype(str).str.strip()
    df = raw_df.iloc[header_row_idx + 1:].copy()
    df.columns = new_header
    df = df.reset_index(drop=True)

    # Build a mapping: normalized name -> actual column name in df
    col_map = {_normalize_col(c): c for c in df.columns}

    # Map required columns to actual column names found
    selected_cols = {}
    for req_col in required_cols:
        actual = col_map.get(_normalize_col(req_col))
        if actual:
            selected_cols[actual] = req_col  # actual name -> canonical name

    # Select and rename to canonical casing
    df = df[list(selected_cols.keys())].rename(columns=selected_cols)

    # Strip whitespace from text columns
    df = df.apply(lambda col: col.str.strip() if col.dtype == "object" else col)

    return df


def load_excel_to_dataframe(file_path: str, required_cols: list = None, scan_all_sheets: bool = False) -> pd.DataFrame:
    """
    Loads an Excel file and returns a DataFrame containing only the required columns.
    Only visible (unhidden) sheets are considered — hidden sheets are always skipped.

    For INPUT files  (scan_all_sheets=False):
        - Considers only the first 5 visible sheets.
        - Skips sheets that don't contain all required columns.
        - Concatenates all valid sheets into one DataFrame.

    For CENSUS files (scan_all_sheets=True):
        - Scans ALL visible sheets (no cap).
        - Returns the FIRST visible sheet that contains all required columns.
        - Stops scanning as soon as a match is found.

    Header detection is dynamic: checks row 1 and row 2 (case-insensitive).

    Args:
        file_path (str): Path to Excel file.
        required_cols (list): Required column names. Defaults to INPUT_REQUIRED_COLUMNS.
        scan_all_sheets (bool): If True, scan all visible sheets and return first valid one (census mode).
    Returns:
        pd.DataFrame: Loaded DataFrame.
    Raises:
        RuntimeError: If no valid sheet is found in the file.
    """
    if required_cols is None:
        required_cols = INPUT_REQUIRED_COLUMNS

    try:
        # Get only visible sheet names — hidden sheets are excluded entirely
        visible_sheets = _get_visible_sheet_names(file_path)

        if not visible_sheets:
            raise RuntimeError(f"No visible sheets found in '{file_path}'.")

        if scan_all_sheets:
            sheets_to_check = visible_sheets  # All visible sheets for census file
            logger.info(
                f"Census file '{file_path}' - scanning all {len(sheets_to_check)} "
                f"visible sheet(s) for columns {required_cols}: {sheets_to_check}"
            )
        else:
            sheets_to_check = visible_sheets[:MAX_INPUT_SHEETS]  # First 5 visible sheets for input files
            logger.info(
                f"Input file '{file_path}' - considering first {len(sheets_to_check)} "
                f"visible sheet(s): {sheets_to_check}"
            )

        xl = pd.ExcelFile(file_path, engine="openpyxl")
        valid_sheets = []

        for sheet in sheets_to_check:
            raw_df = pd.read_excel(xl, sheet_name=sheet, header=None, dtype=str)

            header_row_idx = _find_header_row(raw_df, required_cols)

            if header_row_idx == -1:
                logger.warning(
                    f"Sheet '{sheet}' in '{file_path}' does not contain required columns "
                    f"{required_cols} in row 1 or 2 - skipping."
                )
                continue

            logger.info(f"Sheet '{sheet}' - header detected at row {header_row_idx + 1}.")
            df = _build_df_from_sheet(raw_df, header_row_idx, required_cols)

            # Drop fully empty rows
            df = df.dropna(how="all").reset_index(drop=True)

            if df.empty:
                logger.warning(f"Sheet '{sheet}' has no data rows after the header - skipping.")
                continue

            if scan_all_sheets:
                # Census mode: return the first valid visible sheet immediately
                logger.info(
                    f"Census sheet found: '{sheet}' in '{file_path}' "
                    f"({len(df)} row(s)) - using this sheet."
                )
                return df
            else:
                valid_sheets.append(df)
                logger.info(f"   -> {len(df)} data row(s) loaded from sheet '{sheet}'.")

        if scan_all_sheets:
            raise RuntimeError(
                f"No visible sheet found in census file '{file_path}' containing all required "
                f"columns {required_cols} (searched {len(sheets_to_check)} visible sheet(s))."
            )

        if not valid_sheets:
            raise RuntimeError(
                f"No valid visible sheet found in '{file_path}' containing all required columns: {required_cols}"
            )

        combined = pd.concat(valid_sheets, ignore_index=True)
        logger.info(f"Total rows loaded from '{file_path}': {len(combined)}")
        return combined

    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(f"Failed to read Excel file '{file_path}': {e}")