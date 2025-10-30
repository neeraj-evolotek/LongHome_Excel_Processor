import pandas as pd
import os
import string
from excel_processor_modules.utils.log_utils import get_logger

logger = get_logger("merge_training_gas")

def normalize_name(name: str) -> set:
    if pd.isna(name):
        return set()
    translator = str.maketrans('', '', string.punctuation)
    cleaned = name.lower().translate(translator).replace("  ", " ").strip()
    return set(cleaned.split())

def validate_names_with_employee_status(merged_df: pd.DataFrame, employee_df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Starting cross-verification of names using employee status file")

    required_cols = ["Position ID", "Full Name", "Position Status"]
    for col in required_cols:
        if col not in employee_df.columns:
            raise ValueError(f"❌ Employee status file missing required column: '{col}'")

    emp_name_lookup = (
        employee_df[["Position ID", "Full Name"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Full Name"]
        .to_dict()
    )
    emp_status_lookup = (
        employee_df[["Position ID", "Position Status"]]
        .dropna(subset=["Position ID"])
        .set_index("Position ID")["Position Status"]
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
            merged_df.at[idx, "Status"] = emp_status_lookup.get(pos_id, "")
        else:
            invalid_rows.append({
                "RowIndex": idx,
                "Position ID": pos_id,
                "Merged Name": row["Name"],
                "Employee Name": emp_name
            })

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

def _ensure_numeric_columns(df: pd.DataFrame, cols):
    for c in cols:
        df[c] = pd.to_numeric(df.get(c, 0), errors="coerce").fillna(0)

def merge_training_and_gas_data(df1: pd.DataFrame, emp_status_df: pd.DataFrame, output_dir="data/output") -> pd.DataFrame:
    """
    Build merged dataset from df1 using separate sub-dataframes:
      - Training Pay rows (Type TRA) -> training_df
      - Graduation Bonus rows (Type TRA) -> graduation_df
      - Gas Bonus rows (Type GBN) -> gas_df

    Rows with all three pays will appear in all three resulting subframes (with other pays = 0).
    """
    try:
        logger.info("Starting creation of merged Training/Gas Bonus Excel (3-subframe approach)")

        df = df1.copy()
        # normalize column names and strip whitespace
        df.columns = df.columns.astype(str).str.strip()
        df = df.fillna("")

        # Ensure numeric columns exist and convert later
        # We'll use get(...) to avoid KeyError if a column is missing
        # Create masks for non-zero / non-empty numeric values (convert to numeric temporarily)
        temp_numeric = pd.DataFrame({
            "Training Pay": pd.to_numeric(df.get("Training Pay", 0), errors="coerce").fillna(0),
            "Graduation Bonus": pd.to_numeric(df.get("Graduation Bonus", 0), errors="coerce").fillna(0),
            "Gas Bonus": pd.to_numeric(df.get("Gas Bonus", 0), errors="coerce").fillna(0),
        })

        # Masks for selection
        mask_training = (temp_numeric["Training Pay"] != 0)
        mask_graduation = (temp_numeric["Graduation Bonus"] != 0)
        mask_gas = (temp_numeric["Gas Bonus"] != 0)

        # Additionally ensure 'Type' is correct where present: TRA for training/graduation, GBN for gas
        # If df has a Type column, use it for filtering as requested
        if "Type" in df.columns:
            df_type = df["Type"].astype(str).str.strip().str.upper()
        else:
            df_type = pd.Series([""] * len(df), index=df.index)


        # Build subframes
        # 1) Training Pay df: training pay entries non-zero and type TRA (if Type exists, else include)
        if "Type" in df.columns:
            training_df = df[mask_training & (df_type == "TRA")].copy()
        else:
            training_df = df[mask_training].copy()
        training_df["Type"] = "TRA"

        # 2) Graduation Pay df: graduation bonus entries non-zero and type TRA
        if "Type" in df.columns:
            graduation_df = df[mask_graduation & (df_type == "TRA")].copy()
        else:
            graduation_df = df[mask_graduation].copy()
        graduation_df["Type"] = "TRA"

        # 3) Gas Pay df: gas bonus entries non-zero and type GBN
        if "Type" in df.columns:
            gas_df = df[mask_gas & (df_type == "GBN")].copy()
        else:
            gas_df = df[mask_gas].copy()
        gas_df["Type"] = "GBN"

        # For each subframe, ensure the pay columns exist and set other pay columns to 0
        for sub in (training_df, graduation_df, gas_df):
            # ensure Position ID and Name exist
            if "Position ID" not in sub.columns:
                raise KeyError("Position ID column missing in source data.")
            if "Name" not in sub.columns and "Full Name" in sub.columns:
                sub["Name"] = sub["Full Name"]
            if "Name" not in sub.columns:
                sub["Name"] = ""

            # normalize Position ID to str
            sub["Position ID"] = sub["Position ID"].astype(str).str.strip()

            # make sure the pay columns exist
            sub["Training Pay"] = pd.to_numeric(sub.get("Training Pay", 0), errors="coerce").fillna(0)
            sub["Graduation Bonus"] = pd.to_numeric(sub.get("Graduation Bonus", 0), errors="coerce").fillna(0)
            sub["Gas Bonus"] = pd.to_numeric(sub.get("Gas Bonus", 0), errors="coerce").fillna(0)

        # For training_df, keep Training Pay as-is, set Graduation and Gas to 0
        training_df["Graduation Bonus"] = 0
        training_df["Gas Bonus"] = 0

        # For graduation_df: treat Graduation Bonus as Training-type pay
        graduation_df["Training Pay"] = pd.to_numeric(graduation_df["Graduation Bonus"], errors="coerce").fillna(0)
        graduation_df["Gas Bonus"] = 0
        graduation_df["Graduation Bonus"] = 0  # zero it out so we don't double count


        # For gas_df, keep Gas Bonus, set Training and Graduation to 0
        gas_df["Training Pay"] = 0
        gas_df["Graduation Bonus"] = 0

        # Combine all three subframes — rows for people with all three pays will appear three times
        combined = pd.concat([training_df, graduation_df, gas_df], ignore_index=True, sort=False)

        # Derive Co Code (first 3 chars) and File Number (last 6 chars) from Position ID
        combined["Position ID"] = combined["Position ID"].astype(str)
        combined["Co Code"] = combined["Position ID"].str[:3]
        combined["File Number"] = combined["Position ID"].str[-6:]

        # Ensure Market column exists (if not, create empty)
        if "Market" not in combined.columns:
            combined["Market"] = ""

        # Compute totals (Total Pay = Training + Graduation + Gas)
        combined["Training Pay"] = pd.to_numeric(combined["Training Pay"], errors="coerce").fillna(0)
        combined["Graduation Bonus"] = pd.to_numeric(combined["Graduation Bonus"], errors="coerce").fillna(0)
        combined["Gas Bonus"] = pd.to_numeric(combined["Gas Bonus"], errors="coerce").fillna(0)
        combined["Total Pay"] = (combined["Training Pay"] + combined["Graduation Bonus"] + combined["Gas Bonus"]).round(2)

        # Add static columns
        combined["Location"] = ""  # empty column
        combined["Department"] = "SLSDEP"
        combined["Item"] = "0000"
        combined["Sales Number"] = "0000000"
        combined["Temp Cost Number"] = combined["Location"] + "-" + combined["Department"] + "-" + combined["Item"] + "-" + combined["Sales Number"]

        # Build final merged dataframe in the required column order
        final = combined[[
            "Name",
            "Position ID",
            "Status",         # will be filled by validation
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

        # Ensure Status column exists (empty for now)
        if "Status" not in final.columns:
            final["Status"] = ""

        # Validate names and fill Status/Name from employee file (removes mismatches)
        final = validate_names_with_employee_status(final, emp_status_df)

        # Save output
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "merged_training_gas_output.xlsx")

        with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
            final.to_excel(writer, index=False, sheet_name="MergedData")
            workbook = writer.book
            worksheet = writer.sheets["MergedData"]

            text_format = workbook.add_format({'num_format': '@'})
            currency_format = workbook.add_format({'num_format': '$#,##0.00'})

            # Apply basic formatting
            worksheet.set_column("A:N", 18, text_format)

            # Format Training Pay (J), Gas Bonus (K), and Total Pay (M) as currency
            worksheet.set_column("J:M", 14, currency_format)


        logger.info(f"✅ Merged Excel created successfully at: {os.path.abspath(output_path)}")
        return final

    except Exception as e:
        logger.exception(f"Error during merge process: {str(e)}")
        raise
