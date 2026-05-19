@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo 开始打包程序...
echo ========================================
echo.

.venv\Scripts\pyinstaller.exe --clean --noconfirm --windowed --name cableProcessMachine --collect-all PyQt5 --add-data "ui;ui" --add-data "resources;resources" --add-data "config.json;." --add-data "par.csv;." --add-data "MvImport;MvImport" --add-data "database;database" --hidden-import serial --hidden-import serial.tools.list_ports cableProcessMachine.py

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo 打包成功!
    echo ========================================
    echo.
    echo 可执行文件位置: dist\cableProcessMachine.exe
    echo.
    echo 正在复制额外的资源文件...
    
    if not exist "dist\database" mkdir "dist\database"
    if exist "database\CableUnwrapMachine.db" copy "database\CableUnwrapMachine.db" "dist\database\"
    
    echo.
    echo 打包完成!
) else (
    echo.
    echo ========================================
    echo 打包失败!
    echo ========================================
)

pause
