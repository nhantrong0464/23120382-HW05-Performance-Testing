# Chay 3 kich ban cua demo Coupon bang perf-test-skill. Moi kich ban: restart server (DB tu reset) -> seed -> monitor node -> JMeter.
# Dung: powershell -ExecutionPolicy Bypass -File agent-skill\demo-coupon\run_all.ps1 [-Scenarios Load,Stress,Spike]
param(
  [string[]]$Scenarios = @('Load', 'Stress', 'Spike'),
  [string]$JMeterHome = 'D:\tools\apache-jmeter-5.6.3',
  [string]$Backend = (Join-Path (Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))) 'eshop-sut\backend')
)
$ErrorActionPreference = 'Stop'
$demo = $PSScriptRoot
$skill = Join-Path (Split-Path -Parent $demo) 'perf-test-skill\scripts'
$monitor = Join-Path (Split-Path -Parent (Split-Path -Parent $demo)) 'scripts\monitor_node.ps1'
$env:SKILL_SAMPLE_VARS = 'email,case'
$env:PYTHONIOENCODING = 'utf-8'

foreach ($sc in $Scenarios) {
  $c = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($c) { Stop-Process -Id $c.OwningProcess -Force; Start-Sleep 2 }
  Start-Process node -ArgumentList 'server.js' -WorkingDirectory $Backend -WindowStyle Hidden
  for ($t = 0; $t -lt 30; $t++) { Start-Sleep 1; try { Invoke-WebRequest http://localhost:3000/api/products -UseBasicParsing -TimeoutSec 2 | Out-Null; break } catch {} }
  python "$skill\seed_users.py" --n 320 --prefix cpn_u --out "$demo\data\users.csv"
  New-Item -ItemType Directory -Force "$demo\results\$sc" | Out-Null
  $mon = Start-Process powershell -PassThru -WindowStyle Minimized -ArgumentList "-ExecutionPolicy Bypass -File `"$monitor`" -Out `"$demo\results\$sc\node_resources.csv`" -IntervalSec 5"
  Write-Host ("{0:HH:mm:ss} === {1} ===" -f (Get-Date), $sc)
  python "$skill\run_jmeter.py" --jmeter-home $JMeterHome --plan "$demo\test-plans\23120382_${sc}_20261129.jmx" --results "$demo\results"
  Stop-Process -Id $mon.Id -Force -ErrorAction SilentlyContinue
}
Write-Host ("{0:HH:mm:ss} XONG" -f (Get-Date))
