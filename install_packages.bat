@echo off
echo 开始安装虚拟环境包...
echo.

echo 1. 升级 pip...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe install --upgrade pip

echo.
echo 2. 安装 PyQt5...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe install PyQt5

echo.
echo 3. 安装 pyserial...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe install pyserial

echo.
echo 4. 安装 numpy...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe install numpy

echo.
echo 5. 安装 opencv-python...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe install opencv-python

echo.
echo 6. 安装 crcmod...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe install crcmod

echo.
echo 7. 安装 pyinstaller...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe install pyinstaller

echo.
echo ========================================
echo 安装完成！验证安装结果...
echo ========================================
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pip.exe list

echo.
echo 测试 PyQt5...
C:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\python.exe -c "from PyQt5.QtCore import QT_VERSION_STR, PYQT_VERSION_STR; print('PyQt5 version:', PYQT_VERSION_STR); print('Qt version:', QT_VERSION_STR)"

echo.
pause
