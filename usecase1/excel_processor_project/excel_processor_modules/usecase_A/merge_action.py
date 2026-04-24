# file name : excel_processor_modules\usecase_A\merge_action.py

import pandas as pd
import os
import string
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("merge_action")

OUTPUT_FILE_NAME = "Call Center Bonus.xlsx"


def get_output_dir() -> str:
    """
    Returns a writable output directory in the user's Documents folder.
    This avoids permission issues when running from Program Files.

    Returns:
        str: Path to Documents/CCBonusProcessor/output/
    """
    docs = os.path.join(os.path.expanduser("~"), "Documents", "CCBonusProcessor", "output")
    os.makedirs(docs, exist_ok=True)
    return docs


def normalize_name(name: str) -> set:
    """
    Normalize a name string: lowercase, remove punctuation, split into tokens.
    Returns a set of tokens.
    """
    if pd.isna(name):
        return set()
    translator = str.maketrans('', '', string.punctuation)
    cleaned = name.lower().translate(translator).replace("  ", " ").strip()
    return set(cleaned.split())


def validate_names_with_employee_census(merged_df: pd.DataFrame, employee_census_df: pd.DataFrame) -> tuple:
    """
    Cross-check names between merged dataframe and employee census dataframe using Position ID.
    Removes mismatched rows after token-based name comparison.
    If names match, fills 'Name' and 'Status' columns in merged_df from employee_census_df.

    Returns:
        tuple(pd.DataFrame, int): Cleaned DataFrame and number of rows removed.
    """
    logger.info("Starting cross-verification of names using employee census file")

    required_cols = ["Position ID", "Full Name", "Position Status"]
    for col in required_cols:
        if col not in employee_census_df.columns:
            raise ValueError(f"Employee census file missing required column: '{col}'")

    employee_name_lookup = (
        employee_census_df[["Position ID", "Full Name"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Full Name"]
        .to_dict()
    )

    employee_status_lookup = (
        employee_census_df[["Position ID", "Position Status"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Position Status"]
        .to_dict()
    )

    invalid_rows = []

    for idx, row in merged_df.iterrows():
        pos_id = str(row["Position ID"]).strip()
        merged_name_tokens = normalize_name(row["Resource Name"])

        emp_name = employee_name_lookup.get(pos_id)
        emp_name_tokens = normalize_name(emp_name)

        if emp_name_tokens and merged_name_tokens == emp_name_tokens:
            merged_df.at[idx, "Name"] = emp_name
            merged_df.at[idx, "Status"] = employee_status_lookup.get(pos_id, "")
        else:
            invalid_rows.append({
                "RowIndex": idx,
                "Position ID": pos_id,
                "Merged Name": row["Resource Name"],
                "Employee Name": emp_name
            })

    rows_removed = len(invalid_rows)

    if invalid_rows:
        logger.warning(f"{rows_removed} mismatched name(s) found - removing invalid rows.")
        for r in invalid_rows:
            logger.warning(
                f"Mismatch | PositionID: {r['Position ID']} | "
                f"MergedName: '{r['Merged Name']}' | EmployeeName: '{r['Employee Name']}'"
            )
        merged_df = merged_df.drop(index=[r["RowIndex"] for r in invalid_rows])
    else:
        logger.info("All names validated successfully - no mismatches found.")

    return merged_df, rows_removed


def merge_dataframes(combined_input_df: pd.DataFrame, employee_census_df: pd.DataFrame, output_dir: str = None) -> tuple:
    """
    Merge the combined input DataFrame with employee census data and write to Excel.

    Args:
        combined_input_df (pd.DataFrame): Combined DataFrame from all input files.
        employee_census_df (pd.DataFrame): Employee census DataFrame.
        output_dir (str): Directory to save the output file. Defaults to user Documents.
    Returns:
        tuple(pd.DataFrame, str, int):
            - Final merged DataFrame.
            - Absolute path to the saved output file.
            - Number of rows removed due to name mismatches.
    """
    try:
        logger.info("Starting merge process")

        # Use writable Documents folder by default — avoids Program Files permission issues
        if output_dir is None:
            output_dir = get_output_dir()

        combined_input_df["Company Code"] = combined_input_df["Company Code"].astype(str)
        combined_input_df["File Number"] = combined_input_df["File Number"].astype(str)

        merged_df = pd.DataFrame({
            "Resource Name": combined_input_df["Full Name"].astype(str),
            "Name": "",
            "Position ID": combined_input_df["Company Code"] + combined_input_df["File Number"],
            "Status": "",
            "Co Code": combined_input_df["Company Code"],
            "File Number": combined_input_df["File Number"],
            "Location": "CORPO",
            "Department": "CONCEN",
            "Item": "0000",
            "Sales Number": "0000000"
        })

        merged_df["Temp Cost Number"] = (
            merged_df["Location"] + "-" +
            merged_df["Department"] + "-" +
            merged_df["Item"] + "-" +
            merged_df["Sales Number"]
        )

        merged_df["Total"] = combined_input_df["Total Pay"].astype(float).round(2)

        # Validate names and get rows removed count
        merged_df, rows_removed = validate_names_with_employee_census(merged_df, employee_census_df)

        output_path = os.path.join(output_dir, OUTPUT_FILE_NAME)

        with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
            merged_df.to_excel(writer, index=False, sheet_name="MergedData")

            workbook = writer.book
            worksheet = writer.sheets["MergedData"]

            text_format = workbook.add_format({'num_format': '@'})
            currency_format = workbook.add_format({'num_format': '$#,##0.00'})

            col_formats = {
                "A": text_format,
                "B": text_format,
                "C": text_format,
                "D": text_format,
                "E": text_format,
                "F": text_format,
                "G": text_format,
                "H": text_format,
                "I": text_format,
                "J": text_format,
                "K": text_format,
                "L": currency_format
            }

            for col_letter, fmt in col_formats.items():
                worksheet.set_column(f"{col_letter}:{col_letter}", 18, fmt)

        abs_output_path = os.path.abspath(output_path)
        logger.info(f"Output Excel created successfully at: {abs_output_path}")

        return merged_df, abs_output_path, rows_removed

    except Exception as e:
        logger.error(f"Error during merge process: {str(e)}")
        raise