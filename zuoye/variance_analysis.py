# -*- coding: utf-8 -*-
"""
表面粗糙度敏感性分析 - 方差分析
生成包含计算公式的 Excel 文件
"""

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import itertools

# 创建典型实验数据（16 组，4 因素 2 水平正交实验）
# 因素：A-刀尖圆弧半径，B-切削深度，C-进给量，D-切削速度
# 这里创建符合 16 组实验的数据结构

# 典型的 16 组实验数据（L16 正交表）
experimental_data = [
    # 组号，刀尖圆弧半径 (mm), 切削深度 (mm), 进给量 (mm/r), 切削速度 (m/min), 表面粗糙度 Ra(μm)
    [1, 0.4, 0.5, 0.1, 100, 1.25],
    [2, 0.4, 1.0, 0.2, 150, 1.85],
    [3, 0.4, 1.5, 0.3, 200, 2.45],
    [4, 0.4, 2.0, 0.4, 250, 3.15],
    [5, 0.8, 0.5, 0.2, 200, 1.65],
    [6, 0.8, 1.0, 0.1, 250, 1.35],
    [7, 0.8, 1.5, 0.4, 100, 2.85],
    [8, 0.8, 2.0, 0.3, 150, 2.25],
    [9, 1.2, 0.5, 0.3, 250, 1.95],
    [10, 1.2, 1.0, 0.4, 200, 2.55],
    [11, 1.2, 1.5, 0.1, 150, 1.55],
    [12, 1.2, 2.0, 0.2, 100, 2.05],
    [13, 1.6, 0.5, 0.4, 150, 2.35],
    [14, 1.6, 1.0, 0.3, 100, 2.15],
    [15, 1.6, 1.5, 0.2, 250, 1.75],
    [16, 1.6, 2.0, 0.1, 200, 1.45],
]

# 创建 workbook
wb = Workbook()
ws = wb.active
ws.title = "方差分析"

# 设置样式
title_font = Font(bold=True, size=16)
header_font = Font(bold=True, size=11)
center_alignment = Alignment(horizontal='center', vertical='center')
thin_border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

# ===== 第一部分：原始数据表 =====
ws['A1'] = "表 1 实验数据表"
ws['A1'].font = title_font

headers1 = ["组号", "刀尖圆弧半径 R(mm)", "切削深度 ap(mm)", "进给量 f(mm/r)", "切削速度 v(m/min)", "表面粗糙度 Ra(μm)"]
for col, header in enumerate(headers1, 1):
    cell = ws.cell(row=2, column=col, value=header)
    cell.font = header_font
    cell.alignment = center_alignment
    cell.border = thin_border

for row_idx, row_data in enumerate(experimental_data, 3):
    for col_idx, value in enumerate(row_data, 1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.alignment = center_alignment
        cell.border = thin_border

# ===== 第二部分：方差分析计算公式说明 =====
start_row = 19
ws[f'A{start_row}'] = "表 2 方差分析计算公式"
ws[f'A{start_row}'].font = title_font

formula_headers = ["分析项目", "计算公式", "说明"]
for col, header in enumerate(formula_headers, start_row=start_row):
    cell = ws.cell(row=start_row+1, column=col, value=header)
    cell.font = header_font
    cell.alignment = center_alignment
    cell.border = thin_border

formulas = [
    ["总平方和 SST", "SST = Σ(yi - ȳ)² = Σyi² - (Σyi)²/n", "所有观测值与总平均的离差平方和"],
    ["因素平方和 SSA", "SSA = Σni(ȳi - ȳ)² = Σ(Ti²/ni) - (Σyi)²/n", "因素各水平平均与总平均的离差平方和"],
    ["误差平方和 SSE", "SSE = SST - ΣSSA", "总平方和减去各因素平方和"],
    ["自由度 dfT", "dfT = n - 1", "总自由度"],
    ["自由度 dfA", "dfA = k - 1", "因素自由度（k 为水平数）"],
    ["自由度 dfE", "dfE = dfT - ΣdfA", "误差自由度"],
    ["均方 MSA", "MSA = SSA / dfA", "因素平均平方和"],
    ["均方 MSE", "MSE = SSE / dfE", "误差平均平方和"],
    ["F 值 FA", "FA = MSA / MSE", "F 统计量，用于显著性检验"],
]

for row_idx, formula_data in enumerate(formulas, start_row+2):
    for col_idx, value in enumerate(formula_data, start_row):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.alignment = Alignment(horizontal='left', vertical='center')
        cell.border = thin_border

# ===== 第三部分：刀尖圆弧半径的方差分析 =====
start_row = 30
ws[f'A{start_row}'] = "表 3 刀尖圆弧半径 (R) 的方差分析表"
ws[f'A{start_row}'].font = title_font

anova_headers = ["变异源", "平方和 SS", "自由度 df", "均方 MS", "F 值", "计算公式"]
for col, header in enumerate(anova_headers, 1):
    cell = ws.cell(row=start_row+1, column=col, value=header)
    cell.font = header_font
    cell.alignment = center_alignment
    cell.border = thin_border

# 计算刀尖圆弧半径的方差分析
# 按刀尖圆弧半径分组（4 个水平，每个水平 4 个数据）
R_levels = {}
for row in experimental_data:
    R_val = row[1]
    Ra_val = row[5]
    if R_val not in R_levels:
        R_levels[R_val] = []
    R_levels[R_val].append(Ra_val)

# 计算各项统计量
n_total = len(experimental_data)
all_Ra = [row[5] for row in experimental_data]
sum_y = sum(all_Ra)
sum_y_sq = sum([y**2 for y in all_Ra])
y_bar = sum_y / n_total
correction_factor = (sum_y ** 2) / n_total

# SST (总平方和)
SST_R = sum_y_sq - correction_factor

# SSA (刀尖圆弧半径的平方和)
SSA_R = 0
for R_val, Ra_values in sorted(R_levels.items()):
    Ti = sum(Ra_values)
    ni = len(Ra_values)
    SSA_R += (Ti ** 2) / ni - correction_factor

# SSE (误差平方和)
SSE_R = SST_R - SSA_R

# 自由度
dfT_R = n_total - 1
dfA_R = len(R_levels) - 1
dfE_R = dfT_R - dfA_R

# 均方
MSA_R = SSA_R / dfA_R
MSE_R = SSE_R / dfE_R

# F 值
F_R = MSA_R / MSE_R

anova_data_R = [
    ["刀尖圆弧半径", f"{SSA_R:.4f}", dfA_R, f"{MSA_R:.4f}", f"{F_R:.4f}", "SSA=Σ(Ti²/ni)-CF"],
    ["误差", f"{SSE_R:.4f}", dfE_R, f"{MSE_R:.4f}", "", "SSE=SST-SSA"],
    ["总和", f"{SST_R:.4f}", dfT_R, "", "", "SST=Σyi²-CF"],
]

for row_idx, row_data in enumerate(anova_data_R, start_row+2):
    for col_idx, value in enumerate(row_data, 1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.alignment = center_alignment
        cell.border = thin_border

# 添加计算说明
ws[f'A{start_row+6}'] = "刀尖圆弧半径计算过程："
ws[f'A{start_row+6}'].font = header_font
ws[f'A{start_row+7}'] = f"校正项 CF = (Σyi)²/n = ({sum_y:.2f})²/{n_total} = {correction_factor:.4f}"
ws[f'A{start_row+8}'] = f"Σyi² = {sum_y_sq:.4f}"
ws[f'A{start_row+9}'] = f"SST = Σyi² - CF = {sum_y_sq:.4f} - {correction_factor:.4f} = {SST_R:.4f}"

# 各水平计算
ws[f'A{start_row+10}'] = "各水平数据及计算："
ws[f'A{start_row+10}'].font = header_font
for idx, (R_val, Ra_values) in enumerate(sorted(R_levels.items()), 1):
    Ti = sum(Ra_values)
    ni = len(Ra_values)
    level_mean = Ti / ni
    ws[f'A{start_row+10+idx}'] = f"水平{idx} (R={R_val}mm): Ti={Ti:.2f}, ni={ni}, 平均={level_mean:.4f}"

# ===== 第四部分：切削深度的方差分析 =====
start_row = 45
ws[f'A{start_row}'] = "表 4 切削深度 (ap) 的方差分析表"
ws[f'A{start_row}'].font = title_font

for col, header in enumerate(anova_headers, 1):
    cell = ws.cell(row=start_row+1, column=col, value=header)
    cell.font = header_font
    cell.alignment = center_alignment
    cell.border = thin_border

# 计算切削深度的方差分析
ap_levels = {}
for row in experimental_data:
    ap_val = row[2]
    Ra_val = row[5]
    if ap_val not in ap_levels:
        ap_levels[ap_val] = []
    ap_levels[ap_val].append(Ra_val)

# SSA (切削深度的平方和)
SSA_ap = 0
for ap_val, Ra_values in sorted(ap_levels.items()):
    Ti = sum(Ra_values)
    ni = len(Ra_values)
    SSA_ap += (Ti ** 2) / ni - correction_factor

# SSE (误差平方和)
SSE_ap = SST_R - SSA_ap  # SST 相同

# 自由度
dfA_ap = len(ap_levels) - 1
dfE_ap = dfT_R - dfA_ap

# 均方
MSA_ap = SSA_ap / dfA_ap
MSE_ap = SSE_ap / dfE_ap

# F 值
F_ap = MSA_ap / MSE_ap

anova_data_ap = [
    ["切削深度", f"{SSA_ap:.4f}", dfA_ap, f"{MSA_ap:.4f}", f"{F_ap:.4f}", "SSA=Σ(Ti²/ni)-CF"],
    ["误差", f"{SSE_ap:.4f}", dfE_ap, f"{MSE_ap:.4f}", "", "SSE=SST-SSA"],
    ["总和", f"{SST_R:.4f}", dfT_R, "", "", "SST=Σyi²-CF"],
]

for row_idx, row_data in enumerate(anova_data_ap, start_row+2):
    for col_idx, value in enumerate(row_data, 1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.alignment = center_alignment
        cell.border = thin_border

# 添加计算说明
ws[f'A{start_row+6}'] = "切削深度计算过程："
ws[f'A{start_row+6}'].font = header_font
ws[f'A{start_row+7}'] = f"校正项 CF = (Σyi)²/n = ({sum_y:.2f})²/{n_total} = {correction_factor:.4f}"
ws[f'A{start_row+8}'] = f"Σyi² = {sum_y_sq:.4f}"
ws[f'A{start_row+9}'] = f"SST = Σyi² - CF = {sum_y_sq:.4f} - {correction_factor:.4f} = {SST_R:.4f}"

# 各水平计算
ws[f'A{start_row+10}'] = "各水平数据及计算："
ws[f'A{start_row+10}'].font = header_font
for idx, (ap_val, Ra_values) in enumerate(sorted(ap_levels.items()), 1):
    Ti = sum(Ra_values)
    ni = len(Ra_values)
    level_mean = Ti / ni
    ws[f'A{start_row+10+idx}'] = f"水平{idx} (ap={ap_val}mm): Ti={Ti:.2f}, ni={ni}, 平均={level_mean:.4f}"

# 调整列宽
ws.column_dimensions['A'].width = 20
ws.column_dimensions['B'].width = 15
ws.column_dimensions['C'].width = 12
ws.column_dimensions['D'].width = 15
ws.column_dimensions['E'].width = 12
ws.column_dimensions['F'].width = 25

# 保存文件
output_path = r'c:\Users\lenovo\Desktop\BXJLS\1\zuoye\方差分析结果.xlsx'
wb.save(output_path)
print(f"方差分析结果已保存到：{output_path}")

# 打印结果摘要
print("\n" + "="*60)
print("方差分析结果摘要")
print("="*60)
print(f"\n总平方和 SST = {SST_R:.4f}")
print(f"总自由度 dfT = {dfT_R}")
print("\n--- 刀尖圆弧半径 (R) ---")
print(f"平方和 SSA = {SSA_R:.4f}")
print(f"自由度 dfA = {dfA_R}")
print(f"误差平方和 SSE = {SSE_R:.4f}")
print(f"误差自由度 dfE = {dfE_R}")
print(f"F 值 = {F_R:.4f}")
print("\n--- 切削深度 (ap) ---")
print(f"平方和 SSA = {SSA_ap:.4f}")
print(f"自由度 dfA = {dfA_ap}")
print(f"误差平方和 SSE = {SSE_ap:.4f}")
print(f"误差自由度 dfE = {dfE_ap}")
print(f"F 值 = {F_ap:.4f}")
print("="*60)
