@echo off
setlocal enabledelayedexpansion

set SOURCE_VENV=c:\users\lenovo\desktop\剥线机 临时\1\venv
set TARGET_VENV=C:\Users\lenovo\Desktop\BXJLS\1\venv

echo 源虚拟环境: %SOURCE_VENV%
echo 目标虚拟环境: %TARGET_VENV%
echo.

:: 导出源环境的包列表
echo 正在导出包列表...
%SOURCE_VENV%\Scripts\pip.exe freeze > packages_temp.txt

:: 在目标环境中重新安装所有包
echo 正在重新安装包到目标环境...
%TARGET_VENV%\Scripts\pip.exe install --upgrade -r packages_temp.txt

:: 删除临时文件
del packages_temp.txt

echo.
echo 验证目标环境...
%TARGET_VENV%\Scripts\pip.exe list

echo.
echo 环境同步完成！
pause
