# Ghi tai nguyen TOAN MAY moi IntervalSec giay (bo sung cho monitor_node.ps1).
# Muc dich: chung minh may load generator + SUT khong thieu RAM / khong paging trong luc test.
# Dung: powershell -File scripts/monitor_system.ps1 -Out results/stress/system_resources.csv -DurationSec 1500
param(
  [Parameter(Mandatory = $true)][string]$Out,
  [int]$IntervalSec = 5,
  [int]$DurationSec = 1500
)
$inv = [System.Globalization.CultureInfo]::InvariantCulture
$counters = @(
  '\Processor(_Total)\% Processor Time',
  '\Memory\Available MBytes',
  '\Memory\Pages/sec',
  '\Memory\Committed Bytes'
)
"timestamp,cpu_total_pct,available_mb,pages_per_sec,committed_gb,java_ws_mb" | Out-File -FilePath $Out -Encoding ascii
$end = (Get-Date).AddSeconds($DurationSec)
while ((Get-Date) -lt $end) {
  $s = (Get-Counter $counters -ErrorAction SilentlyContinue).CounterSamples
  $v = @{}
  foreach ($c in $s) { $v[$c.Path.Split('\')[-1]] = $c.CookedValue }
  $java = (Get-Process java -ErrorAction SilentlyContinue | Measure-Object WorkingSet64 -Sum).Sum
  if (-not $java) { $java = 0 }
  $line = '{0},{1},{2},{3},{4},{5}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'),
    $v['% processor time'].ToString('F1', $inv), [int]$v['available mbytes'],
    $v['pages/sec'].ToString('F1', $inv), ($v['committed bytes'] / 1GB).ToString('F2', $inv),
    [int]($java / 1MB)
  Add-Content -Path $Out -Value $line -Encoding ascii
  Start-Sleep -Seconds ([Math]::Max(1, $IntervalSec - 1))
}
