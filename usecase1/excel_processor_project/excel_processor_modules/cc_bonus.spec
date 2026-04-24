# cc_bonus.spec  —  PyInstaller spec file for CC Bonus Processor
# Run from excel_processor_project\ with: pyinstaller cc_bonus.spec

import sys
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

block_cipher = None

hidden_imports = (
    collect_submodules('openpyxl') +
    collect_submodules('xlsxwriter') +
    collect_submodules('tkinter') +
    [
        'pandas',
        'pandas.io.formats.style',
        'excel_processor_modules',
        'excel_processor_modules.main',
        'excel_processor_modules.precheck.precheck_module',
        'excel_processor_modules.usecase_A.merge_action',
        'excel_processor_modules.utils.file_selector',
        'excel_processor_modules.utils.io_utils',
        'excel_processor_modules.utils.log_utils',
        'excel_processor_modules.utils.validator_utils',
    ]
)

a = Analysis(
    ['run_app.py'],
    pathex=['.'],
    binaries=[],
    datas=(
        collect_data_files('openpyxl') +
        collect_data_files('xlsxwriter')
    ),
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'pandas.tests'],  # Exclude unused heavy modules
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CCBonusProcessor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,              # No console window — GUI only
    icon='assets/icon.ico',   # Uncomment and add icon.ico to assets\ if you have one
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CCBonusProcessor',
)
