# 重新组织设备控制tab的脚本

$filePath = "c:\Users\lenovo\Desktop\剥线机 临时\1\ui\cableProcessMachineUIV2.py"
$content = Get-Content -Path $filePath -Raw

# 1. 在tab_2定义后添加新的tabWidget_3
$oldTab2Start = @"
        self.tab_2 = QtWidgets.QWidget()
        self.tab_2.setObjectName("tab_2")
        self.groupBox_3 = QtWidgets.QGroupBox(self.tab_2)
"@

$newTab2Start = @"
        self.tab_2 = QtWidgets.QWidget()
        self.tab_2.setObjectName("tab_2")
        self.tabWidget_3 = QtWidgets.QTabWidget(self.tab_2)
        self.tabWidget_3.setGeometry(scaled_rect(0, 0, 1940, 1080))
        font = QtGui.QFont()
        font.setPointSize(int(20 * self.scale_factor))
        self.tabWidget_3.setFont(font)
        self.tabWidget_3.setIconSize(QtCore.QSize(int(20 * self.scale_factor), int(20 * self.scale_factor)))
        self.tabWidget_3.setObjectName("tabWidget_3")
        
        # 纵切模块 tab
        self.tab_7 = QtWidgets.QWidget()
        self.tab_7.setObjectName("tab_7")
        self.groupBox_3 = QtWidgets.QGroupBox(self.tab_7)
"@

$content = $content.Replace($oldTab2Start, $newTab2Start)

# 2. 修改groupBox_7的父对象，从self.tab_2改为self.tab_8
$content = $content.Replace('self.groupBox_7 = QtWidgets.QGroupBox(self.tab_2)', 'self.groupBox_7 = QtWidgets.QGroupBox(self.tab_8)')

# 3. 修改groupBox_8的父对象，从self.tab_2改为self.tab_9
$content = $content.Replace('self.groupBox_8 = QtWidgets.QGroupBox(self.tab_2)', 'self.groupBox_8 = QtWidgets.QGroupBox(self.tab_9)')

# 4. 调整三个groupBox的尺寸和位置
$content = $content.Replace('self.groupBox_3.setGeometry(scaled_rect(20, 950, 1850, 431))', 'self.groupBox_3.setGeometry(scaled_rect(20, 10, 1850, 1020))')
$content = $content.Replace('self.groupBox_7.setGeometry(scaled_rect(20, 10, 1850, 360))', 'self.groupBox_7.setGeometry(scaled_rect(20, 10, 1850, 1020))')
$content = $content.Replace('self.groupBox_8.setGeometry(scaled_rect(20, 380, 1850, 560))', 'self.groupBox_8.setGeometry(scaled_rect(20, 10, 1850, 1020))')

# 5. 在groupBox_3定义之后添加tab_8和tab_9
# 找到groupBox_3结束、groupBox_7开始的位置，在中间插入tab_8和tab_9
# 先找到合适的位置插入
$insertPoint = '        self.groupBox_7 = QtWidgets.QGroupBox(self.tab_8)'
$insertContent = @"
        # 添加tab_8到tabWidget_3
        self.tabWidget_3.addTab(self.tab_7, "")
        
        # 环切模块 tab
        self.tab_8 = QtWidgets.QWidget()
        self.tab_8.setObjectName("tab_8")
        
"@
$content = $content.Replace($insertPoint, $insertContent + $insertPoint)

# 6. 在groupBox_7结束、groupBox_8开始的位置，添加tab_9
$insertPoint2 = '        self.groupBox_8 = QtWidgets.QGroupBox(self.tab_9)'
$insertContent2 = @"
        # 添加tab_8到tabWidget_3
        self.tabWidget_3.addTab(self.tab_8, "")
        
        # 传送模块 tab
        self.tab_9 = QtWidgets.QWidget()
        self.tab_9.setObjectName("tab_9")
        
"@
$content = $content.Replace($insertPoint2, $insertContent2 + $insertPoint2)

# 7. 在groupBox_8结束后添加tab_9到tabWidget_3
# 找到label_55的位置，在它之前插入
$insertPoint3 = '        self.label_55 = QtWidgets.QLabel(self.groupBox_8)'
$insertContent3 = @"
        # 添加tab_9到tabWidget_3
        self.tabWidget_3.addTab(self.tab_9, "")
        
"@
$content = $content.Replace($insertPoint3, $insertContent3 + $insertPoint3)

# 保存文件
[System.IO.File]::WriteAllText($filePath, $content, [System.Text.UTF8Encoding]::new($false))

Write-Host "Tab restructuring completed!"
