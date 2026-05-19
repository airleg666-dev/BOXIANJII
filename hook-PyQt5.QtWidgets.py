# Custom hook for QtWidgets
import os
import sys

try:
    from PyInstaller.utils.hooks.qt import add_qt5_dependencies
    hiddenimports, binaries, datas = add_qt5_dependencies(__file__)
except Exception as e:
    print(f"Warning: Could not collect Qt dependencies: {e}")
    hiddenimports = [
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
    ]
    binaries = []
    datas = []
