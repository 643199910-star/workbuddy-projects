$ErrorActionPreference = 'Continue'
Write-Output "=== TEMP + SERVICES $(Get-Date -Format 'yyyy-MM-dd HH:mm') ==="
try {
  $z = Get-CimInstance -Namespace 'root\wmi' -ClassName MSAcpi_ThermalZoneTemperature -ErrorAction Stop
  if($z){ foreach($t in $z){ Write-Output ("TEMP: {0} C  ({1})" -f [math]::Round($t.CurrentTemperature/10-273.15,1), $t.InstanceName) } }
  else { Write-Output "TEMP: no thermal zone data" }
} catch { Write-Output "TEMP_FAIL: $($_.Exception.Message)" }
$b = Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue
if($b){ Write-Output "BATTERY: $($b.EstimatedChargeRemaining)%" }
Write-Output "--- previously-ghost services ---"
foreach($n in @('Temp_Monitor_Service','Drv_Mgr_Service','FlClashHelperService')){
  $s = Get-Service -Name $n -ErrorAction SilentlyContinue
  if($s){ Write-Output "  $n : $($s.Status) / $($s.StartType)" } else { Write-Output "  $n : not found" }
}
Write-Output "--- thermal-related events 7d ---"
try {
  $e = Get-WinEvent -FilterHashtable @{LogName='System';Id=88,41,6008;StartTime=(Get-Date).AddDays(-7)} -MaxEvents 10 -ErrorAction Stop
  foreach($x in $e){ Write-Output "  $($x.TimeCreated.ToString('MM-dd HH:mm')) [$($x.Id)] $($x.ProviderName)" }
} catch { Write-Output "  none or unavailable" }
Write-Output "=== END ==="
