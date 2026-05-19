# -*- coding: utf-8 -*-

import sys
from cx_Freeze import setup, Executable

# 收集PyQt5的所有依赖
includes = [
    'PyQt5.sip',
    'PyQt5.QtCore',
    'PyQt5.QtGui',
    'PyQt5.QtWidgets',
    'serial',
    'serial.tools.list_ports',
    'numpy',
    'crcmod',
    'cv2',
]

# 需要包含的文件和目录
include_files = [
    ('ui', 'ui'),
    ('resources', 'resources'),
    ('msyh.ttf', 'msyh.ttf'),
    ('config.json', 'config.json'),
    ('par.csv', 'par.csv'),
    ('MvImport', 'MvImport'),
]

# 基础配置
base = None
if sys.platform == 'win32':
    base = 'Win32GUI'

# 构建配置
build_exe_options = {
    'packages': includes,
    'includes': includes,
    'excludes': [],
    'include_files': include_files,
    'optimize': 0,
    'zip_include_packages': '*',
    'zip_exclude_packages': [],
}

# 执行配置
bdist_msi_options = {
    'upgrade_code': '{A9B4C8E1-D3F2-4B5A-9C6D-1E2F3A4B5C6D}',
}

setup(
    name='cableProcessMachine',
    version='1.0.0',
    description='剥线机控制程序',
    options={
        'build_exe': build_exe_options,
        'bdist_msi': bdist_msi_options,
    },
    executables=[
        Executable(
            'cableProcessMachine.py',
            base=base,
            target_name='cableProcessMachine.exe',
            icon=None,
        )
    ]
)
