# Chay chinh thuc workflow v2: moi kich ban -> restart server (DB tu reset, journal DELETE) -> seed 600 -> kiem tra 0 don / 0 khoa
# -> monitor toan may -> run_scenario.ps1 (non-GUI + monitor node + HTML report).
# Dung: powershell -ExecutionPolicy Bypass -File scripts\run_all_v2.ps1 [-Scenarios Load,Stress,Spike] [-SoakThreads 200]
param(
  [string[]]$Scenarios = @('Load', 'Stress', 'Spike'),
  [string]$JMeterHome = 'D:\tools\apache-jmeter-5.6.3',
  [int]$SoakThreads = 0,
  [int]$SeedN = 600
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path (Split-Path -Parent $root) 'eshop-sut\backend'
if (-not $env:HEAP) { $env:HEAP = '-Xms512m -Xmx1536m -XX:MaxMetaspaceSize=256m' }
$dur = @{ Load = 720; Stress = 1260; Spike = 480; Soak = 900 }

foreach ($sc in $Scenarios) {
  $c = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($c) { Stop-Process -Id $c.OwningProcess -Force; Start-Sleep 2 }
  $env:SQLITE_WAL = '0'
  Start-Process node -ArgumentList 'server.js' -WorkingDirectory $backend -WindowStyle Hidden
  $up = $false
  for ($t = 0; $t -lt 30 -and -not $up; $t++) { Start-Sleep 1; try { Invoke-WebRequest http://localhost:3000/api/products -UseBasicParsing -TimeoutSec 2 | Out-Null; $up = $true } catch {} }
  if (-not $up) { throw "Server khong len truoc kich ban $sc" }
  Push-Location $root
  node scripts/seed_data.js --n $SeedN | Out-Null
  $ErrorActionPreference = 'Continue'
  $state = node --no-warnings -e "const {DatabaseSync}=require('node:sqlite');const d=new DatabaseSync('../eshop-sut/backend/database.sqlite');console.log('journal='+d.prepare('PRAGMA journal_mode').get().journal_mode, 'orders='+d.prepare('select count(*) c from orders').get().c, 'users='+d.prepare('select count(*) c from users').get().c, 'locked='+d.prepare('select count(*) c from users where locked_until is not null').get().c)" 2>$null
  $ErrorActionPreference = 'Stop'
  Pop-Location
  $avail = [int](Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue
  $outDir = Join-Path $root ("results\" + $sc.ToLower())
  New-Item -ItemType Directory -Force $outDir | Out-Null
  Write-Host ("{0:HH:mm:ss} === {1} | {2} | avail={3} MB ===" -f (Get-Date), $sc, $state, $avail)
  $sys = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$root\scripts\monitor_system.ps1`" -Out `"$outDir\system_resources.csv`" -DurationSec $($dur[$sc])"
  $extra = if ($sc -eq 'Soak' -and $SoakThreads -gt 0) { "-Jthreads=$SoakThreads" } else { '' }
  if ($extra) { & powershell -NoProfile -ExecutionPolicy Bypass -File "$root\scripts\run_scenario.ps1" -Scenario $sc -JMeterHome $JMeterHome -Extra $extra }
  else { & powershell -NoProfile -ExecutionPolicy Bypass -File "$root\scripts\run_scenario.ps1" -Scenario $sc -JMeterHome $JMeterHome }
  Stop-Process -Id $sys.Id -Force -ErrorAction SilentlyContinue
  # so don trong DB ngay sau bai (de doi chieu voi so checkout thanh cong trong .jtl)
  Push-Location $root
  $ErrorActionPreference = 'Continue'
  $after = node --no-warnings scripts/db_counts.js 2>$null
  $ErrorActionPreference = 'Stop'
  Pop-Location
  Write-Host ("{0:HH:mm:ss} --- {1} xong | DB sau bai: {2}" -f (Get-Date), $sc, $after)
}
Write-Host ("{0:HH:mm:ss} XONG" -f (Get-Date))
