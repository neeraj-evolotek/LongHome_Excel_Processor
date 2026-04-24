import pandas as pd
import openpyxl
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("io_utils")


def _normalize(name: str) -> str:
    """Lowercase and strip for case-insensitive comparison."""
    return str(name).strip().lower()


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


def detect_header_row(
    file_path: str,
    required_columns: list,
    sheet_name: str = None,
    check_rows: list = [0, 1],
) -> tuple:
    """
    Scans rows 0 and 1 (Excel row 1 and 2) to find which row contains
    all required column headers (case-insensitive match).

    Returns:
        tuple(int, dict): (header_row_index, rename_map)
            - header_row_index: row index to pass as `header=` to pd.read_excel
            - rename_map: maps actual column name -> canonical name

    Raises:
        ValueError: if required columns are not found in either row.
    """
    required_lower = {_normalize(c): c for c in required_columns}

    for row_idx in check_rows:
        try:
            df_probe = pd.read_excel(
                file_path,
                sheet_name=sheet_name,
                engine="openpyxl",
                dtype=str,
                header=row_idx,
                nrows=0,
            )
            if isinstance(df_probe, dict):
                df_probe = next(iter(df_probe.values()))

            actual_lower = {_normalize(c): c for c in df_probe.columns}
            missing = [canonical for norm, canonical in required_lower.items() if norm not in actual_lower]

            if not missing:
                rename_map = {
                    actual_lower[norm]: canonical
                    for norm, canonical in required_lower.items()
                }
                logger.info(
                    f"✅ Headers found in row {row_idx + 1} of '{file_path}' "
                    f"(sheet: {sheet_name or 'default'})"
                )
                return row_idx, rename_map

        except Exception as e:
            logger.warning(f"⚠️ Could not probe row {row_idx} in '{file_path}': {e}")
            continue

    # Headers not found in either row
    file_label = file_path.split("/")[-1].split("\\")[-1]
    raise ValueError(
        f"Required column(s) not found in '{file_label}' (checked row 1 and row 2). "
        f"Expected (case-insensitive): {required_columns}. "
        f"Please ensure your file has these headers in row 1 or row 2."
    )


def load_excel_to_dataframe(
    file_path: str,
    sheet_name: str = None,
    header: int = 0,
    required_columns: list = None,
) -> pd.DataFrame:
    """
    Loads an Excel file into a pandas DataFrame while preserving leading zeros
    and ensuring text columns are clean. Only visible (unhidden) sheets are considered.

    If required_columns is provided:
      - Auto-detects whether headers are in row 1 or row 2 (case-insensitive).
      - Renames columns to canonical casing.
      - Raises ValueError with a clear message if any required column is missing.

    Args:
        file_path (str): Path to Excel file.
        sheet_name (str, optional): Sheet name to load. When provided, loads that specific
            sheet. When None, loads the first visible sheet.
        header (int, optional): Fallback row index when required_columns is not provided.
        required_columns (list, optional): Canonical column names to detect and validate.

    Returns:
        pd.DataFrame
    Raises:
        ValueError: If required columns are missing or no visible sheets found.
        RuntimeError: If the file cannot be read.
    """
    try:
        # Determine which sheet to load — always skip hidden sheets
        visible_sheets = _get_visible_sheet_names(file_path)
        if not visible_sheets:
            raise ValueError(f"No visible sheets found in '{file_path}'.")

        if sheet_name is not None:
            # Caller specified a sheet — verify it's visible
            if sheet_name not in visible_sheets:
                raise ValueError(
                    f"Sheet '{sheet_name}' not found or is hidden in '{file_path}'. "
                    f"Visible sheets: {visible_sheets}"
                )
            target_sheet = sheet_name
        else:
            # Use first visible sheet
            target_sheet = visible_sheets[0]
            logger.info(f"No sheet specified — using first visible sheet: '{target_sheet}'")

        if required_columns:
            header, rename_map = detect_header_row(
                file_path, required_columns, sheet_name=target_sheet
            )
        else:
            rename_map = {}

        # Read all columns as text to preserve formats like "000623"
        df = pd.read_excel(
            file_path,
            sheet_name=target_sheet,
            engine="openpyxl",
            dtype=str,
            header=header,
        )

        if isinstance(df, dict):
            df = next(iter(df.values()))

        # Strip whitespace from text columns
        df = df.apply(lambda col: col.str.strip() if col.dtype == "object" else col)

        # Rename actual headers -> canonical casing
        if rename_map:
            df = df.rename(columns=rename_map)

        # Drop fully empty rows
        df = df.dropna(how="all").reset_index(drop=True)

        logger.info(
            f"✅ Loaded file: {file_path} | Sheet: '{target_sheet}' | Shape: {df.shape}"
        )
        return df

    except (ValueError, RuntimeError):
        raise
    except Exception as e:
        logger.exception(f"❌ Failed to read Excel file '{file_path}': {e}")
        raise RuntimeError(f"Failed to read Excel file '{file_path}': {e}")