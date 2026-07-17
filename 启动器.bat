@echo off
chcp 65001 >nul
title 文件大小扫描工具 - 启动器

echo.
echo ================================================
echo     文件大小扫描工具 v1.0.0
echo ================================================
echo.
echo 🚀 正在启动主启动器...
echo.

python launcher.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ 启动失败！
    echo.
    echo 可能的原因：
    echo 1. Python未安装或未添加到PATH
    echo 2. 依赖文件缺失
    echo.
    echo 💡 建议尝试：
    echo 1. 直接运行: python main.py
    echo 2. 查看帮助: python main.py --help
    echo.
    pause
) else (
    echo.
    echo ✅ 程序已退出
    echo.
)

pause 