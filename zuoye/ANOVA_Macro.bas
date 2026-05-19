' ============================================================================
' 表面粗糙度敏感性分析 - 方差分析 VBA 宏
' ============================================================================
' 使用方法：
' 1. 在 Excel 中按 Alt+F11 打开 VBA 编辑器
' 2. 插入 -> 模块，粘贴此代码
' 3. 确保数据格式：A 列组号，B 列刀尖圆弧半径，C 列切削深度，F 列表面粗糙度
' 4. 运行宏 ANOVA_Analysis
' ============================================================================

Option Explicit

' 主程序：执行方差分析
Sub ANOVA_Analysis()
    Dim ws As Worksheet
    Dim lastRow As Long
    Dim i As Long
    
    ' 创建或清除结果工作表
    On Error Resume Next
    Set ws = Worksheets("方差分析结果")
    If ws Is Nothing Then
        Set ws = Worksheets.Add
        ws.Name = "方差分析结果"
    Else
        ws.Cells.Clear
    End If
    On Error GoTo 0
    
    ' 设置结果表
    ws.Range("A1").Value = "表面粗糙度敏感性分析 - 方差分析结果"
    ws.Range("A1").Font.Bold = True
    ws.Range("A1").Font.Size = 16
    
    ' 执行刀尖圆弧半径的方差分析
    Call ANOVA_Factor(ws, "刀尖圆弧半径", 2, 6, 3)
    
    ' 执行切削深度的方差分析
    Call ANOVA_Factor(ws, "切削深度", 3, 6, 18)
    
    ' 添加计算公式说明
    Call AddFormulaExplanation(ws, 35)
    
    MsgBox "方差分析完成！结果已保存到'方差分析结果'工作表", vbInformation
End Sub

' 单因素方差分析子程序
Sub ANOVA_Factor(ws As Worksheet, factorName As String, factorCol As Long, _
                 resultCol As Long, startRow As Long)
    
    Dim dataWs As Worksheet
    Dim lastRow As Long
    Dim i As Long
    Dim ySum As Double, ySumSq As Double
    Dim CF As Double, SST As Double
    Dim levels As Object
    Dim levelKey As Variant
    Dim SSA As Double, SSE As Double
    Dim dfT As Long, dfA As Long, dfE As Long
    Dim MSA As Double, MSE As Double, FVal As Double
    Dim levelData As Collection
    Dim Ti As Double, ni As Long
    
    Set dataWs = Worksheets(1) ' 假设数据在第一个工作表
    lastRow = dataWs.Cells(dataWs.Rows.Count, factorCol).End(xlUp).Row
    
    ' 计算总和统计量（使用 F 列表面粗糙度数据）
    ySum = Application.WorksheetFunction.Sum(dataWs.Range("F2:F" & lastRow))
    ySumSq = Application.WorksheetFunction.SumSq(dataWs.Range("F2:F" & lastRow))
    
    Dim n As Long
    n = lastRow - 1 ' 数据组数（减去表头）
    
    ' 校正项
    CF = (ySum ^ 2) / n
    
    ' 总平方和
    SST = ySumSq - CF
    
    ' 收集因素各水平的数据
    Set levels = CreateObject("Scripting.Dictionary")
    
    For i = 2 To lastRow
        levelKey = dataWs.Cells(i, factorCol).Value
        If Not levels.Exists(levelKey) Then
            Set levelData = New Collection
            levels.Add levelKey, levelData
        End If
        levels(levelKey).Add dataWs.Cells(i, 6).Value ' F 列数据
    Next i
    
    ' 计算因素平方和 SSA
    SSA = 0
    For Each levelKey In levels.Keys
        Set levelData = levels(levelKey)
        Ti = 0
        ni = levelData.Count
        For i = 1 To ni
            Ti = Ti + levelData(i)
        Next i
        SSA = SSA + (Ti ^ 2) / ni
    Next levelKey
    SSA = SSA - CF
    
    ' 误差平方和
    SSE = SST - SSA
    
    ' 自由度
    dfT = n - 1
    dfA = levels.Count - 1
    dfE = dfT - dfA
    
    ' 均方
    If dfA > 0 Then MSA = SSA / dfA Else MSA = 0
    If dfE > 0 Then MSE = SSE / dfE Else MSE = 0
    
    ' F 值
    If MSE > 0 Then FVal = MSA / MSE Else FVal = 0
    
    ' 输出结果到工作表
    ws.Cells(startRow, resultCol).Value = factorName & "方差分析表"
    ws.Cells(startRow, resultCol).Font.Bold = True
    ws.Cells(startRow, resultCol).Font.Size = 14
    
    ' 表头
    ws.Cells(startRow + 2, resultCol).Value = "变异源"
    ws.Cells(startRow + 2, resultCol + 1).Value = "平方和 SS"
    ws.Cells(startRow + 2, resultCol + 2).Value = "自由度 df"
    ws.Cells(startRow + 2, resultCol + 3).Value = "均方 MS"
    ws.Cells(startRow + 2, resultCol + 4).Value = "F 值"
    ws.Cells(startRow + 2, resultCol + 5).Value = "计算公式"
    
    ' 设置表头格式
    With ws.Range(ws.Cells(startRow + 2, resultCol), ws.Cells(startRow + 2, resultCol + 5))
        .Font.Bold = True
        .HorizontalAlignment = xlCenter
        .VerticalAlignment = xlCenter
        .Borders.LineStyle = xlContinuous
    End With
    
    ' 方差分析表数据
    ws.Cells(startRow + 3, resultCol).Value = factorName
    ws.Cells(startRow + 3, resultCol + 1).Value = Format(SSA, "0.0000")
    ws.Cells(startRow + 3, resultCol + 2).Value = dfA
    ws.Cells(startRow + 3, resultCol + 3).Value = Format(MSA, "0.0000")
    ws.Cells(startRow + 3, resultCol + 4).Value = Format(FVal, "0.0000")
    ws.Cells(startRow + 3, resultCol + 5).Value = "SSA=Σ(Ti²/ni)-CF"
    
    ws.Cells(startRow + 4, resultCol).Value = "误差"
    ws.Cells(startRow + 4, resultCol + 1).Value = Format(SSE, "0.0000")
    ws.Cells(startRow + 4, resultCol + 2).Value = dfE
    ws.Cells(startRow + 4, resultCol + 3).Value = Format(MSE, "0.0000")
    ws.Cells(startRow + 4, resultCol + 5).Value = "SSE=SST-SSA"
    
    ws.Cells(startRow + 5, resultCol).Value = "总和"
    ws.Cells(startRow + 5, resultCol + 1).Value = Format(SST, "0.0000")
    ws.Cells(startRow + 5, resultCol + 2).Value = dfT
    ws.Cells(startRow + 5, resultCol + 5).Value = "SST=Σyi²-CF"
    
    ' 设置数据区域格式
    With ws.Range(ws.Cells(startRow + 3, resultCol), ws.Cells(startRow + 5, resultCol + 5))
        .HorizontalAlignment = xlCenter
        .VerticalAlignment = xlCenter
        .Borders.LineStyle = xlContinuous
    End With
    
    ' 添加计算过程说明
    ws.Cells(startRow + 7, resultCol).Value = "计算过程："
    ws.Cells(startRow + 7, resultCol).Font.Bold = True
    ws.Cells(startRow + 8, resultCol).Value = "CF = (Σyi)²/n = " & Format((ySum ^ 2) / n, "0.0000")
    ws.Cells(startRow + 9, resultCol).Value = "Σyi = " & Format(ySum, "0.0000")
    ws.Cells(startRow + 10, resultCol).Value = "Σyi² = " & Format(ySumSq, "0.0000")
    ws.Cells(startRow + 11, resultCol).Value = "SST = " & Format(SST, "0.0000")
    ws.Cells(startRow + 12, resultCol).Value = "SSA = " & Format(SSA, "0.0000")
    ws.Cells(startRow + 13, resultCol).Value = "SSE = " & Format(SSE, "0.0000")
    ws.Cells(startRow + 14, resultCol).Value = "F = " & Format(FVal, "0.0000")
    
    ' 各水平统计
    ws.Cells(startRow + 16, resultCol).Value = "各水平数据："
    ws.Cells(startRow + 16, resultCol).Font.Bold = True
    
    Dim rowNum As Long
    rowNum = startRow + 17
    For Each levelKey In levels.Keys
        Set levelData = levels(levelKey)
        Ti = 0
        ni = levelData.Count
        For i = 1 To ni
            Ti = Ti + levelData(i)
        Next i
        ws.Cells(rowNum, resultCol).Value = "水平 " & levelKey & ": 和=" & Format(Ti, "0.0000") & _
                                            ", n=" & ni & _
                                            ", 平均=" & Format(Ti / ni, "0.0000")
        rowNum = rowNum + 1
    Next levelKey
    
End Sub

' 添加计算公式说明
Sub AddFormulaExplanation(ws As Worksheet, startRow As Long)
    ws.Cells(startRow, 2).Value = "方差分析计算公式说明"
    ws.Cells(startRow, 2).Font.Bold = True
    ws.Cells(startRow, 2).Font.Size = 14
    
    ws.Cells(startRow + 2, 2).Value = "1. 总平方和 SST = Σ(yi - ȳ)² = Σyi² - (Σyi)²/n"
    ws.Cells(startRow + 3, 2).Value = "   含义：所有观测值与总平均值的离差平方和，反映数据总变异"
    
    ws.Cells(startRow + 5, 2).Value = "2. 因素平方和 SSA = Σni(ȳi - ȳ)² = Σ(Ti²/ni) - (Σyi)²/n"
    ws.Cells(startRow + 6, 2).Value = "   含义：因素各水平平均与总平均的离差平方和，反映该因素的影响"
    
    ws.Cells(startRow + 8, 2).Value = "3. 误差平方和 SSE = SST - SSA"
    ws.Cells(startRow + 9, 2).Value = "   含义：总平方和减去因素平方和，反映随机误差的影响"
    
    ws.Cells(startRow + 11, 2).Value = "4. 自由度："
    ws.Cells(startRow + 12, 2).Value = "   总自由度 dfT = n - 1"
    ws.Cells(startRow + 13, 2).Value = "   因素自由度 dfA = k - 1 (k 为水平数)"
    ws.Cells(startRow + 14, 2).Value = "   误差自由度 dfE = dfT - dfA"
    
    ws.Cells(startRow + 16, 2).Value = "5. 均方："
    ws.Cells(startRow + 17, 2).Value = "   因素均方 MSA = SSA / dfA"
    ws.Cells(startRow + 18, 2).Value = "   误差均方 MSE = SSE / dfE"
    
    ws.Cells(startRow + 20, 2).Value = "6. F 统计量："
    ws.Cells(startRow + 21, 2).Value = "   F = MSA / MSE"
    ws.Cells(startRow + 22, 2).Value = "   F 值越大，表示该因素对结果的影响越显著"
    
    ws.Cells(startRow + 24, 2).Value = "7. 显著性判断："
    ws.Cells(startRow + 25, 2).Value = "   查 F 分布表得临界值 Fα(dfA, dfE)"
    ws.Cells(startRow + 26, 2).Value = "   若 F > F0.05，因素在 0.05 水平上影响显著"
    ws.Cells(startRow + 27, 2).Value = "   若 F > F0.01，因素在 0.01 水平上影响高度显著"
End Sub

' 直接在单元格中设置公式的版本
Sub CreateFormulaBasedTable()
    Dim ws As Worksheet
    Dim dataWs As Worksheet
    Dim lastRow As Long
    
    Set dataWs = Worksheets(1)
    lastRow = dataWs.Cells(dataWs.Rows.Count, "F").End(xlUp).Row
    
    ' 创建公式表工作表
    On Error Resume Next
    Set ws = Worksheets("公式计算表")
    If ws Is Nothing Then
        Set ws = Worksheets.Add
        ws.Name = "公式计算表"
    Else
        ws.Cells.Clear
    End If
    On Error GoTo 0
    
    ' 基础统计量
    ws.Range("A1").Value = "基础统计量计算"
    ws.Range("A1").Font.Bold = True
    ws.Range("A1").Font.Size = 14
    
    ws.Range("A3").Value = "数据个数 n:"
    ws.Range("B3").Formula = "=COUNT(F:F)-1"
    
    ws.Range("A4").Value = "总和 Σyi:"
    ws.Range("B4").Formula = "=SUM(F2:F" & lastRow & ")"
    
    ws.Range("A5").Value = "平方和 Σyi²:"
    ws.Range("B5").Formula = "=SUMSQ(F2:F" & lastRow & ")"
    
    ws.Range("A6").Value = "校正项 CF:"
    ws.Range("B6").Formula = "=B4^2/B3"
    
    ws.Range("A7").Value = "总平方和 SST:"
    ws.Range("B7").Formula = "=B5-B6"
    
    ' 刀尖圆弧半径分析（假设在 B 列）
    ws.Range("A10").Value = "刀尖圆弧半径方差分析"
    ws.Range("A10").Font.Bold = True
    ws.Range("A10").Font.Size = 14
    
    ws.Range("A12").Value = "SSA_R:"
    ws.Range("B12").Formula = "=SUMIF(B2:B" & lastRow & ",B2,F2:F" & lastRow & ")^2/4" & _
                              "+SUMIF(B2:B" & lastRow & ",B3,F2:F" & lastRow & ")^2/4" & _
                              "+SUMIF(B2:B" & lastRow & ",B4,F2:F" & lastRow & ")^2/4" & _
                              "+SUMIF(B2:B" & lastRow & ",B5,F2:F" & lastRow & ")^2/4" & _
                              "-B6"
    
    ws.Range("A13").Value = "SSE_R:"
    ws.Range("B13").Formula = "=B7-B12"
    
    ws.Range("A14").Value = "dfA_R:"
    ws.Range("B14").Value = 3
    
    ws.Range("A15").Value = "dfE_R:"
    ws.Range("B15").Formula = "=B3-1-B14"
    
    ws.Range("A16").Value = "MSA_R:"
    ws.Range("B16").Formula = "=B12/B14"
    
    ws.Range("A17").Value = "MSE_R:"
    ws.Range("B17").Formula = "=B13/B15"
    
    ws.Range("A18").Value = "F_R:"
    ws.Range("B18").Formula = "=B16/B17"
    
    ' 切削深度分析（假设在 C 列）
    ws.Range("D10").Value = "切削深度方差分析"
    ws.Range("D10").Font.Bold = True
    ws.Range("D10").Font.Size = 14
    
    ws.Range("D12").Value = "SSA_ap:"
    ws.Range("E12").Formula = "=SUMIF(C2:C" & lastRow & ",C2,F2:F" & lastRow & ")^2/4" & _
                              "+SUMIF(C2:C" & lastRow & ",C3,F2:F" & lastRow & ")^2/4" & _
                              "+SUMIF(C2:C" & lastRow & ",C4,F2:F" & lastRow & ")^2/4" & _
                              "+SUMIF(C2:C" & lastRow & ",C5,F2:F" & lastRow & ")^2/4" & _
                              "-B6"
    
    ws.Range("D13").Value = "SSE_ap:"
    ws.Range("E13").Formula = "=B7-E12"
    
    ws.Range("D14").Value = "dfA_ap:"
    ws.Range("E14").Value = 3
    
    ws.Range("D15").Value = "dfE_ap:"
    ws.Range("E15").Formula = "=B3-1-E14"
    
    ws.Range("D16").Value = "MSA_ap:"
    ws.Range("E16").Formula = "=E12/E14"
    
    ws.Range("D17").Value = "MSE_ap:"
    ws.Range("E17").Formula = "=E13/E15"
    
    ws.Range("D18").Value = "F_ap:"
    ws.Range("E18").Formula = "=E16/E17"
    
    MsgBox "公式计算表创建完成！" & vbCrLf & _
           "注意：请根据实际数据列调整公式中的列引用", vbInformation
End Sub
