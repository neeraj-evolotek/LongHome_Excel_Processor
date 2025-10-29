import pandas as pd
import os
import string
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("merge_action")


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


def validate_names_with_employee_status(merged_df: pd.DataFrame, employee_df: pd.DataFrame) -> pd.DataFrame:
    """
    Cross-check names between merged dataframe and employee status dataframe using Position ID.
    Removes mismatched rows after token-based name comparison.
    If names match, fills 'Name' and 'Status' columns in merged_df from employee_df.
    """
    logger.info("Starting cross-verification of names using employee status file")

    # Ensure column name consistency
    required_cols = ["Position ID", "Full Name", "Position Status"]
    for col in required_cols:
        if col not in employee_df.columns:
            raise ValueError(f"❌ Employee status file missing required column: '{col}'")

    # Build lookup dictionaries for quick access
    employee_name_lookup = (
        employee_df[["Position ID", "Full Name"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Full Name"]
        .to_dict()
    )

    employee_status_lookup = (
        employee_df[["Position ID", "Position Status"]]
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

        # ✅ If match — fill columns
        if emp_name_tokens and merged_name_tokens == emp_name_tokens:
            merged_df.at[idx, "Name"] = emp_name
            merged_df.at[idx, "Status"] = employee_status_lookup.get(pos_id, "")
        else:
            # ❌ Otherwise mark as invalid
            invalid_rows.append({
                "RowIndex": idx,
                "Position ID": pos_id,
                "Merged Name": row["Resource Name"],
                "Employee Name": emp_name
            })

    # Remove invalid rows if any
    if invalid_rows:
        logger.warning(f"⚠️ {len(invalid_rows)} mismatched name(s) found — removing invalid rows.")
        for r in invalid_rows:
            logger.warning(
                f"❌ Mismatch | PositionID: {r['Position ID']} | "
                f"MergedName: '{r['Merged Name']}' | EmployeeName: '{r['Employee Name']}'"
            )

        merged_df = merged_df.drop(index=[r["RowIndex"] for r in invalid_rows])
    else:
        logger.info("✅ All names validated successfully — no mismatches found.")

    return merged_df


def merge_dataframes(df1: pd.DataFrame, df2: pd.DataFrame, employee_df: pd.DataFrame, output_dir="data/output") -> pd.DataFrame:
    try:
        logger.info("Starting merge process for the two DataFrames")

        # Combine both DataFrames
        combined_df = pd.concat([df1, df2], ignore_index=True)

        # Ensure columns preserve formatting
        combined_df["Company Code"] = combined_df["Company Code"].astype(str)
        combined_df["File Number"] = combined_df["File Number"].astype(str)

        # Build merged dataframe
        merged_df = pd.DataFrame({
            "Resource Name": combined_df["Full Name"].astype(str),
            "Name": "",
            "Position ID": combined_df["Company Code"] + combined_df["File Number"],
            "Status": "",
            "Co Code": combined_df["Company Code"],
            "File Number": combined_df["File Number"],
            "Location": "CORPO",
            "Department": "CONCEN",
            "Item": "0000",
            "Sales Number": "0000000"
        })

        # Add new column renamed as "Temp Cost Number"
        merged_df["Temp Cost Number"] = (
            merged_df["Location"] + "-" +
            merged_df["Department"] + "-" +
            merged_df["Item"] + "-" +
            merged_df["Sales Number"]
        )

        # Add Total column (keep numeric for Excel currency formatting)
        merged_df["Total"] = combined_df["Total Pay"].astype(float).round(2)

        # ✅ Validate names with employee status sheet
        merged_df = validate_names_with_employee_status(merged_df, employee_df)

        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "merged_output.xlsx")

        # Step 1: Create Excel with correct datatypes/formats
        with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
            merged_df.to_excel(writer, index=False, sheet_name="MergedData")

            workbook = writer.book
            worksheet = writer.sheets["MergedData"]

            # Define Excel formats
            text_format = workbook.add_format({'num_format': '@'})  # Text
            currency_format = workbook.add_format({'num_format': '$#,##0.00'})  # Currency

            # Apply formats to specific columns
            col_formats = {
                "A": text_format,  # Resource Name
                "B": text_format,  # Name
                "C": text_format,  # Position ID
                "D": text_format,  # Status
                "E": text_format,  # Co Code
                "F": text_format,  # File Number
                "G": text_format,  # Location
                "H": text_format,  # Department
                "I": text_format,  # Item
                "J": text_format,  # Sales Number
                "K": text_format,  # Temp Cost Number
                "L": currency_format  # Total
            }

            for col_letter, fmt in col_formats.items():
                worksheet.set_column(f"{col_letter}:{col_letter}", 18, fmt)

        logger.info(f"Merged Excel created successfully at: {os.path.abspath(output_path)}")

        return merged_df

    except Exception as e:
        logger.error(f"Error during merge process: {str(e)}")
        raise
