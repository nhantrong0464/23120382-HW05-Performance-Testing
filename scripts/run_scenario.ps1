<#
.SYNOPSIS
  Chay MOT kich ban chinh thuc (non-GUI) + theo doi tai nguyen node + sinh HTML dashboard.

.EXAMPLE
  $env:JMETER_HOME = "D:\tools\apache-jmeter-5.6.3"
  powershell -ExecutionPolicy Bypass -File scripts\run_scenario.ps1 -Scenario Load
  powershell -ExecutionPolicy Bypass -File scripts\run_scenario.ps1 -Scenario Stress
  powershell -ExecutionPolicy Bypass -File scripts\run_scenario.ps1 -Scenario Spike
  powershell -ExecutionPolicy Bypass -File scripts\run_scenario.ps1 -Scenario Soak -Extra "-Jthreads=260"
  # hieu chuan (P1.4 §3):
  powershell -ExecutionPolicy Bypass -File scripts\run_scenario.ps1 -Scenario Load -Tag calib20 -Extra "-Jthreads=20 -Jthink_offset=0 -Jthink_random=0 -Jduration=120"

.NOTES
  - Soak dung LAI plan Load (quyet dinh P1.9), mac dinh -Jduration=720 (12 phut) -Jthreads=260 -Jthink_offset=500 -Jthink_random=1000 (think nhu Stress).
  - Ket qua: results\<scenario>\<plan>[_Soak][_<tag>].jtl, html-report[_<tag>]\, node_resources[_<tag>].csv, jmeter[_<tag>].log
  - Da ton tai -> doi ten ban cu thanh *_bak_<thoigian> (KHONG ghi de du lieu that).
  - QUAN TRONG: jmeter.bat/Java tren Windows KHONG doc duoc ky tu tieng Viet trong duong dan
    ("D:\Kiểm thử phần mềm" -> "D:\Ki?m th? ph?n m?m"). Vi vay moi duong dan truyen cho JMeter
    deu la TUONG DOI tinh tu thu muc test-plans\ (chay voi cwd = test-plans).
  - Truoc khi chay: reset DB + seed + restart server (docs/03b_lockout_assertions.md §5.2).
#>
param(
  [Parameter(Mandatory = $true)][ValidateSet('Load', 'Stress', 'Spike', 'Soak')][string]$Scenario,
  [string]$JMeterHome = $env:JMETER_HOME,
  [string]$Mssv = '23120382',
  [string]$PlanDate = '20261130',
  [string]$Tag = '',
  [string]$Extra = '',
  [string]$ResultsDir = 'results'   # tuong doi so voi thu muc goc HW5
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$plansDir = Join-Path $root 'test-plans'
if (-not $JMeterHome) { throw 'Chua co JMeter: truyen -JMeterHome "D:\tools\apache-jmeter-5.6.3" hoac dat $env:JMETER_HOME' }
$jmeter = Join-Path $JMeterHome 'bin\jmeter.bat'
if (-not (Test-Path $jmeter)) { throw "Khong thay $jmeter" }
if ($JMeterHome -match '[^\x00-\x7F]') { throw "Duong dan JMeter co ky tu khong phai ASCII ($JMeterHome) -> cai JMeter vao thu muc khong dau, VD D:\tools" }

# Heap JMeter (P1.4 §1): jmeter.bat chi dung HEAP mac dinh 1g neu bien HEAP chua dat
if (-not $env:HEAP) { $env:HEAP = '-Xms1g -Xmx2g -XX:MaxMetaspaceSize=256m' }
Write-Host "JMeter HEAP = $env:HEAP"

$planScenario = if ($Scenario -eq 'Soak') { 'Load' } else { $Scenario }
$planName = "${Mssv}_${planScenario}_${PlanDate}"
if (-not (Test-Path (Join-Path $plansDir "$planName.jmx"))) { throw "Khong thay test-plans\$planName.jmx" }

$suffix = if ($Tag) { "_$Tag" } else { '' }
$sub = $Scenario.ToLower()
$relOut = "..\$ResultsDir\$sub"                          # tuong doi tu test-plans\ (cho JMeter)
$absOut = Join-Path $root "$ResultsDir\$sub"             # tuyet doi (cho PowerShell)
New-Item -ItemType Directory -Force $absOut | Out-Null
$jtlName = "$planName$(if ($Scenario -eq 'Soak') { '_Soak' })$suffix.jtl"
$names = @{ jtl = $jtlName; html = "html-report$suffix"; res = "node_resources$suffix.csv"; log = "jmeter$suffix.log" }

$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
foreach ($n in $names.Values) {
  $p = Join-Path $absOut $n
  if (Test-Path $p) { Rename-Item $p "${n}_bak_$stamp"; Write-Warning "Da doi ten ban cu: $n -> ${n}_bak_$stamp" }
}

$scenarioArgs = @()
if ($Scenario -eq 'Soak') {
  if ($Extra -notmatch '-Jduration=') { $scenarioArgs += '-Jduration=720' }
  if ($Extra -notmatch '-Jthreads=') { $scenarioArgs += '-Jthreads=260' }
  if ($Extra -notmatch '-Jthink_offset=') { $scenarioArgs += '-Jthink_offset=500'; $scenarioArgs += '-Jthink_random=1000' }
}

# 1) theo doi tai nguyen node (cua so rieng). PS 5.1 Start-Process KHONG tu quote -> quote thu cong.
$monScript = Join-Path $PSScriptRoot 'monitor_node.ps1'
$resAbs = Join-Path $absOut $names.res
$mon = Start-Process powershell -PassThru -WindowStyle Minimized -ArgumentList (
  "-ExecutionPolicy Bypass -File `"$monScript`" -Out `"$resAbs`" -IntervalSec 5")
Write-Host "Monitor tai nguyen PID $($mon.Id) -> $resAbs"
# Tu kiem tra: monitor phai con song va da ghi it nhat 1 dong du lieu (Spike 2026-11-29 bi mat file nay
# vi chay run_scenario tu Bash nen -> cua so monitor bi dong ngay sau header).
# Cho toi da 30 s: khoi dong PowerShell + sleep 5 s dau tien mat ~8-10 s (ban 7 s co dinh bao loi oan).
$monOk = $false
for ($i = 0; $i -lt 30 -and -not $mon.HasExited; $i++) {
  Start-Sleep -Seconds 1
  if ((Get-Content $resAbs -ErrorAction SilentlyContinue | Measure-Object -Line).Lines -ge 2) { $monOk = $true; break }
}
if (-not $monOk) {
  if (-not $mon.HasExited) { Stop-Process -Id $mon.Id -Force -ErrorAction SilentlyContinue }
  throw "Monitor node KHONG ghi du lieu ($resAbs). Chay run_scenario.ps1 tu cua so PowerShell (hoac Start-Process), khong tu Bash nen."
}

# 2) JMeter non-GUI, cwd = test-plans, moi duong dan tuong doi + ASCII
$t0 = Get-Date
Push-Location $plansDir
try {
  $argList = @('-n', '-t', "$planName.jmx", '-q', 'hw05.properties',
    '-l', "$relOut\$($names.jtl)", '-j', "$relOut\$($names.log)", '-e', '-o', "$relOut\$($names.html)") +
    $scenarioArgs + ($Extra -split '\s+' | Where-Object { $_ })
  Write-Host "[cwd test-plans] jmeter $($argList -join ' ')"
  & $jmeter @argList
  $code = $LASTEXITCODE
} finally {
  Pop-Location
  Start-Sleep -Seconds 6   # them 1 mau tai nguyen sau khi tai ket thuc
  if (-not $mon.HasExited) { Stop-Process -Id $mon.Id -Force }
}
$jtlAbs = Join-Path $absOut $names.jtl
if ($code -ne 0 -or -not (Test-Path $jtlAbs)) { throw "JMeter loi (exit $code) - xem $(Join-Path $absOut $names.log)" }

Write-Host ''
Write-Host "=== $Scenario xong ($([math]::Round(((Get-Date) - $t0).TotalMinutes, 1)) phut) ==="
Write-Host "  JTL  : $jtlAbs ($([math]::Round((Get-Item $jtlAbs).Length / 1MB, 2)) MB)"
Write-Host "  HTML : $(Join-Path $absOut $names.html)\index.html"
Write-Host "  Node : $resAbs"
Write-Host '  -> Chup man hinh JMeter + Task Manager/Resource Monitor, luu vao evidence\'
