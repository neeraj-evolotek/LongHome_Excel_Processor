# file name : excel_processor_modules\utils\file_selector.py

import tkinter as tk
from tkinter import filedialog, messagebox
import os

MAX_INPUT_FILES = 20


def select_excel_files():
    """
    Opens a Tkinter window with three sections:
    1. Input Files        — select between 1 and 20 Excel files at once.
    2. Employee Census    — select exactly 1 Excel file.
    3. Output Folder      — select the folder where the output file will be saved.

    Returns:
        tuple(list[str], str, str):
            - List of selected input file paths (1–20 files).
            - Path of the employee census Excel file.
            - Path of the selected output folder.
    """

    selected = {"input_files": [], "census": None, "output_folder": None}

    def upload_input_files():
        paths = filedialog.askopenfilenames(
            title="Select Input Excel Files (up to 20)",
            filetypes=[("Excel files", "*.xlsx *.xls")],
        )
        if paths:
            limited = list(paths[:MAX_INPUT_FILES])
            selected["input_files"] = limited
            input_label.config(text=f"✅ {len(limited)} file(s) selected", fg="green")
            input_listbox.delete(0, tk.END)
            for p in limited:
                input_listbox.insert(tk.END, p)
            if len(paths) > MAX_INPUT_FILES:
                messagebox.showwarning(
                    "File Limit",
                    f"Only the first {MAX_INPUT_FILES} files were selected. "
                    f"{len(paths) - MAX_INPUT_FILES} file(s) were ignored."
                )

    def upload_census_file():
        path = filedialog.askopenfilename(
            title="Select Employee Census Excel File",
            filetypes=[("Excel files", "*.xlsx *.xls")],
        )
        if path:
            selected["census"] = path
            census_label.config(text=f"✅ {path}", fg="green")

    def select_output_folder():
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            selected["output_folder"] = folder
            output_label.config(text=f"✅ {folder}", fg="green")

    def process_files():
        if not selected["input_files"]:
            messagebox.showerror("Error", "Please select at least one input file.")
            return
        if not selected["census"]:
            messagebox.showerror("Error", "Please upload the Employee Census file.")
            return
        if not selected["output_folder"]:
            messagebox.showerror("Error", "Please select an output folder.")
            return
        root.quit()

    # ── Main window ──────────────────────────────────────────────────────────
    root = tk.Tk()
    root.title("Call Center Bonus — File Selection")
    root.geometry("700x560")
    root.resizable(False, False)

    tk.Label(
        root,
        text="📂 Please upload the required Excel files",
        font=("Arial", 14, "bold")
    ).pack(pady=12)

    # ── Input Files Section ──────────────────────────────────────────────────
    input_frame = tk.LabelFrame(
        root, text="  Input Files (1 – 20 files)  ",
        font=("Arial", 11, "bold"), padx=10, pady=8
    )
    input_frame.pack(fill="x", padx=20, pady=(0, 8))

    top_row = tk.Frame(input_frame)
    top_row.pack(fill="x")
    tk.Button(top_row, text="Browse Files", command=upload_input_files, width=14).pack(side="left")
    input_label = tk.Label(top_row, text="No files selected", fg="gray", anchor="w")
    input_label.pack(side="left", padx=10)

    list_frame = tk.Frame(input_frame)
    list_frame.pack(fill="x", pady=(6, 0))
    scrollbar = tk.Scrollbar(list_frame, orient="vertical")
    input_listbox = tk.Listbox(
        list_frame, height=5,
        yscrollcommand=scrollbar.set,
        font=("Courier", 9), fg="#333"
    )
    scrollbar.config(command=input_listbox.yview)
    scrollbar.pack(side="right", fill="y")
    input_listbox.pack(side="left", fill="x", expand=True)

    # ── Employee Census Section ──────────────────────────────────────────────
    census_frame = tk.LabelFrame(
        root, text="  Employee Census File  ",
        font=("Arial", 11, "bold"), padx=10, pady=8
    )
    census_frame.pack(fill="x", padx=20, pady=(0, 8))

    census_row = tk.Frame(census_frame)
    census_row.pack(fill="x")
    tk.Button(census_row, text="Browse File", command=upload_census_file, width=14).pack(side="left")
    census_label = tk.Label(census_row, text="No file selected", fg="gray", anchor="w")
    census_label.pack(side="left", padx=10)

    # ── Output Folder Section ────────────────────────────────────────────────
    output_frame = tk.LabelFrame(
        root, text="  Output Folder  ",
        font=("Arial", 11, "bold"), padx=10, pady=8
    )
    output_frame.pack(fill="x", padx=20, pady=(0, 12))

    output_row = tk.Frame(output_frame)
    output_row.pack(fill="x")
    tk.Button(output_row, text="Browse Folder", command=select_output_folder, width=14).pack(side="left")
    output_label = tk.Label(output_row, text="No folder selected", fg="gray", anchor="w")
    output_label.pack(side="left", padx=10)

    # ── Process Button ───────────────────────────────────────────────────────
    tk.Button(
        root, text="Process",
        command=process_files,
        bg="#4CAF50", fg="white",
        font=("Arial", 12, "bold"),
        padx=20, pady=5
    ).pack(pady=10)

    root.mainloop()
    try:
        root.destroy()
    except Exception:
        pass

    return selected["input_files"], selected["census"], selected["output_folder"]


def show_result_popup(summary: dict, log_dir: str):
    """
    Shows a clean result summary popup to the client after processing completes.

    Args:
        summary (dict): Dictionary with processing results. Keys:
            - total_input_files (int)
            - valid_input_files (int)
            - skipped_input_files (list[str])
            - total_input_rows (int)
            - census_file (str)
            - total_rows_merged (int)
            - rows_removed (int)
            - output_path (str)
            - success (bool)
            - error_message (str or None)
        log_dir (str): Path to the log directory (shown in the popup).
    """
    root = tk.Tk()
    root.title("Call Center Bonus — Processing Complete")
    root.geometry("560x420")
    root.resizable(False, False)

    if summary.get("success"):
        # ── Success ──────────────────────────────────────────────────────────
        tk.Label(
            root, text="✅  Processing Complete",
            font=("Arial", 15, "bold"), fg="#2e7d32"
        ).pack(pady=(20, 10))

        frame = tk.Frame(root, padx=30)
        frame.pack(fill="x")

        def add_row(label, value, fg="black"):
            row = tk.Frame(frame)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, font=("Arial", 10, "bold"), width=28, anchor="w").pack(side="left")
            tk.Label(row, text=str(value), font=("Arial", 10), fg=fg, anchor="w").pack(side="left")

        add_row("Input files selected:", summary["total_input_files"])
        add_row("Input files processed:", summary["valid_input_files"])

        if summary["skipped_input_files"]:
            add_row("Files skipped:", ", ".join(summary["skipped_input_files"]), fg="#c62828")

        add_row("Total input rows loaded:", summary["total_input_rows"])
        add_row("Census file used:", os.path.basename(summary["census_file"]))
        add_row("Rows in output:", summary["total_rows_merged"], fg="#2e7d32")

        if summary["rows_removed"] > 0:
            add_row("Rows removed (name mismatch):", summary["rows_removed"], fg="#e65100")

        add_row("Output saved to:", summary["output_path"])

        tk.Frame(root, height=1, bg="#ccc").pack(fill="x", padx=30, pady=10)

        tk.Label(
            root,
            text=f"📋 Logs saved to:\n{log_dir}",
            font=("Arial", 9), fg="#555", justify="center"
        ).pack()

        tk.Button(
            root, text="Open Output File",
            command=lambda: os.startfile(summary["output_path"]),
            bg="#1565c0", fg="white",
            font=("Arial", 11, "bold"),
            padx=15, pady=4
        ).pack(pady=(10, 4))

        tk.Button(
            root, text="Close",
            command=root.destroy,
            font=("Arial", 10),
            padx=15, pady=4
        ).pack()

    else:
        # ── Failure ──────────────────────────────────────────────────────────
        tk.Label(
            root, text="❌  Processing Failed",
            font=("Arial", 15, "bold"), fg="#c62828"
        ).pack(pady=(20, 10))

        msg_frame = tk.Frame(root, padx=30)
        msg_frame.pack(fill="x")

        tk.Label(
            msg_frame,
            text=summary.get("error_message", "An unknown error occurred."),
            font=("Arial", 10), fg="#c62828",
            wraplength=480, justify="left"
        ).pack(anchor="w")

        tk.Frame(root, height=1, bg="#ccc").pack(fill="x", padx=30, pady=10)

        tk.Label(
            root,
            text=f"📋 Check logs for details:\n{log_dir}",
            font=("Arial", 9), fg="#555", justify="center"
        ).pack()

        tk.Button(
            root, text="Close",
            command=root.destroy,
            font=("Arial", 10),
            padx=15, pady=4
        ).pack(pady=15)

    root.mainloop()
    try:
        root.destroy()
    except Exception:
        pass