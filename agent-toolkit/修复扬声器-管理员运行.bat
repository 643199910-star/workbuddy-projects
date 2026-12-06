@echo off
chcp 65001 >nul
title 扬声器无声修复工具
color 0A

echo ==========================================
echo        扬声器无声 - 一键修复工具
echo ==========================================
echo.

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] 请右键本文件，选择"以管理员身份运行"！
    echo.
    pause
    exit /b 1
)
echo [OK] 已获得管理员权限
echo.

echo ------------------------------------------
echo 步骤 1/4：检查并启动音频服务
echo ------------------------------------------
sc config Audiosrv start= auto >nul 2>&1
sc config AudioEndpointBuilder start= auto >nul 2>&1
sc start AudioEndpointBuilder >nul 2>&1
sc start Audiosrv >nul 2>&1
echo 音频服务已设为自动并启动
echo.

echo ------------------------------------------
echo 步骤 2/4：重启音频相关进程
echo ------------------------------------------
taskkill /f /im audiodg.exe >nul 2>&1
timeout /t 2 /nobreak >nul
echo 音频图形进程已重启
echo.

echo ------------------------------------------
echo 步骤 3/4：运行 Windows 音频疑难解答
echo ------------------------------------------
echo 即将打开系统自带的音频诊断，请按提示完成...
start ms-settings:troubleshoot
echo.

echo ------------------------------------------
echo 步骤 4/4：打开声音设置供手动确认
echo ------------------------------------------
start ms-settings:sound
echo.

echo ==========================================
echo 自动部分已完成。
echo.
echo 请在打开的声音设置里确认：
echo   1. 输出设备选"扬声器 (Senary Audio)"
echo   2. 音量滑块拉到 80%% 以上
echo   3. 点设备名 -^> 高级 -^> 关闭"音频增强"
echo   4. 默认格式改为"16位 44100 Hz"
echo   5. 点"测试"按钮听是否有声
echo.
echo 如果仍然无声，请返回对话告诉我，我继续处理驱动重装。
echo ==========================================
echo.
pause
