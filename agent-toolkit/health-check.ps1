$ErrorActionPreference = 'Continue'
$os = Get-CimInstance Win32_OperatingSystem
$cs = Get-CimInstance Win32_ComputerSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$up = (Get-Date) - $os.LastBootUpTime
Write-Output "=== HEALTH CHECK $(Get-Date -Format 'yyyy-MM-dd HH:mm') ==="
Write-Output "OS: $($os.Caption) Build $($os.BuildNumber)"
Write-Output "UPTIME: $([math]::Floor($up.TotalHours))h $($up.Minutes)m"
Write-Output "CPU: $($cpu.Name.Trim()) | LOAD $($cpu.LoadPercentage)%"
$t = [math]::Round($cs.TotalPhysicalMemory/1GB,1)
$f = [math]::Round($os.FreePhysicalMemory/1MB,1)
Write-Output "RAM: $f / $t GB free | USED $([math]::Round((1-$f/$t)*100,1))%"
Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object { Write-Output "DISK $($_.DeviceID): $([math]::Round($_.FreeSpace/1GB,1)) / $([math]::Round($_.Size/1GB,1)) GB free" }
try { Get-PhysicalDisk -ErrorAction Stop | ForEach-Object { Write-Output "SSD $($_.FriendlyName): $($_.HealthStatus)" } } catch {}
$b = Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue
if($b){ Write-Output "BATTERY: $($b.EstimatedChargeRemaining)%" }
Write-Output "PROCESSES: $((Get-Process).Count)"
Write-Output "--- top 5 memory ---"
Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 5 Name,@{n='MB';e={[math]::Round($_.WorkingSet64/1MB)}} | Format-Table -AutoSize | Out-String -Width 80
Write-Output "--- system errors 24h ---"
try { $e=Get-WinEvent -FilterHashtable @{LogName='System';Level=1,2;StartTime=(Get-Date).AddHours(-24)} -MaxEvents 20 -ErrorAction Stop; Write-Output "COUNT=$($e.Count)"; $e | Select-Object -First 6 | ForEach-Object { "  $($_.TimeCreated.ToString('HH:mm')) [$($_.Id)] $($_.ProviderName)" } } catch { Write-Output "COUNT=0 or unavailable" }
Write-Output "=== END ==="
