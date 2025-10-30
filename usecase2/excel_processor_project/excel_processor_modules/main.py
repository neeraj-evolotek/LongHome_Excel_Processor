from excel_processor_modules.utils.file_selector import select_excel_files
from excel_processor_modules.utils.io_utils import load_excel_to_dataframe
from excel_processor_modules.utils.log_utils import get_logger
from excel_processor_modules.precheck.precheck_module import (
    run_prechecks_type1,
    run_prechecks_emp_status,
)
from excel_processor_modules.usecase_B.merge_action import merge_training_and_gas_data

logger = get_logger("main")


def main():
    logger.info("=== 🚀 Excel Processing Pipeline Started ===")

    try:
        # Step 1️⃣: Select input files
        file1, employee_status = select_excel_files()
        logger.info(f"✅ Files selected:\n  1️⃣ {file1}\n  2️⃣ {employee_status}")

        # Step 2️⃣: Load data into DataFrames
        df1 = load_excel_to_dataframe(file1, sheet_name="Current", header=1)  # File Type 1 → 'Current' sheet
        emp_status_df = load_excel_to_dataframe(employee_status)    # Employee status file
        logger.info(f"✅ Files loaded successfully — Shapes: df1={df1.shape}, emp_status_df={emp_status_df.shape}")

        # Step 3️⃣: Run Prechecks
        logger.info("=== 🔍 Running Prechecks ===")
        run_prechecks_type1(file1, df1)
        run_prechecks_emp_status(employee_status, emp_status_df)
        logger.info("✅ All prechecks completed successfully for both files.")

        # Step 4️⃣: Merge & Generate Output Excel
        logger.info("=== 🔧 Running Merge Logic (Training & Gas Bonus) ===")
        merged_df = merge_training_and_gas_data(df1, emp_status_df)
        logger.info(f"✅ Merge completed successfully — Final shape: {merged_df.shape}")

        logger.info("🎯 Excel Processing Pipeline completed successfully.")

    except Exception as e:
        logger.exception(f"❌ Error occurred in main pipeline: {e}")
        print(f"❌ Error: {e}")

    finally:
        logger.info("=== 🏁 Excel Processing Pipeline Finished ===")


if __name__ == "__main__":
    main()
