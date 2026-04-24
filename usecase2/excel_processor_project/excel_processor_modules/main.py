# file name : excel_processor_modules\main.py

from excel_processor_modules.utils.file_selector import select_excel_files, show_result_popup
from excel_processor_modules.utils.io_utils import load_excel_to_dataframe
from excel_processor_modules.utils.log_utils import get_logger, get_log_dir
from excel_processor_modules.precheck.precheck_module import (
    run_prechecks_type1,
    run_prechecks_emp_census,
    REQUIRED_HEADERS_TYPE1,
    REQUIRED_HEADERS_EMP_CENSUS,
)
from excel_processor_modules.usecase_B.merge_action import merge_training_and_gas_data

logger = get_logger("main")


def main():
    logger.info("=== Training & Gas Bonus Processing Pipeline Started ===")

    summary = {
        "input_file": "",
        "census_file": "",
        "total_input_rows": 0,
        "total_rows_merged": 0,
        "rows_removed": 0,
        "output_path": "",
        "success": False,
        "error_message": None,
    }

    log_dir = get_log_dir()

    try:
        # Step 1: Select files and output folder via GUI
        input_file, census_file, output_folder = select_excel_files()

        summary["input_file"] = input_file
        summary["census_file"] = census_file

        logger.info(f"Files selected:")
        logger.info(f"  Input file   : {input_file}")
        logger.info(f"  Census file  : {census_file}")
        logger.info(f"  Output folder: {output_folder}")

        # Step 2: Load input file
        # Auto-detects header row (row 1 or 2), case-insensitive, skips hidden sheets.
        # Raises ValueError with clear message if any required column is missing.
        df1 = load_excel_to_dataframe(
            input_file,
            sheet_name="Current",
            required_columns=REQUIRED_HEADERS_TYPE1,
        )
        logger.info(f"Input file loaded: {input_file} ({len(df1)} rows)")
        summary["total_input_rows"] = len(df1)

        # Step 3: Load employee census file
        emp_census_df = load_excel_to_dataframe(
            census_file,
            required_columns=REQUIRED_HEADERS_EMP_CENSUS,
        )
        logger.info(f"Census file loaded: {census_file} ({len(emp_census_df)} rows)")

        # Step 4: Run prechecks
        logger.info("=== Running Prechecks ===")
        run_prechecks_type1(input_file, df1)
        run_prechecks_emp_census(census_file, emp_census_df)
        logger.info("All prechecks passed.")

        # Step 5: Merge & generate output Excel in the user-selected folder
        logger.info("=== Running Merge Logic (Training & Gas Bonus) ===")
        merged_df, output_path, rows_removed = merge_training_and_gas_data(
            df1, emp_census_df, output_dir=output_folder
        )

        summary["total_rows_merged"] = len(merged_df)
        summary["rows_removed"] = rows_removed
        summary["output_path"] = output_path
        summary["success"] = True

        logger.info(f"Merge completed — Output: {output_path} | Rows: {len(merged_df)} | Removed: {rows_removed}")
        logger.info("=== Pipeline Finished Successfully ===")

    except Exception as e:
        logger.exception(f"Error in pipeline: {e}")
        summary["success"] = False
        summary["error_message"] = str(e)

    # Step 6: Always show result popup — success or failure
    show_result_popup(summary, log_dir)


if __name__ == "__main__":
    main()