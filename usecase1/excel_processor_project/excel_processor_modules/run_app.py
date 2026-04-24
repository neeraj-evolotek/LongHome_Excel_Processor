# run_app.py  —  Entry point for PyInstaller
# This file sits at the project root and launches the app.
# PyInstaller needs a top-level script to bundle; this is it.

import sys
import os

# When running as a bundled .exe, ensure the package root is on sys.path
if getattr(sys, 'frozen', False):
    # Running inside PyInstaller bundle
    bundle_dir = sys._MEIPASS
    sys.path.insert(0, bundle_dir)

from excel_processor_modules.main import main

if __name__ == "__main__":
    main()