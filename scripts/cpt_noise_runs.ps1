# Do do nhieu giua cac lan chay smoke-perf (Task 3): chay N lan cung commit, moi lan reset DB + seed.
# Ket qua: results/cpt-noise/smoke_<i>.jtl -> dung compare_p95.py de tinh ty le bao dong gia.
# Dung: powershell -ExecutionPolicy Bypass -File scripts\cpt_noise_runs.ps1 -Runs 5
param(
  [int]$Runs = 5,
  [string]$JMeterHome = 'D:\tools\apache-jmeter-5.6.3',
  [string]$SmokeArgs = '-Jthreads=100 -Jrampup=10 -Jduration=90 -Jthink_offset=500 -Jthink_random=1000'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path (Split-Path -Parent $root) 'eshop-sut\backend'
$out = Join-Path $root 'results\cpt-noise'
New-Item -ItemType Directory -Force $out | Out-Null
$env:HEAP = '-Xms512m -Xmx1g'

for ($i = 1; $i -le $Runs; $i++) {
  # 1) tat server cu (chi process LISTEN port 3000), khoi dong lai -> DB tu reset
  $c = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($c) { Stop-Process -Id $c.OwningProcess -Force; Start-Sleep 2 }
  Start-Process node -ArgumentList 'server.js' -WorkingDirectory $backend -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $out "server_$i.log") -RedirectStandardError (Join-Path $out "server_$i.err")
  $ok = $false
  for ($t = 0; $t -lt 30 -and -not $ok; $t++) {
    Start-Sleep 1
    try { Invoke-WebRequest http://localhost:3000/api/products -UseBasicParsing -TimeoutSec 2 | Out-Null; $ok = $true } catch {}
  }
  if (-not $ok) { throw "Server khong len o lan $i" }
  # 2) seed 600 user (idempotent, nhanh)
  Push-Location $root; node scripts/seed_data.js --n 600 | Out-Null; Pop-Location
  # 3) smoke-perf = plan Load voi tham so smoke
  Push-Location (Join-Path $root 'test-plans')
  $jtl = "..\results\cpt-noise\smoke_$i.jtl"
  if (Test-Path $jtl) { Remove-Item $jtl }
  $cmd = "`"$JMeterHome\bin\jmeter.bat`" -n -t 23120382_Load_20261130.jmx -q hw05.properties -l $jtl -j ..\results\cpt-noise\jmeter_$i.log $SmokeArgs"
  cmd /c $cmd | Out-Null
  Pop-Location
  Write-Host ("{0:HH:mm:ss} xong lan {1}/{2} -> {3}" -f (Get-Date), $i, $Runs, $jtl)
}
