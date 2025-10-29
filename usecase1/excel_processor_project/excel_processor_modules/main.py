from excel_processor_modules.utils.file_selector import select_excel_files
from excel_processor_modules.utils.io_utils import load_excel_to_dataframe
from excel_processor_modules.utils.log_utils import get_logger
from excel_processor_modules.precheck.precheck_module import run_prechecks
from excel_processor_modules.usecase_A.merge_action import merge_dataframes


logger = get_logger("main")

def main():
    logger.info("=== Excel Processing Pipeline Started ===")

    try:
        # Step 1: Select files
        file1, file2, employee_status = select_excel_files()
        logger.info(f"Files selected:\n 1) {file1}\n 2) {file2}\n 3) {employee_status}")

        # Step 2: Load into DataFrames
        df1 = load_excel_to_dataframe(file1)
        df2 = load_excel_to_dataframe(file2)
        emp_status_df = load_excel_to_dataframe(employee_status)

        logger.info(f"Loaded files successfully with shapes: {df1.shape}, {df2.shape}, {emp_status_df.shape}")

        # Step 3: Run Prechecks ✅
        run_prechecks(file1, df1)
        run_prechecks(file2, df2)
        run_prechecks(employee_status, emp_status_df, required_columns=["Full Name", "Position ID", "Position Status"])

        print("\n✅ Prechecks completed successfully for all three files!")

        # Step 4: Merge files (for now only file1 and file2)
        merge_dataframes(df1, df2, emp_status_df)
        print("✅ Merge completed successfully. File saved in 'data/output/merged_output.xlsx'")

    except Exception as e:
        logger.exception(f"Error in main: {e}")
        print(f"❌ Error: {e}")

    logger.info("=== Excel Processing Pipeline Finished ===")

if __name__ == "__main__":
    main()
