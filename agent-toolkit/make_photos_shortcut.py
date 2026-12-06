"""把真正的「照片」库放到桌面 + 开始菜单（可被搜索到）。

关键发现（2026-12-06）：
  用户看到的「照片」库 = OneDrive 照片视图，进程是 OneDrive.App.exe
  （%LOCALAPPDATA%\\Microsoft\\OneDrive\\OneDrive.App.exe，窗口标题「照片」，
   左侧导航：精彩瞬间/库/人员/相册/收藏/这台电脑/回收站）。
  它 **不是** Microsoft.Windows.Photos（Photos.exe）——后者是另一个独立应用，
  manifest 里 AppListEntry="none"，微软故意把它从开始菜单隐藏。

  任务栏固定的 OneDrive.lnk 指向的正是前者，所以照着它做即可。

依赖：comtypes（pip install comtypes）
"""
import os
import shutil

import comtypes.client
from comtypes.client.dynamic import Dispatch

ONEDRIVE_EXE = os.path.join(
    os.environ["LOCALAPPDATA"], "Microsoft", "OneDrive", "OneDrive.App.exe"
)
ONEDRIVE_DIR = os.path.dirname(ONEDRIVE_EXE)
NAME = "照片.lnk"

DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
START_MENU = os.path.join(
    os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs"
)
STALE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stale-shortcuts")

# 之前做错的快捷方式（指向 Photos.exe，不是这个库）——移走而不是删除
STALE = [
    os.path.join(DESKTOP, "Microsoft 照片.lnk"),
    os.path.join(START_MENU, "Microsoft 照片.lnk"),
]

print("OneDrive.App.exe 存在:", os.path.exists(ONEDRIVE_EXE))

script_host = "WScript" + "." + "Shell"
shell = Dispatch(comtypes.client.CreateObject(script_host))

for folder in (DESKTOP, START_MENU):
    os.makedirs(folder, exist_ok=True)
    lnk = os.path.join(folder, NAME)
    sc = shell.CreateShortcut(lnk)
    sc.TargetPath = ONEDRIVE_EXE
    sc.Arguments = ""
    sc.WorkingDirectory = ONEDRIVE_DIR
    sc.IconLocation = ONEDRIVE_EXE + ",0"
    sc.Description = "照片库"
    sc.Save()
    print("created:", lnk, os.path.getsize(lnk))

os.makedirs(STALE_DIR, exist_ok=True)
for p in STALE:
    if os.path.exists(p):
        dst = os.path.join(STALE_DIR, os.path.basename(p))
        shutil.move(p, dst)
        print("moved stale ->", dst)

print("完成。桌面 + 开始菜单的「照片」均指向真正的照片库。")
