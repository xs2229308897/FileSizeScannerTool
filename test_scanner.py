"""
文件大小扫描工具 - 测试脚本
~~~~~~~~~~~~~~~~~~~~~~~

简单的测试脚本，用于验证扫描工具的基本功能。
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from scanner import FileScanner, DisplayFormatter, DisplayFormat


def create_test_structure():
    """创建测试用的文件结构"""
    # 创建临时目录
    temp_dir = tempfile.mkdtemp(prefix="scanner_test_")
    print(f"创建测试目录: {temp_dir}")
    
    # 创建测试文件和目录
    test_files = [
        ("small_file.txt", "小文件内容"),
        ("medium_file.txt", "中等文件内容" * 100),
        ("large_file.txt", "大文件内容" * 1000),
    ]
    
    # 创建子目录
    subdir = os.path.join(temp_dir, "subdirectory")
    os.makedirs(subdir, exist_ok=True)
    
    # 创建文件
    for filename, content in test_files:
        # 主目录中的文件
        with open(os.path.join(temp_dir, filename), 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 子目录中的文件
        with open(os.path.join(subdir, f"sub_{filename}"), 'w', encoding='utf-8') as f:
            f.write(content * 2)  # 子目录文件更大一些
    
    return temp_dir


def test_basic_scan():
    """测试基本扫描功能"""
    print("=" * 50)
    print("测试 1: 基本扫描功能")
    print("=" * 50)
    
    # 创建测试结构
    test_dir = create_test_structure()
    
    try:
        # 创建扫描器
        scanner = FileScanner(show_progress=True)
        
        # 扫描测试目录
        result = scanner.scan_path(test_dir)
        
        if result:
            print(f"✅ 扫描成功!")
            print(f"目录名: {result.name}")
            print(f"总大小: {scanner._format_size(result.size)}")
            print(f"子项目数: {len(result.children)}")
            return True
        else:
            print("❌ 扫描失败!")
            return False
    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    
    finally:
        # 清理测试目录
        import shutil
        try:
            shutil.rmtree(test_dir)
            print(f"清理测试目录: {test_dir}")
        except:
            pass


def test_display_formats():
    """测试不同的显示格式"""
    print("\\n" + "=" * 50)
    print("测试 2: 显示格式")
    print("=" * 50)
    
    # 创建测试结构
    test_dir = create_test_structure()
    
    try:
        # 扫描目录
        scanner = FileScanner(show_progress=False)
        result = scanner.scan_path(test_dir)
        
        if not result:
            print("❌ 扫描失败，无法测试显示格式")
            return False
        
        # 测试不同格式
        formats = [
            (DisplayFormat.TREE, "树形格式"),
            (DisplayFormat.LIST, "列表格式"),
            (DisplayFormat.SIMPLE, "简单格式"),
            (DisplayFormat.JSON, "JSON格式")
        ]
        
        for format_type, format_name in formats:
            print(f"\\n📋 {format_name}:")
            print("-" * 30)
            
            formatter = DisplayFormatter(
                format_type=format_type,
                max_items=5,  # 限制显示数量
                show_size=True,
                use_colors=False  # 禁用颜色以便测试
            )
            
            output = formatter.format_output(result)
            # 只显示前几行，避免输出过长
            lines = output.split('\\n')[:10]
            print('\\n'.join(lines))
            
            if len(lines) >= 10:
                print("... (输出已截断)")
        
        print("✅ 显示格式测试完成!")
        return True
    
    except Exception as e:
        print(f"❌ 显示格式测试失败: {e}")
        return False
    
    finally:
        # 清理测试目录
        import shutil
        try:
            shutil.rmtree(test_dir)
        except:
            pass


def test_depth_limit():
    """测试深度限制功能"""
    print("\\n" + "=" * 50)
    print("测试 3: 深度限制")
    print("=" * 50)
    
    # 创建更深的目录结构
    temp_dir = tempfile.mkdtemp(prefix="scanner_depth_test_")
    
    try:
        # 创建多层目录
        current_path = temp_dir
        for i in range(5):
            current_path = os.path.join(current_path, f"level_{i}")
            os.makedirs(current_path, exist_ok=True)
            
            # 在每层创建一个文件
            with open(os.path.join(current_path, f"file_level_{i}.txt"), 'w') as f:
                f.write(f"Level {i} content")
        
        # 测试不同深度限制
        for depth in [1, 2, 3]:
            print(f"\\n🔍 测试深度限制: {depth}")
            scanner = FileScanner(max_depth=depth, show_progress=False)
            result = scanner.scan_path(temp_dir)
            
            if result:
                formatter = DisplayFormatter(
                    format_type=DisplayFormat.SIMPLE,
                    show_size=False,
                    use_colors=False
                )
                output = formatter.format_output(result)
                lines = output.split('\\n')[:8]  # 限制显示行数
                print('\\n'.join(lines))
            else:
                print("❌ 扫描失败")
        
        print("✅ 深度限制测试完成!")
        return True
    
    except Exception as e:
        print(f"❌ 深度限制测试失败: {e}")
        return False
    
    finally:
        # 清理测试目录
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


def run_all_tests():
    """运行所有测试"""
    print("🧪 开始运行文件扫描工具测试...")
    print()
    
    tests = [
        test_basic_scan,
        test_display_formats,
        test_depth_limit
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ 测试 {test_func.__name__} 出现异常: {e}")
            failed += 1
    
    print("\\n" + "=" * 50)
    print("📊 测试结果总结")
    print("=" * 50)
    print(f"✅ 通过: {passed}")
    print(f"❌ 失败: {failed}")
    print(f"📈 成功率: {passed/(passed+failed)*100:.1f}%")
    
    if failed == 0:
        print("\\n🎉 所有测试都通过了！工具应该可以正常使用。")
    else:
        print("\\n⚠️  有一些测试失败，请检查错误信息。")
    
    return failed == 0


if __name__ == '__main__':
    run_all_tests()