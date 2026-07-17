"""
文件大小扫描工具 - 启动器
~~~~~~~~~~~~~~~~~~~~~~

提供命令行和图形界面两种启动方式的选择。
"""

import sys
import os
from pathlib import Path

def show_menu():
    """显示启动菜单"""
    print("=" * 50)
    print("    文件大小扫描工具 v1.0.0")
    print("=" * 50)
    print()
    print("请选择启动方式:")
    print()
    print("1. 🖥️  图形界面 (推荐)")
    print("   - 友好的图形操作界面")
    print("   - 可视化设置所有参数")
    print("   - 实时显示扫描进度")
    print()
    print("2. 💻 命令行界面")
    print("   - 传统的命令行操作")
    print("   - 适合高级用户和脚本调用")
    print("   - 支持所有高级参数")
    print()
    print("3. 📖 查看帮助")
    print("   - 显示详细的使用说明")
    print()
    print("4. 🧪 运行测试")
    print("   - 运行自动测试验证功能")
    print()
    print("5. 🚪 退出")
    print()
    
    while True:
        try:
            choice = input("请输入选择 (1-5): ").strip()
            
            if choice == "1":
                return "gui"
            elif choice == "2":
                return "cli"
            elif choice == "3":
                return "help"
            elif choice == "4":
                return "test"
            elif choice == "5":
                return "exit"
            else:
                print("❌ 无效选择，请输入 1-5 之间的数字")
        except KeyboardInterrupt:
            print("\n👋 再见！")
            return "exit"

def launch_gui():
    """启动图形界面"""
    try:
        import tkinter
        print("🚀 启动图形界面...")
        from gui_app import main
        main()
    except ImportError:
        print("❌ 错误: 无法导入tkinter模块")
        print("请确保Python安装时包含了tkinter")
        print("或者使用命令行界面: python main.py")
    except Exception as e:
        print(f"❌ 启动图形界面时出错: {e}")
        print("请尝试使用命令行界面: python main.py")

def launch_cli():
    """启动命令行界面"""
    print("🚀 启动命令行界面...")
    print("使用 'python main.py --help' 查看所有可用参数")
    print()
    
    # 导入并运行主程序
    from main import main
    main()

def show_help():
    """显示帮助信息"""
    print("=" * 60)
    print("文件大小扫描工具 - 详细帮助")
    print("=" * 60)
    print()
    
    print("🎯 工具功能:")
    print("• 扫描指定目录或全盘扫描")
    print("• 按文件大小从大到小排序")
    print("• 保持原始目录结构显示")
    print("• 支持多种输出格式")
    print("• 可保存扫描结果到文件")
    print()
    
    print("📁 项目文件:")
    print("• main.py          - 命令行主程序")
    print("• gui_app.py       - 图形界面程序")
    print("• launcher.py      - 启动器 (当前文件)")
    print("• test_scanner.py  - 自动测试程序")
    print("• demo.py          - 功能演示程序")
    print("• README.md        - 详细文档")
    print("• 快速开始指南.md   - 快速上手指南")
    print()
    
    print("🚀 启动方式:")
    print("1. 图形界面: python gui_app.py")
    print("2. 命令行: python main.py")
    print("3. 启动器: python launcher.py")
    print("4. 测试: python test_scanner.py")
    print("5. 演示: python demo.py")
    print()
    
    print("💡 快速开始:")
    print("• 图形界面: 双击 gui_app.py 或运行 python gui_app.py")
    print("• 命令行: python main.py --path \"C:\\Users\" --format list --top 10")
    print()
    
    print("📞 获取更多帮助:")
    print("• 命令行帮助: python main.py --help")
    print("• 查看文档: 阅读 README.md 文件")
    print("• 快速指南: 阅读 快速开始指南.md 文件")

def run_tests():
    """运行测试"""
    print("🧪 运行自动测试...")
    try:
        from test_scanner import run_all_tests
        success = run_all_tests()
        if success:
            print("✅ 所有测试通过！工具可以正常使用。")
        else:
            print("❌ 部分测试失败，请检查错误信息。")
    except Exception as e:
        print(f"❌ 运行测试时出错: {e}")

def main():
    """主启动函数"""
    # 检查是否在正确的目录
    if not os.path.exists("main.py"):
        print("❌ 错误: 请在文件大小扫描工具目录中运行此脚本")
        print("当前目录:", os.getcwd())
        return
    
    # 显示启动菜单
    choice = show_menu()
    
    if choice == "gui":
        launch_gui()
    elif choice == "cli":
        launch_cli()
    elif choice == "help":
        show_help()
        input("\n👆 按回车键返回主菜单...")
        main()  # 递归调用显示菜单
    elif choice == "test":
        run_tests()
        input("\n👆 按回车键返回主菜单...")
        main()  # 递归调用显示菜单
    elif choice == "exit":
        print("👋 感谢使用文件大小扫描工具！")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 程序被用户中断，再见！")
    except Exception as e:
        print(f"\n❌ 程序运行时出错: {e}")
        print("请检查Python环境和依赖项") 