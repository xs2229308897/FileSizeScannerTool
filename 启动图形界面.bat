@echo off
chcp 65001 >nul
title 文件大小扫描工具 - 图形界面

echo.
echo ================================================
echo     文件大小扫描工具 v1.0.0
echo ================================================
echo.
echo 🚀 正在启动图形界面...
echo.

python gui_app.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ 启动图形界面失败！
    echo.
    echo 可能的原因：
    echo 1. Python未安装或未添加到PATH
    echo 2. tkinter模块未安装
    echo 3. 依赖文件缺失
    echo.
    echo 💡 建议尝试：
    echo 1. 使用命令行界面: python main.py
    echo 2. 运行启动器: python launcher.py
    echo 3. 查看帮助: python main.py --help
    echo.
    pause
) else (
    echo.
    echo ✅ 图形界面已关闭
    echo.
)

pause 