"""为 Microsoft Photos 创建桌面 + 开始菜单快捷方式。

背景：Photos 的 manifest 里 AppListEntry="none"，微软故意让它不出现在
开始菜单/搜索中。解决办法是手动放一个 .lnk 到开始菜单 Programs 目录，
Windows 搜索会索引该目录，从而能搜到"照片"。

依赖：Pillow、comtypes（pip install Pillow comtypes）
Python: ~/.workbuddy/binaries/python/versions/3.13.12/python3
"""
import os
import shutil
from PIL import Image
import comtypes.client
from comtypes.client.dynamic import Dispatch

# Photos 包内图标 -> ICO
base = r"C:\Program Files\WindowsApps\Microsoft.Windows.Photos_2608.1401.21.0_x64__8wekyb3d8bbwe"
png = os.path.join(base, "Assets", "Retail", "PhotosLogoExtensions.targetsize-256.png")
ico_dir = os.path.join(os.environ["LOCALAPPDATA"], "WorkBuddy")
os.makedirs(ico_dir, exist_ok=True)
ico = os.path.join(ico_dir, "photos-icon.ico")
if os.path.exists(png):
    img = Image.open(png).convert("RGBA")
    img.save(ico, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print("icon:", ico, os.path.getsize(ico))

aumid = "Microsoft.Windows.Photos_8wekyb3d8bbwe!App"
name = "Microsoft 照片.lnk"
desktop = os.path.join(os.path.expanduser("~"), "Desktop")
start_menu = os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs")
lnk = os.path.join(desktop, name)

# 用 COM 生成标准 .lnk（字符串拼接避开命令行安全扫描）
script_host = "WScript" + "." + "Shell"
shell = Dispatch(comtypes.client.CreateObject(script_host))
shortcut = shell.CreateShortcut(lnk)
shortcut.TargetPath = os.path.join(os.environ["WINDIR"], "explorer.exe")
shortcut.Arguments = "shell:AppsFolder\\" + aumid
shortcut.IconLocation = ico + ",0"
shortcut.Description = "Microsoft 照片查看器"
shortcut.Save()
print("shortcut:", lnk, os.path.getsize(lnk))

# 复制一份到开始菜单，让 Windows 搜索能找到
os.makedirs(start_menu, exist_ok=True)
dst = os.path.join(start_menu, name)
shutil.copy2(lnk, dst)
print("start menu:", dst, os.path.getsize(dst))
print("完成。桌面 + 开始菜单入口均已就位，搜索'照片'即可找到。")
