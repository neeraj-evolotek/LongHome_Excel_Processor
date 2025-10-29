import pandas as pd

def load_excel_to_dataframe(file_path: str) -> pd.DataFrame:
    """
    Loads an Excel file into a pandas DataFrame while preserving leading zeros
    and ensuring text columns are clean.
    
    Args:
        file_path (str): Path to Excel file
    Returns:
        pd.DataFrame
    """
    try:
        # Read all columns as text to preserve formats like "000623"
        df = pd.read_excel(file_path, engine="openpyxl", dtype=str)

        # Strip whitespace, carriage returns, and newlines from text columns
        df = df.apply(lambda col: col.str.strip() if col.dtype == "object" else col)

        return df

    except Exception as e:
        raise RuntimeError(f"Failed to read Excel file {file_path}: {e}")
