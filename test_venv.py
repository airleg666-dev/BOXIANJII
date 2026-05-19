import sys
print('Python:', sys.prefix)
import PyQt5
print('PyQt5 installed')
from PyQt5.QtCore import QT_VERSION_STR, PYQT_VERSION_STR
print('PyQt5 version:', PYQT_VERSION_STR)
print('Qt version:', QT_VERSION_STR)
