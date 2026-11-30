# Dung cho quay video: dua SUT ve trang thai sach truoc moi kich ban demo.
#   restart server (cua so console rieng cua node, nhin thay log; DB tu DROP + seed) -> seed N user (mac dinh 1700) -> kiem tra 0 don / 0 khoa.
# Dung: powershell -ExecutionPolicy Bypass -File scripts\demo_reset.ps1 [-SeedN 1700]
param([int]$SeedN = 1700)   # >= so VU lon nhat se chay (Stress/Soak demo toi 840 VU)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path (Split-Path -Parent $root) 'eshop-sut\backend'

$c = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($c) { Write-Host "Dung server cu (PID $($c.OwningProcess))"; Stop-Process -Id $c.OwningProcess -Force; Start-Sleep 2 }
$env:SQLITE_WAL = '0'
$node = Start-Process node -ArgumentList 'server.js' -WorkingDirectory $backend -PassThru   # cua so console rieng, hien log server
$up = $false
for ($t = 0; $t -lt 30 -and -not $up; $t++) {
  Start-Sleep 1
  try { Invoke-WebRequest http://localhost:3000/api/products -UseBasicParsing -TimeoutSec 2 | Out-Null; $up = $true } catch {}
}
if (-not $up) { throw "Server KHONG len sau 30 s (xem cua so node). Kiem tra port 3000 / node_modules." }
Write-Host "Server da len, PID node.exe = $($node.Id) (tim PID nay trong Task Manager > Details). DB da reset."
Push-Location $root
node scripts/seed_data.js --n $SeedN | Select-Object -Last 2
$ErrorActionPreference = 'Continue'
node --no-warnings -e "const {DatabaseSync}=require('node:sqlite');const d=new DatabaseSync('../eshop-sut/backend/database.sqlite');console.log('orders =',d.prepare('select count(*) c from orders').get().c,'| users =',d.prepare('select count(*) c from users').get().c,'| dang bi khoa =',d.prepare('select count(*) c from users where locked_until is not null').get().c)"
Pop-Location
Write-Host 'San sang.'
