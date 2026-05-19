@echo off
chcp 65001 >nul
echo 表面粗糙度敏感性分析 - 方差分析计算工具
echo ==========================================
echo.
echo 请在 Excel 中打开"表面粗糙度敏感性分析.xlsx"文件
echo 然后按照以下步骤操作：
echo.
echo 步骤 1: 确认数据格式
echo   - A 列：组号
echo   - B 列：刀尖圆弧半径 (mm)
echo   - C 列：切削深度 (mm)
echo   - D 列：进给量 (mm/r)
echo   - E 列：切削速度 (m/min)
echo   - F 列：表面粗糙度 Ra(μm)
echo.
echo 步骤 2: 使用 VBA 宏进行方差分析
echo   1. 按 Alt+F11 打开 VBA 编辑器
echo   2. 点击"插入"-"模块"
echo   3. 复制粘贴"ANOVA_Macro.bas"文件中的代码
echo   4. 按 F5 运行宏"ANOVA_Analysis"
echo.
echo 步骤 3: 查看结果
echo   方差分析结果将保存在新的工作表"方差分析结果"中
echo.
echo 步骤 4: 手动计算公式（可选）
echo   可参考"方差分析计算公式说明.txt"文件
echo.
echo ==========================================
echo 已创建以下文件：
echo   1. variance_analysis.py - Python 计算脚本
echo   2. 方差分析计算公式说明.txt - 详细公式说明
echo   3. ANOVA_Macro.bas - Excel VBA 宏代码
echo   4. create_excel_template.bat - 本批处理文件
echo.
echo 按任意键退出...
pause >nul
