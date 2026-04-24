# file name : excel_processor_modules\main.py

import os
import pandas as pd
from excel_processor_modules.utils.file_selector import select_excel_files, show_result_popup
from excel_processor_modules.utils.io_utils import load_excel_to_dataframe, CENSUS_REQUIRED_COLUMNS
from excel_processor_modules.utils.log_utils import get_logger, get_log_dir
from excel_processor_modules.precheck.precheck_module import run_prechecks
from excel_processor_modules.usecase_A.merge_action import merge_dataframes


logger = get_logger("main")


def main():
    logger.info("=== Excel Processing Pipeline Started ===")

    summary = {
        "total_input_files": 0,
        "valid_input_files": 0,
        "skipped_input_files": [],
        "total_input_rows": 0,
        "census_file": "",
        "total_rows_merged": 0,
        "rows_removed": 0,
        "output_path": "",
        "success": False,
        "error_message": None
    }

    log_dir = get_log_dir()

    try:
        # Step 1: Select files and output folder via GUI
        input_files, census_file, output_folder = select_excel_files()

        summary["total_input_files"] = len(input_files)
        summary["census_file"] = census_file

        logger.info(f"{len(input_files)} input file(s) selected.")
        for i, f in enumerate(input_files, 1):
            logger.info(f"  Input file {i}: {f}")
        logger.info(f"  Employee Census file: {census_file}")
        logger.info(f"  Output folder: {output_folder}")

        # Step 2: Load and precheck each input file
        all_input_dfs = []

        for file_path in input_files:
            try:
                df = load_excel_to_dataframe(file_path)
                run_prechecks(file_path, df)
                all_input_dfs.append(df)
                logger.info(f"Input file loaded and checked: {file_path} ({len(df)} rows)")
            except Exception as e:
                logger.warning(f"Skipping file '{file_path}' due to error: {e}")
                summary["skipped_input_files"].append(os.path.basename(file_path))

        if not all_input_dfs:
            raise RuntimeError("No valid input files could be loaded. Please check the selected files.")

        summary["valid_input_files"] = len(all_input_dfs)

        # Step 3: Load and precheck employee census file
        census_df = load_excel_to_dataframe(
            census_file,
            required_cols=CENSUS_REQUIRED_COLUMNS,
            scan_all_sheets=True
        )
        run_prechecks(
            census_file,
            census_df,
            required_columns=["Full Name", "Position ID", "Position Status"]
        )
        logger.info(f"Employee census file loaded and checked: {census_file} ({len(census_df)} rows)")

        # Step 4: Combine all input DataFrames
        combined_input_df = pd.concat(all_input_dfs, ignore_index=True)
        summary["total_input_rows"] = len(combined_input_df)
        logger.info(f"Combined input rows: {len(combined_input_df)}")

        # Step 5: Merge and save to user-selected output folder
        merged_df, output_path, rows_removed = merge_dataframes(
            combined_input_df,
            census_df,
            output_dir=output_folder
        )

        summary["total_rows_merged"] = len(merged_df)
        summary["rows_removed"] = rows_removed
        summary["output_path"] = output_path
        summary["success"] = True

        logger.info("=== Excel Processing Pipeline Finished Successfully ===")

    except Exception as e:
        logger.exception(f"Error in main: {e}")
        summary["success"] = False
        summary["error_message"] = str(e)

    # Step 6: Show result popup to client
    show_result_popup(summary, log_dir)


if __name__ == "__main__":
    main()