# P4.5 (bonus): do Stress TRUOC/SAU khi bat SQLite WAL, cung may - cung plan - cung seed - chay lien tiep.
# Moi lan: restart server (DB tu reset, SQLITE_WAL=0/1) -> seed 600 -> kiem tra journal_mode -> run_scenario Stress (-Tag).
# Dung: powershell -ExecutionPolicy Bypass -File scripts\wal_experiment.ps1 [-Order wal,baseline]
param(
  [string[]]$Order = @('wal', 'baseline'),
  [string]$JMeterHome = 'D:\tools\apache-jmeter-5.6.3'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path (Split-Path -Parent $root) 'eshop-sut\backend'
$out = Join-Path $root 'results\stress'
$env:HEAP = '-Xms512m -Xmx1536m -XX:MaxMetaspaceSize=256m'

foreach ($mode in $Order) {
  $c = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($c) { Stop-Process -Id $c.OwningProcess -Force; Start-Sleep 2 }
  $env:SQLITE_WAL = $(if ($mode -eq 'wal') { '1' } else { '0' })
  Start-Process node -ArgumentList 'server.js' -WorkingDirectory $backend -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $out "server_$mode.log") -RedirectStandardError (Join-Path $out "server_$mode.err")
  for ($t = 0; $t -lt 30; $t++) { Start-Sleep 1; try { Invoke-WebRequest http://localhost:3000/api/products -UseBasicParsing -TimeoutSec 2 | Out-Null; break } catch {} }
  Push-Location $root
  node scripts/seed_data.js --n 600 | Out-Null
  # journal_mode doc tu file DB (WAL luu trong file); synchronous la cua ket noi server nen chi ghi theo log server
  # node:sqlite in ExperimentalWarning ra stderr -> PS 5.1 coi la loi khi ErrorActionPreference=Stop
  $ErrorActionPreference = 'Continue'
  $jm = node --no-warnings -e "const {DatabaseSync}=require('node:sqlite');const d=new DatabaseSync('../eshop-sut/backend/database.sqlite');console.log(d.prepare('PRAGMA journal_mode').get().journal_mode, d.prepare('select count(*) c from orders').get().c)" 2>$null
  $ErrorActionPreference = 'Stop'
  Pop-Location
  $avail = (Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue
  Write-Host ("{0:HH:mm:ss} === mode={1} journal_mode/orders={2} avail={3} MB ===" -f (Get-Date), $mode, $jm, [int]$avail)
  $sys = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$root\scripts\monitor_system.ps1`" -Out `"$out\system_resources_$mode.csv`" -DurationSec 1260"
  & powershell -NoProfile -ExecutionPolicy Bypass -File "$root\scripts\run_scenario.ps1" -Scenario Stress -JMeterHome $JMeterHome -Tag $mode
  Stop-Process -Id $sys.Id -Force -ErrorAction SilentlyContinue
}
# dua DB ve che do goc
$env:SQLITE_WAL = '0'
$c = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($c) { Stop-Process -Id $c.OwningProcess -Force; Start-Sleep 2 }
Start-Process node -ArgumentList 'server.js' -WorkingDirectory $backend -WindowStyle Hidden
Write-Host ("{0:HH:mm:ss} XONG (server da chay lai o che do goc)" -f (Get-Date))
