# Custom hook to bypass path encoding issues
import os
import sys

# Try to collect Qt dependencies
try:
    from PyInstaller.utils.hooks.qt import add_qt5_dependencies
    hiddenimports, binaries, datas = add_qt5_dependencies(__file__)
except Exception as e:
    print(f"Warning: Could not collect Qt dependencies: {e}")
    # Fallback to basic imports
    hiddenimports = [
        'PyQt5.QtCore',
        'PyQt5.QtGui', 
        'PyQt5.QtWidgets',
        'PyQt5.sip',
    ]
    binaries = []
    datas = []
