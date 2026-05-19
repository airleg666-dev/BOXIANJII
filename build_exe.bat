@echo off
chcp 65001 > nul
set PYTHONPATH=c:\Users\lenovo\Desktop\BXJLS\1
cd /d c:\Users\lenovo\Desktop\BXJLS\1
c:\Users\lenovo\Desktop\BXJLS\1\venv\Scripts\pyinstaller.exe -w -F -n cableProcessMachine --add-data "par.csv;." --add-data "par_fixed.csv;." --add-data "ui;ui" --collect-all PyQt5 cableProcessMachine.py
pause
