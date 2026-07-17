# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

纯 Python 文件大小扫描工具，零外部依赖，提供 CLI 和 Tkinter GUI 两种界面。用于扫描指定目录（或全盘）并按大小排序展示文件/目录占用情况。

## 常用命令

```bash
# CLI 运行
python main.py                              # 扫描当前目录
python main.py --path "C:\Users"            # 扫描指定路径
python main.py --full-scan                  # 全盘扫描
python main.py --depth 3 --top 20 --format json  # 限制深度、数量、输出格式

# GUI 运行
python gui_app.py
python launcher.py                          # 交互式菜单（选择 GUI/CLI/测试/演示）

# 测试（自定义测试框架，非 pytest）
python test_scanner.py

# 演示
python demo.py
```

## 架构

```
main.py (CLI)  ─┐
                 ├──→ FileScanner (scanner/file_scanner.py) ──→ FileInfo 树
gui_app.py (GUI) ┘                                            │
                                                               ▼
                              DisplayFormatter (scanner/display.py) ──→ 控制台/文件
```

- **scanner/file_scanner.py** — 核心扫描引擎。`FileInfo` dataclass 表示树结构文件节点；`FileScanner` 递归遍历目录，返回按大小降序排列的 `FileInfo` 树。支持深度限制、全盘扫描（自动检测 Windows 盘符）、中止扫描。
- **scanner/display.py** — 输出格式化。`DisplayFormat` 枚举（TREE/LIST/JSON/SIMPLE）对应四种展示模式。支持 ANSI 颜色（Windows CMD 自动禁用）、`max_items` 截断、文件保存。
- **main.py** — CLI 入口，`FileScannerApp` 类封装 argparse 解析和 SIGINT 处理。
- **gui_app.py** — GUI 入口，`ScannerGUI` 基于 tkinter ttk。扫描在后台线程执行，通过 `queue.Queue` 与 UI 线程通信，UI 每 100ms 轮询队列。
- **scanner/__init__.py** — 导出 `FileScanner`、`DisplayFormatter`、`DisplayFormat`，定义 `__version__`。

## 开发注意事项

- 项目无构建步骤，直接 `python` 运行
- Python 3.7+ 兼容（使用了 dataclasses、pathlib）
- 无持久化状态，扫描结果仅在内存中，可选保存到文件
- GUI 使用 tkinter（标准库），无需安装额外依赖
- 扫描时自动跳过无权限目录，不中断整体流程
- `requirements.txt` 中的依赖均为可选建议（已注释），实际不需要安装
- `.claude/skills/` 目录是 PM 工作流 Agent 技能定义，与扫描工具核心功能无关
