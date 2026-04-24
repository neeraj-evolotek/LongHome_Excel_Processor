# CC Bonus Processor — Windows Build Guide

## Folder Structure Expected
```
excel_processor_project/
├── excel_processor_modules/
│   ├── __init__.py
│   ├── main.py
│   ├── precheck/
│   │   ├── __init__.py
│   │   └── precheck_module.py
│   ├── usecase_A/
│   │   ├── __init__.py
│   │   └── merge_action.py
│   └── utils/
│       ├── __init__.py
│       ├── file_selector.py
│       ├── io_utils.py
│       ├── log_utils.py
│       └── validator_utils.py
├── run_app.py               ← entry point (provided below)
├── cc_bonus.spec            ← PyInstaller spec file (provided below)
├── installer.iss            ← Inno Setup script (provided below)
└── assets/
    └── icon.ico             ← your app icon (optional, see note)
```

---

## Step 1 — Install Build Tools (run once)
Open a Command Prompt and run:
```
pip install pyinstaller
```
Download and install Inno Setup 6 from:
https://jrsoftware.org/isdl.php

---

## Step 2 — Build the Portable .exe with PyInstaller
From inside `excel_processor_project/`, run:
```
pyinstaller cc_bonus.spec
```
This will create:
- `dist/CCBonusProcessor/CCBonusProcessor.exe`  ← portable, share this folder as-is

---

## Step 3 — Build the Windows Installer with Inno Setup
1. Open Inno Setup Compiler
2. File → Open → select `installer.iss`
3. Click Build → Compile  (or press F9)
4. Installer will be created at:
   `Output/CC_Bonus_Processor_Setup.exe`

---

## Icon Note
- If you have a `.ico` file, place it at `assets/icon.ico`
- If not, remove the `icon=` lines from `cc_bonus.spec` and
  the `SetupIconFile` / `UninstallDisplayIcon` lines from `installer.iss`