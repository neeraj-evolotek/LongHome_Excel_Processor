import pandas as pd
import os
import string
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("merge_training_gas")

OUTPUT_FILE_NAME = "merged_training_gas_output.xlsx"


def get_output_dir() -> str:
    """
    Returns a writable output directory in the user's Documents folder.
    Avoids permission issues when running as an installed .exe from Program Files.

    Returns:
        str: Path to Documents/TrainingGasBonus/output/
    """
    docs = os.path.join(os.path.expanduser("~"), "Documents", "TrainingGasBonus", "output")
    os.makedirs(docs, exist_ok=True)
    return docs


def normalize_name(name: str) -> set:
    if pd.isna(name):
        return set()
    translator = str.maketrans('', '', string.punctuation)
    cleaned = name.lower().translate(translator).replace("  ", " ").strip()
    return set(cleaned.split())


def validate_names_with_employee_census(merged_df: pd.DataFrame, employee_df: pd.DataFrame) -> tuple:
    """
    Cross-check names between merged dataframe and employee census using Position ID.
    Removes mismatched rows. Fills Name, Status, and Location from census on match.

    Returns:
        tuple(pd.DataFrame, int): Cleaned DataFrame and number of rows removed.
    """
    logger.info("Starting cross-verification of names using employee census file")

    required_cols = ["Position ID", "Full Name", "Position Status", "Location"]
    for col in required_cols:
        if col not in employee_df.columns:
            raise ValueError(f"❌ Employee census file missing required column: '{col}'")

    emp_name_lookup = (
        employee_df[["Position ID", "Full Name"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Full Name"]
        .to_dict()
    )
    emp_census_lookup = (
        employee_df[["Position ID", "Position Status"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Position Status"]
        .to_dict()
    )
    emp_location_lookup = (
        employee_df[["Position ID", "Location"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Location"]
        .to_dict()
    )

    invalid_rows = []
    for idx, row in merged_df.iterrows():
        pos_id = str(row["Position ID"]).strip()
        merged_name_tokens = normalize_name(row["Name"])
        emp_name = emp_name_lookup.get(pos_id)
        emp_name_tokens = normalize_name(emp_name)

        if emp_name_tokens and merged_name_tokens == emp_name_tokens:
            merged_df.at[idx, "Name"] = emp_name
            merged_df.at[idx, "Status"] = emp_census_lookup.get(pos_id, "")
            merged_df.at[idx, "Location"] = emp_location_lookup.get(pos_id, "")
        else:
            invalid_rows.append({
                "RowIndex": idx,
                "Position ID": pos_id,
                "Merged Name": row["Name"],
                "Employee Name": emp_name
            })

    rows_removed = len(invalid_rows)

    if invalid_rows:
        logger.warning(f"⚠️ {rows_removed} mismatched name(s) found — removing invalid rows.")
        for r in invalid_rows:
            logger.warning(
                f"Mismatch | PositionID: {r['Position ID']} | "
                f"MergedName: '{r['Merged Name']}' | EmployeeName: '{r['Employee Name']}'"
            )
        merged_df = merged_df.drop(index=[r["RowIndex"] for r in invalid_rows])
    else:
        logger.info("✅ All names validated successfully — no mismatches found.")

    return merged_df, rows_removed


def _ensure_numeric_columns(df: pd.DataFrame, cols):
    for c in cols:
        df[c] = pd.to_numeric(df.get(c, 0), errors="coerce").fillna(0)


def merge_training_and_gas_data(
    df1: pd.DataFrame,
    emp_census_df: pd.DataFrame,
    output_dir: str = None
) -> tuple:
    """
    Build merged dataset from df1 using separate sub-dataframes:
      - Training Pay rows (Type TRA) -> training_df
      - Graduation Bonus rows (Type TRA) -> graduation_df
      - Gas Bonus rows (Type GBN) -> gas_df

    Rows with all three pays will appear in all three resulting subframes (with other pays = 0).

    Returns:
        tuple(pd.DataFrame, str, int):
            - Final merged DataFrame.
            - Absolute path to the saved output file.
            - Number of rows removed due to name mismatches.
    """
    try:
        logger.info("Starting creation of merged Training/Gas Bonus Excel (3-subframe approach)")

        # Use writable Documents folder by default — avoids Program Files permission issues
        if output_dir is None:
            output_dir = get_output_dir()

        df = df1.copy()
        df.columns = df.columns.astype(str).str.strip()
        df = df.fillna("")

        temp_numeric = pd.DataFrame({
            "Training Pay": pd.to_numeric(df.get("Training Pay", 0), errors="coerce").fillna(0),
            "Graduation Bonus": pd.to_numeric(df.get("Graduation Bonus", 0), errors="coerce").fillna(0),
            "Gas Bonus": pd.to_numeric(df.get("Gas Bonus", 0), errors="coerce").fillna(0),
        })

        mask_training = (temp_numeric["Training Pay"] != 0)
        mask_graduation = (temp_numeric["Graduation Bonus"] != 0)
        mask_gas = (temp_numeric["Gas Bonus"] != 0)

        if "Type" in df.columns:
            df_type = df["Type"].astype(str).str.strip().str.upper()
        else:
            df_type = pd.Series([""] * len(df), index=df.index)

        # Build subframes
        if "Type" in df.columns:
            training_df = df[mask_training & (df_type == "TRA")].copy()
        else:
            training_df = df[mask_training].copy()
        training_df["Type"] = "TRA"

        if "Type" in df.columns:
            graduation_df = df[mask_graduation & (df_type == "TRA")].copy()
        else:
            graduation_df = df[mask_graduation].copy()
        graduation_df["Type"] = "TRA"

        if "Type" in df.columns:
            gas_df = df[mask_gas & (df_type == "GBN")].copy()
        else:
            gas_df = df[mask_gas].copy()
        gas_df["Type"] = "GBN"

        for sub in (training_df, graduation_df, gas_df):
            if "Position ID" not in sub.columns:
                raise KeyError("Position ID column missing in source data.")
            if "Name" not in sub.columns and "Full Name" in sub.columns:
                sub["Name"] = sub["Full Name"]
            if "Name" not in sub.columns:
                sub["Name"] = ""
            sub["Position ID"] = sub["Position ID"].astype(str).str.strip()
            sub["Training Pay"] = pd.to_numeric(sub.get("Training Pay", 0), errors="coerce").fillna(0)
            sub["Graduation Bonus"] = pd.to_numeric(sub.get("Graduation Bonus", 0), errors="coerce").fillna(0)
            sub["Gas Bonus"] = pd.to_numeric(sub.get("Gas Bonus", 0), errors="coerce").fillna(0)

        training_df["Graduation Bonus"] = 0
        training_df["Gas Bonus"] = 0

        graduation_df["Training Pay"] = pd.to_numeric(graduation_df["Graduation Bonus"], errors="coerce").fillna(0)
        graduation_df["Gas Bonus"] = 0
        graduation_df["Graduation Bonus"] = 0

        gas_df["Training Pay"] = 0
        gas_df["Graduation Bonus"] = 0

        combined = pd.concat([training_df, graduation_df, gas_df], ignore_index=True, sort=False)

        combined["Position ID"] = combined["Position ID"].astype(str)
        combined["Co Code"] = combined["Position ID"].str[:3]
        combined["File Number"] = combined["Position ID"].str[-6:]

        if "Market" not in combined.columns:
            combined["Market"] = ""

        combined["Training Pay"] = pd.to_numeric(combined["Training Pay"], errors="coerce").fillna(0)
        combined["Graduation Bonus"] = pd.to_numeric(combined["Graduation Bonus"], errors="coerce").fillna(0)
        combined["Gas Bonus"] = pd.to_numeric(combined["Gas Bonus"], errors="coerce").fillna(0)
        combined["Total Pay"] = (combined["Training Pay"] + combined["Graduation Bonus"] + combined["Gas Bonus"]).round(2)

        combined["Location"] = ""  # will be populated from employee census during validation
        combined["Department"] = "SLSDEP"
        combined["Item"] = "0000"
        combined["Sales Number"] = "0000000"
        combined["Temp Cost Number"] = ""  # will be computed after Location is populated

        final = combined[[
            "Name",
            "Position ID",
            "Status",
            "Co Code",
            "File Number",
            "Location",
            "Department",
            "Item",
            "Sales Number",
            "Temp Cost Number",
            "Training Pay",
            "Gas Bonus",
            "Total Pay",
            "Type",
            "Market"
        ]].copy()

        if "Status" not in final.columns:
            final["Status"] = ""

        # Validate names and fill Status/Name/Location from employee census file
        final, rows_removed = validate_names_with_employee_census(final, emp_census_df)

        # Compute Temp Cost Number after Location is populated from census
        final["Temp Cost Number"] = (
            final["Location"] + "-" +
            final["Department"] + "-" +
            final["Item"] + "-" +
            final["Sales Number"]
        )

        # Save output
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, OUTPUT_FILE_NAME)

        with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
            final.to_excel(writer, index=False, sheet_name="MergedData")
            workbook = writer.book
            worksheet = writer.sheets["MergedData"]

            text_format = workbook.add_format({'num_format': '@'})
            currency_format = workbook.add_format({'num_format': '$#,##0.00'})

            worksheet.set_column("A:N", 18, text_format)
            worksheet.set_column("J:M", 14, currency_format)

        abs_output_path = os.path.abspath(output_path)
        logger.info(f"✅ Merged Excel created successfully at: {abs_output_path}")
        return final, abs_output_path, rows_removed

    except Exception as e:
        logger.exception(f"Error during merge process: {str(e)}")
        raise