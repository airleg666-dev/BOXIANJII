import sys
import PyQt5
print("Environment setup complete")
print("Python:", sys.prefix)
from PyQt5.QtCore import QT_VERSION_STR, PYQT_VERSION_STR
print("PyQt5 version:", PYQT_VERSION_STR)
print("Qt version:", QT_VERSION_STR)
