# 修复微软照片（Microsoft Photos）图片默认关联
# 问题：WPS 等软件抢占 .jpg/.png 等格式的 UserChoice，导致双击图片不用照片打开
# 方案：删除用户级 UserChoice（含哈希保护），让系统回退到系统级关联（指向 Photos 的 ProgID）
# 注意：改系统设置，回滚见 photos-association-backup.reg

$ErrorActionPreference = 'Stop'
$photosProgid = 'AppX4mntx4h978m1v9gtzv0ewksfd6pmwsre'
$exts = @('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.heic', '.tif', '.tiff')

foreach ($ext in $exts) {
    # 系统级关联（HKCR 与 HKCU\Software\Classes 都写）
    foreach ($path in @("Registry::HKEY_CLASSES_ROOT\$ext", "HKCU:\Software\Classes\$ext")) {
        if (Test-Path $path) {
            Set-Item -Path $path -Value $photosProgid -Force
            Write-Host "[OK] 系统关联 $ext -> Photos"
        }
    }
    # 删除用户级 UserChoice（系统会自动回退）
    $uc = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\$ext\UserChoice"
    if (Test-Path $uc) {
        Remove-Item -Path $uc -Recurse -Force
        Write-Host "[OK] 清除 $ext 的用户选择"
    }
}

# 刷新关联/图标缓存
$shell = Add-Type -MemberDefinition '[DllImport("shell32.dll")] public static extern void SHChangeNotify(int e, int f, IntPtr a, IntPtr b);' -Name SH -Namespace Win32 -PassThru
$shell::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)
Write-Host "[OK] 已刷新图标缓存"
Write-Host "完成。若需回滚，双击导入 photos-association-backup.reg 后重启资源管理器。"
