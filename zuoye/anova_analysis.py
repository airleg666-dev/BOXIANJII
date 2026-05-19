import pandas as pd
import numpy as np
from openpyxl import load_workbook

# 读取 Excel 文件
file_path = r'c:\Users\lenovo\Desktop\BXJLS\1\zuoye\表面粗糙度敏感性分析.xlsx'
df = pd.read_excel(file_path)

print("数据表结构：")
print(df.columns.tolist())
print("\n数据内容：")
print(df.to_string())

# 保存结果到新的 Excel 文件
output_path = r'c:\Users\lenovo\Desktop\BXJLS\1\zuoye\方差分析结果.xlsx'
df.to_excel(output_path, index=False)
print(f"\n结果已保存到：{output_path}")
