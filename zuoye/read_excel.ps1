# 读取 Excel 并保存为 CSV
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false

try {
    $wb = $excel.Workbooks.Open('c:\Users\lenovo\Desktop\BXJLS\1\zuoye\表面粗糙度敏感性分析.xlsx')
    $ws = $wb.Worksheets[1]
    
    # 获取已使用的范围
    $usedRange = $ws.UsedRange
    $rows = $usedRange.Rows.Count
    $cols = $usedRange.Columns.Count
    
    Write-Host "行数：$rows, 列数：$cols"
    
    # 读取所有数据
    $data = @()
    for($i=1; $i -le $rows; $i++) {
        $row_data = @()
        for($j=1; $j -le $cols; $j++) {
            $cell = $usedRange.Cells.Item($i,$j)
            $value = if($cell.Value2 -ne $null) { $cell.Value2.ToString() } else { "" }
            $row_data += $value
        }
        $data += ($row_data -join ",")
    }
    
    # 保存为 CSV
    $csvPath = 'c:\Users\lenovo\Desktop\BXJLS\1\zuoye\data.csv'
    $data | Out-File -FilePath $csvPath -Encoding UTF8
    
    Write-Host "数据已保存到：$csvPath"
    Write-Host "`n数据内容:"
    Get-Content $csvPath
} catch {
    Write-Host "错误：$_"
} finally {
    if($wb) { $wb.Close($false) }
    if($excel) { $excel.Quit(); $excel = $null }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
