# file name : excel_processor_modules\utils\file_selector.py

import tkinter as tk
from tkinter import filedialog, messagebox
import os


def select_excel_files():
    """
    Opens a Tkinter window with three sections:
    1. Input File (File Type 1)  — select exactly 1 Excel file.
    2. Employee Census File      — select exactly 1 Excel file.
    3. Output Folder             — select the folder where output will be saved.

    Returns:
        tuple(str, str, str):
            - Path of the input Excel file (File Type 1).
            - Path of the employee census Excel file.
            - Path of the selected output folder.
    """
    selected = {"type1": None, "census": None, "output_folder": None}

    def upload_file(key, title):
        path = filedialog.askopenfilename(
            title=title,
            filetypes=[("Excel files", "*.xlsx *.xls")],
        )
        if path:
            selected[key] = path
            labels[key].config(text=f"✅ {path}", fg="green")

    def select_output_folder():
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            selected["output_folder"] = folder
            labels["output_folder"].config(text=f"✅ {folder}", fg="green")

    def process_files():
        if not selected["type1"]:
            messagebox.showerror("Error", "Please select the Input File (File Type 1).")
            return
        if not selected["census"]:
            messagebox.showerror("Error", "Please select the Employee Census file.")
            return
        if not selected["output_folder"]:
            messagebox.showerror("Error", "Please select an Output Folder.")
            return
        root.quit()

    # ── Main window ──────────────────────────────────────────────────────────
    root = tk.Tk()
    root.title("Training & Gas Bonus — File Selection")
    root.geometry("680x380")
    root.resizable(False, False)

    tk.Label(
        root,
        text="📂 Please upload the required Excel files",
        font=("Arial", 14, "bold")
    ).pack(pady=12)

    labels = {}

    # ── Input File Section ───────────────────────────────────────────────────
    input_frame = tk.LabelFrame(
        root, text="  Input File (File Type 1)  ",
        font=("Arial", 11, "bold"), padx=10, pady=8
    )
    input_frame.pack(fill="x", padx=20, pady=(0, 8))

    input_row = tk.Frame(input_frame)
    input_row.pack(fill="x")
    tk.Button(
        input_row, text="Browse File",
        command=lambda: upload_file("type1", "Select Input Excel File (File Type 1)"),
        width=14
    ).pack(side="left")
    labels["type1"] = tk.Label(input_row, text="No file selected", fg="gray", anchor="w")
    labels["type1"].pack(side="left", padx=10)

    # ── Employee Census Section ──────────────────────────────────────────────
    census_frame = tk.LabelFrame(
        root, text="  Employee Census File  ",
        font=("Arial", 11, "bold"), padx=10, pady=8
    )
    census_frame.pack(fill="x", padx=20, pady=(0, 8))

    census_row = tk.Frame(census_frame)
    census_row.pack(fill="x")
    tk.Button(
        census_row, text="Browse File",
        command=lambda: upload_file("census", "Select Employee Census Excel File"),
        width=14
    ).pack(side="left")
    labels["census"] = tk.Label(census_row, text="No file selected", fg="gray", anchor="w")
    labels["census"].pack(side="left", padx=10)

    # ── Output Folder Section ────────────────────────────────────────────────
    output_frame = tk.LabelFrame(
        root, text="  Output Folder  ",
        font=("Arial", 11, "bold"), padx=10, pady=8
    )
    output_frame.pack(fill="x", padx=20, pady=(0, 12))

    output_row = tk.Frame(output_frame)
    output_row.pack(fill="x")
    tk.Button(
        output_row, text="Browse Folder",
        command=select_output_folder,
        width=14
    ).pack(side="left")
    labels["output_folder"] = tk.Label(output_row, text="No folder selected", fg="gray", anchor="w")
    labels["output_folder"].pack(side="left", padx=10)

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

    return selected["type1"], selected["census"], selected["output_folder"]


def show_result_popup(summary: dict, log_dir: str):
    """
    Shows a result summary popup after processing completes.

    Args:
        summary (dict): Processing results. Keys:
            - input_file (str)
            - census_file (str)
            - total_input_rows (int)
            - total_rows_merged (int)
            - rows_removed (int)
            - output_path (str)
            - success (bool)
            - error_message (str or None)
        log_dir (str): Path to the log directory (shown in the popup).
    """
    root = tk.Tk()
    root.title("Training & Gas Bonus — Processing Complete")
    root.geometry("580x420")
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
            tk.Label(row, text=str(value), font=("Arial", 10), fg=fg, anchor="w", wraplength=300).pack(side="left")

        add_row("Input file:", os.path.basename(summary.get("input_file", "")))
        add_row("Census file:", os.path.basename(summary.get("census_file", "")))
        add_row("Total input rows loaded:", summary.get("total_input_rows", 0))
        add_row("Rows in output:", summary.get("total_rows_merged", 0), fg="#2e7d32")

        if summary.get("rows_removed", 0) > 0:
            add_row("Rows removed (name mismatch):", summary["rows_removed"], fg="#e65100")

        add_row("Output saved to:", summary.get("output_path", ""))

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
            wraplength=500, justify="left"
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