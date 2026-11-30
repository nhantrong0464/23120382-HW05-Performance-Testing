<#
.SYNOPSIS
  Ghi CPU / RAM cua process backend EShop (node.exe dang LISTEN o port 3000) moi N giay ra CSV.
  Dung cho bang chung tai nguyen (Task 1) va "memory ceiling" cua Soak test.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\monitor_node.ps1 -Out results\soak\node_resources.csv
  powershell -ExecutionPolicy Bypass -File scripts\monitor_node.ps1 -Out x.csv -IntervalSec 5 -DurationSec 900

.NOTES
  Hai cot CPU:
    cpu_pct_machine  = % tren TOAN MAY (giong cot CPU trong Task Manager > Details). Node 1 luong
                       chay het 1 core chi hien ~100/16 = 6,25% tren may 16 luong.
    cpu_pct_one_core = % cua MOT core (100 = bao hoa event loop). Dung cot nay de ket luan bao hoa.
  Dung bang Ctrl+C, het DurationSec, hoac khi process node ket thuc.
#>
param(
  [Parameter(Mandatory = $true)][string]$Out,
  [int]$Port = 3000,
  [int]$IntervalSec = 5,
  [int]$DurationSec = 0   # 0 = chay den khi Ctrl+C / node tat
)

$ErrorActionPreference = 'Stop'
$conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $conn) { throw "Khong co process nao LISTEN o port $Port. Backend EShop da chay chua?" }
$procId = $conn.OwningProcess
$cmd = (Get-CimInstance Win32_Process -Filter "ProcessId=$procId").CommandLine
if ($cmd -notmatch 'server\.js') { Write-Warning "Process $procId o port $Port co the KHONG phai EShop: $cmd" }

$cores = [Environment]::ProcessorCount
$dir = Split-Path -Parent $Out
if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
"timestamp_iso,elapsed_s,pid,cpu_pct_machine,cpu_pct_one_core,working_set_mb,private_mb,handles,threads" |
  Out-File -FilePath $Out -Encoding ascii

Write-Host "Theo doi PID $procId ($cmd) | $cores luong logic | moi ${IntervalSec}s -> $Out (Ctrl+C de dung)"
$p = Get-Process -Id $procId
$start = Get-Date
$prevCpu = $p.TotalProcessorTime.TotalSeconds
$prevT = $start

try {
  while ($true) {
    Start-Sleep -Seconds $IntervalSec
    try { $p = Get-Process -Id $procId -ErrorAction Stop } catch { Write-Host "Process $procId da ket thuc."; break }
    # Moi lan do boc try/catch: 1 lan doc loi (vd. file dang bi khoa, thuoc tinh process tam thoi khong doc duoc)
    # KHONG duoc lam dung ca monitor (Stress v1-WAL va v2 tung mat du lieu sau ~2 phut). Loi ghi ra <Out>.err.
    try {
      $now = Get-Date
      $cpu = $p.TotalProcessorTime.TotalSeconds
      $dt = ($now - $prevT).TotalSeconds
      $oneCore = if ($dt -gt 0) { ($cpu - $prevCpu) / $dt * 100 } else { 0 }
      $machine = $oneCore / $cores
      # InvariantCulture + format F (khong phan cach hang nghin): tranh locale vi-VN dung dau phay thap phan lam hong CSV
      $line = [string]::Format([Globalization.CultureInfo]::InvariantCulture,
        '{0},{1:F0},{2},{3:F2},{4:F1},{5:F1},{6:F1},{7},{8}',
        $now.ToString('o'), ($now - $start).TotalSeconds, $procId, $machine, $oneCore,
        ($p.WorkingSet64 / 1MB), ($p.PrivateMemorySize64 / 1MB), $p.HandleCount, $p.Threads.Count)
      [IO.File]::AppendAllText($Out, $line + "`r`n", [Text.Encoding]::ASCII)
      Write-Host ("{0:HH:mm:ss}  CPU 1 core {1,6:N1}%  (may {2,5:N2}%)  RAM {3,7:N1} MB" -f $now, $oneCore, $machine, ($p.WorkingSet64 / 1MB))
      $prevCpu = $cpu; $prevT = $now
    } catch {
      [IO.File]::AppendAllText("$Out.err", ("{0:o} {1}`r`n" -f (Get-Date), $_.Exception.Message))
    }
    if ($DurationSec -gt 0 -and ($now - $start).TotalSeconds -ge $DurationSec) { break }
  }
} finally {
  Write-Host "Da ghi: $Out"
}
