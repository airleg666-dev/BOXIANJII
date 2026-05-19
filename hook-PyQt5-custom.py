"""
Custom hook to bypass PyQt5 path encoding issues
"""
from PyInstaller.utils.hooks.qt import add_qt5_dependencies

# Disable plugin collection to avoid path encoding issues
hiddenimports = [
    'PyQt5.QtCore',
    'PyQt5.QtGui',
    'PyQt5.QtWidgets',
]

binaries = []
datas = []

# Try to collect dependencies without plugins
try:
    hiddenimports, binaries, datas = add_qt5_dependencies(__file__)
except Exception as e:
    print(f"Warning: Could not collect PyQt5 dependencies: {e}")
    pass
