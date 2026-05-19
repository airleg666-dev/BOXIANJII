@echo off
chcp 65001 >nul
cd /d "%~dp0"

.venv\Scripts\pyinstaller.exe --clean --noconfirm --windowed --name cableProcessMachine --collect-all PyQt5 --add-data "ui;ui" --add-data "resources;resources" --add-data "msyh.ttf;." --add-data "config.json;." --add-data "par.csv;." --add-data "MvImport;MvImport" --hidden-import serial --hidden-import serial.tools.list_ports cableProcessMachine.py

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo 打包成功!
    echo ========================================
    echo.
    echo 可执行文件位置: dist\cableProcessMachine.exe
) else (
    echo.
    echo ========================================
    echo 打包失败!
    echo ========================================
)

pause
