"""
文件大小扫描工具 - 使用演示脚本
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

这个脚本演示了文件大小扫描工具的各种功能和使用场景。
适合初学者了解和学习如何使用这个工具。
"""

import os
import sys
import time
import subprocess
from pathlib import Path

def print_demo_header(title):
    """打印演示标题"""
    print("=" * 60)
    print(f"🎯 {title}")
    print("=" * 60)

def print_demo_step(step, description):
    """打印演示步骤"""
    print(f"\n📋 步骤 {step}: {description}")
    print("-" * 40)

def run_command(cmd, description=""):
    """运行命令并显示结果"""
    if description:
        print(f"💻 命令: {cmd}")
        print(f"📝 说明: {description}")
        print()
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(f"❌ 错误信息: {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ 执行命令时出错: {e}")
        return False

def wait_for_user():
    """等待用户按键继续"""
    input("\n👆 按回车键继续演示...")

def main():
    """主演示函数"""
    print("🎉 欢迎使用文件大小扫描工具演示程序！")
    print("这个演示将向您展示工具的各种功能和使用方法。")
    print()
    
    # 演示1: 基本扫描功能
    print_demo_header("演示1: 基本扫描功能")
    print_demo_step(1, "扫描当前目录（默认树形格式）")
    run_command(
        "python main.py",
        "这是最基本的用法，扫描当前目录并以树形结构显示结果"
    )
    wait_for_user()
    
    # 演示2: 不同的显示格式
    print_demo_header("演示2: 不同的显示格式")
    
    print_demo_step(1, "列表格式显示")
    run_command(
        "python main.py --format list --top 8",
        "以列表格式显示，并只显示前8个最大的项目"
    )
    wait_for_user()
    
    print_demo_step(2, "简单格式显示")
    run_command(
        "python main.py --format simple --depth 2",
        "使用简单格式，限制扫描深度为2层"
    )
    wait_for_user()
    
    # 演示3: 深度和数量控制
    print_demo_header("演示3: 深度和数量控制")
    
    print_demo_step(1, "深度限制演示")
    run_command(
        "python main.py --depth 1 --no-color",
        "只扫描1层深度，不使用颜色显示"
    )
    wait_for_user()
    
    # 演示4: 保存结果到文件
    print_demo_header("演示4: 保存结果到文件")
    
    print_demo_step(1, "保存为JSON格式")
    run_command(
        "python main.py --format json --output demo_result.json --quiet",
        "将结果保存为JSON格式到文件，使用静默模式"
    )
    
    if os.path.exists("demo_result.json"):
        print("✅ 文件已成功保存！")
        with open("demo_result.json", 'r', encoding='utf-8') as f:
            content = f.read()[:500]  # 只显示前500个字符
        print("📄 文件内容预览:")
        print(content + "..." if len(content) >= 500 else content)
    
    wait_for_user()
    
    # 演示5: 扫描其他目录
    print_demo_header("演示5: 扫描其他目录")
    
    print_demo_step(1, "扫描上级目录")
    run_command(
        'python main.py --path "../" --depth 1 --top 5 --format simple',
        "扫描上级目录，限制深度和显示数量"
    )
    wait_for_user()
    
    # 演示6: 实用技巧
    print_demo_header("演示6: 实用使用技巧")
    
    print("💡 实用技巧和最佳实践:")
    print()
    print("1. 🔍 查找大文件:")
    print("   python main.py --format list --top 10")
    print("   → 快速找到占用空间最大的10个文件/文件夹")
    print()
    print("2. 📊 分析目录结构:")
    print("   python main.py --depth 2 --format tree")
    print("   → 查看目录的整体结构，避免过深扫描")
    print()
    print("3. 💾 导出分析报告:")
    print("   python main.py --format json --output report.json")
    print("   → 生成详细的JSON报告，方便后续分析")
    print()
    print("4. 🚀 快速概览:")
    print("   python main.py --format simple --top 20 --no-color")
    print("   → 简洁显示最重要的信息")
    print()
    print("5. 🎯 特定目录分析:")
    print("   python main.py --path \"C:\\\\Users\" --depth 3")
    print("   → 分析特定目录的空间使用情况")
    
    wait_for_user()
    
    # 结束演示
    print_demo_header("演示完成")
    print("🎉 恭喜！您已经学会了文件大小扫描工具的基本使用方法。")
    print()
    print("📚 更多帮助信息:")
    print("   python main.py --help")
    print()
    print("🧪 运行测试:")
    print("   python test_scanner.py")
    print()
    print("📖 查看详细文档:")
    print("   请参考 README.md 文件")
    print()
    print("💡 提示: 您可以根据自己的需要组合使用不同的参数！")
    
    # 清理演示文件
    cleanup_files = ["demo_result.json"]
    for file in cleanup_files:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"🧹 清理演示文件: {file}")
            except:
                pass

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ 演示被用户中断")
    except Exception as e:
        print(f"\n\n❌ 演示过程中出现错误: {e}")
    finally:
        print("\n👋 感谢使用文件大小扫描工具演示程序！")