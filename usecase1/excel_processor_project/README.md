## 📌 Overview

The **Excel Processor Project** is a modular Python application designed to process Excel files by performing validation (prechecks) and executing defined use cases such as merging and splitting Excel data.

---

## 📂 Project Structure

```
Excel_Processor_Project/
│
├── config/
│   └── config.yaml
│
├── data/
│   ├── input/
│   ├── output/
│   │   └── Call Center Bonus.xlsx
│   └── temp/
│
├── excel_processor_modules/
│   ├── precheck/
│   │   ├── precheck_module.py
│   │   └── __init__.py
│   │
│   ├── usecase_A/
│   │   ├── merge_action.py
│   │   ├── split_action.py
│   │   └── __init__.py
│   │
│   ├── utils/
│   │   ├── file_selector.py
│   │   ├── io_utils.py
│   │   ├── log_utils.py
│   │   ├── validator_utils.py
│   │   └── __init__.py
│   │
│   ├── main.py
│   ├── run_app.py
│   ├── cc_bonus.spec
│   ├── installer.iss
│   ├── build_instructions.md
│   └── __init__.py
│
├── logs/
│   ├── usecase_A/
│   │   ├── merge_action.log
│   │   └── precheck.log
│   │
│   ├── io_utils.log
│   ├── main.log
│   ├── merge_action.log
│   ├── precheck.log
│   └── split_action.log
│
├── output/
│   └── merged_output.xlsx
│
├── tests/
│   └── fixtures/
│
├── README.md
└── requirements.txt

```

---

## ⚙️ Prerequisites

* Python **3.8 or above**
* pip (Python package manager)

---

## 📦 Installation Setup

### 1️⃣ Navigate to Project Root

Open terminal / command prompt and go to:

```bash
cd D:\Evolotek\LongHome_Excel_Processor\usecase1\excel_processor_project
```

---

### 2️⃣ Create Virtual Environment (Recommended)

```bash
python -m venv venv
```

---

### 3️⃣ Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / macOS

```bash
source venv/bin/activate
```

---

### 4️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Application

⚠️ Always run the application from the **project root directory**.

### ✅ Run Command

```bash
python -m excel_processor_modules.main
```

---

## 📥 Input Files

Place Excel files inside:

```
data/input/
```

---

## 📤 Output Files

Processed Excel files will be generated inside:

```
data/output/
```

---

## 📄 Configuration

Project configuration is controlled via:

```
config/config.yaml
```

Modify this file to change processing behavior or file paths.

---

## 🧾 Logs

Execution logs are stored in:

```
logs/
```

These logs help in debugging and tracking processing steps.

---

## 🧪 Running Tests (If Available)

If tests are implemented, run:

```bash
pytest
```

---

## ❗ Troubleshooting

### ModuleNotFoundError

Make sure you:

* Run the command from project root
* Use the `-m` module execution format

Correct:

```bash
python -m excel_processor_modules.main
```

Incorrect:

```bash
python excel_processor_modules/main.py
```

---

## 👨‍💻 Development Notes

* `main.py` is the project entry point
* `precheck` handles validations
* `usecase_A` contains business logic implementations
* `utils` contains reusable helper functions

---

## 📌 Best Practices

✔ Use virtual environment
✔ Keep input files inside `data/input`
✔ Check logs if execution fails
✔ Update `config.yaml` carefully

---