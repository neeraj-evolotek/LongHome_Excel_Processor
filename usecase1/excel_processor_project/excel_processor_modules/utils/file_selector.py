import tkinter as tk
from tkinter import filedialog, messagebox

def select_excel_files():
    """
    Opens a Tkinter window with three upload buttons:
    1. File Type 1
    2. File Type 2
    3. Employee Status List

    Returns:
        tuple(str, str, str): Paths of the three selected Excel files.
    """

    selected_files = {"type1": None, "type2": None, "status": None}

    def upload_file(file_type):
        file_path = filedialog.askopenfilename(
            title=f"Select {file_type} Excel file",
            filetypes=[("Excel files", "*.xlsx *.xls")],
        )
        if file_path:
            selected_files[file_type] = file_path
            labels[file_type].config(text=f"✅ {file_path}", fg="green")

    def process_files():
        if not all(selected_files.values()):
            messagebox.showerror("Error", "Please upload all three files before processing.")
            return
        root.quit()  # Close the window and continue

    # Create main window
    root = tk.Tk()
    root.title("Excel File Selection")
    root.geometry("600x300")
    root.resizable(False, False)

    # Title Label
    tk.Label(root, text="📂 Please upload the required Excel files", font=("Arial", 14, "bold")).pack(pady=15)

    frame = tk.Frame(root)
    frame.pack(pady=10)

    labels = {}

    # Upload buttons and labels
    for file_type, label_text in [
        ("type1", "Upload File Type 1:"),
        ("type2", "Upload File Type 2:"),
        ("status", "Upload Employee Status List:")
    ]:
        row = tk.Frame(frame)
        row.pack(fill="x", pady=5)

        tk.Label(row, text=label_text, width=25, anchor="w", font=("Arial", 11)).pack(side="left", padx=5)
        tk.Button(row, text="Browse", command=lambda t=file_type: upload_file(t), width=10).pack(side="left")
        lbl = tk.Label(row, text="No file selected", fg="gray", anchor="w")
        lbl.pack(side="left", padx=10)
        labels[file_type] = lbl

    # Process button
    tk.Button(root, text="Process", command=process_files, bg="#4CAF50", fg="white",
              font=("Arial", 12, "bold"), padx=20, pady=5).pack(pady=20)

    root.mainloop()
    root.destroy()

    return selected_files["type1"], selected_files["type2"], selected_files["status"]
