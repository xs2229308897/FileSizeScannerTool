"""
文件大小扫描工具 - 主程序入口
~~~~~~~~~~~~~~~~~~

这是一个用于扫描和分析文件系统中文件大小的命令行工具。

使用方法:
    python main.py                          # 扫描当前目录
    python main.py --path "C:\\Users"       # 扫描指定目录
    python main.py --full-scan              # 全盘扫描
    python main.py --help                   # 显示帮助信息

作者: File Scanner Tool
版本: 1.0.0
"""

import os
import sys
import argparse
import signal
from pathlib import Path
from typing import Optional

# 添加当前目录到Python路径，确保可以导入scanner模块
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from scanner import FileScanner, DisplayFormatter, DisplayFormat


class FileScannerApp:
    """文件扫描工具应用主类"""
    
    def __init__(self):
        self.scanner = None
        self.is_interrupted = False
        
        # 注册信号处理器，支持Ctrl+C中断
        signal.signal(signal.SIGINT, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """处理中断信号"""
        print("\n\\n检测到中断信号，正在停止扫描...")
        self.is_interrupted = True
        if self.scanner:
            self.scanner.stop_scan()
        sys.exit(0)
    
    def _parse_arguments(self) -> argparse.Namespace:
        """解析命令行参数"""
        parser = argparse.ArgumentParser(
            description='文件大小扫描工具 - 帮助您分析磁盘空间使用情况',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
使用示例:
  %(prog)s                                # 扫描当前目录
  %(prog)s --path "C:\\\\Users"             # 扫描指定目录  
  %(prog)s --path "/home/user"            # Linux/Mac扫描指定目录
  %(prog)s --full-scan                    # 全盘扫描所有驱动器
  %(prog)s --path "D:\\\\" --depth 2        # 限制扫描深度为2层
  %(prog)s --path "C:\\\\temp" --top 10     # 只显示前10个最大的项目
  %(prog)s --format list                  # 使用列表格式显示
  %(prog)s --output result.txt            # 将结果保存到文件

注意事项:
  • 全盘扫描可能需要较长时间，建议先从小目录测试
  • 某些系统文件可能需要管理员权限才能访问  
  • 使用 Ctrl+C 可以随时中断扫描
            """
        )
        
        # 扫描路径选项
        path_group = parser.add_mutually_exclusive_group()
        path_group.add_argument(
            '--path', '-p',
            type=str,
            default='.',
            help='指定要扫描的目录路径 (默认: 当前目录)'
        )
        path_group.add_argument(
            '--full-scan', '-f',
            action='store_true',
            help='执行全盘扫描，扫描所有可用驱动器'
        )
        
        # 扫描选项
        parser.add_argument(
            '--depth', '-d',
            type=int,
            default=None,
            help='限制扫描深度 (默认: 无限制)'
        )
        parser.add_argument(
            '--top', '-t',
            type=int,
            default=None,
            help='只显示前N个最大的项目 (默认: 显示所有)'
        )
        
        # 显示选项
        parser.add_argument(
            '--format', '-fmt',
            choices=['tree', 'list', 'json', 'simple'],
            default='tree',
            help='输出格式 (默认: tree)'
        )
        parser.add_argument(
            '--no-size',
            action='store_true',
            help='不显示文件大小'
        )
        parser.add_argument(
            '--no-color',
            action='store_true',
            help='禁用彩色输出'
        )
        parser.add_argument(
            '--quiet', '-q',
            action='store_true',
            help='静默模式，不显示扫描进度'
        )
        
        # 输出选项
        parser.add_argument(
            '--output', '-o',
            type=str,
            help='将结果保存到指定文件'
        )
        
        return parser.parse_args()
    
    def _validate_path(self, path: str) -> bool:
        """验证路径是否存在且可访问"""
        try:
            path_obj = Path(path)
            if not path_obj.exists():
                print(f"错误: 路径不存在: {path}")
                return False
            
            if not os.access(path, os.R_OK):
                print(f"警告: 可能没有读取权限: {path}")
                # 继续执行，让扫描器处理权限问题
            
            return True
        except Exception as e:
            print(f"错误: 无法访问路径 {path}: {e}")
            return False
    
    def _print_welcome(self):
        """显示欢迎信息"""
        print("=" * 60)
        print("     文件大小扫描工具 v1.0.0")
        print("     帮助您分析磁盘空间使用情况")
        print("=" * 60)
        print()
    
    def _print_scan_info(self, args: argparse.Namespace):
        """显示扫描信息"""
        if args.full_scan:
            print("🔍 模式: 全盘扫描")
        else:
            print(f"🔍 扫描路径: {os.path.abspath(args.path)}")
        
        if args.depth:
            print(f"📊 扫描深度: {args.depth} 层")
        else:
            print("📊 扫描深度: 无限制")
        
        if args.top:
            print(f"📈 显示数量: 前 {args.top} 个最大项目")
        
        print(f"📋 输出格式: {args.format}")
        print("-" * 60)
    
    def _create_scanner(self, args: argparse.Namespace) -> FileScanner:
        """创建文件扫描器"""
        return FileScanner(
            max_depth=args.depth,
            show_progress=not args.quiet
        )
    
    def _create_formatter(self, args: argparse.Namespace) -> DisplayFormatter:
        """创建显示格式化器"""
        format_map = {
            'tree': DisplayFormat.TREE,
            'list': DisplayFormat.LIST,
            'json': DisplayFormat.JSON,
            'simple': DisplayFormat.SIMPLE
        }
        
        return DisplayFormatter(
            format_type=format_map[args.format],
            max_items=args.top,
            show_size=not args.no_size,
            use_colors=not args.no_color
        )
    
    def _run_scan(self, args: argparse.Namespace):
        """执行扫描任务"""
        # 创建扫描器和格式化器
        self.scanner = self._create_scanner(args)
        formatter = self._create_formatter(args)
        
        try:
            if args.full_scan:
                # 全盘扫描
                print("🚀 开始全盘扫描...")
                results = self.scanner.scan_full_system()
                
                if not results:
                    print("❌ 没有找到任何可扫描的驱动器")
                    return
                
                # 显示每个驱动器的结果
                for i, result in enumerate(results):
                    if i > 0:
                        print("\\n" + "=" * 60 + "\\n")
                    
                    output = formatter.format_output(result)
                    print(output)
                    
                    if args.output:
                        # 为每个驱动器创建单独的输出文件
                        drive_name = result.name.replace(':', '').replace('\\\\', '_')
                        output_path = f"{Path(args.output).stem}_{drive_name}{Path(args.output).suffix}"
                        formatter.save_to_file(result, output_path)
            
            else:
                # 扫描指定路径
                if not self._validate_path(args.path):
                    return
                
                print("🚀 开始扫描...")
                result = self.scanner.scan_path(args.path)
                
                if not result:
                    print("❌ 扫描失败或没有找到任何文件")
                    return
                
                # 显示结果
                output = formatter.format_output(result)
                print("\\n" + "=" * 60)
                print("📊 扫描结果:")
                print("=" * 60)
                print(output)
                
                # 保存到文件
                if args.output:
                    formatter.save_to_file(result, args.output)
        
        except KeyboardInterrupt:
            print("\\n❌ 用户中断了扫描")
        except Exception as e:
            print(f"❌ 扫描过程中发生错误: {e}")
            if not args.quiet:
                import traceback
                traceback.print_exc()
    
    def run(self):
        """运行主程序"""
        try:
            # 解析参数
            args = self._parse_arguments()
            
            # 显示欢迎信息
            if not args.quiet:
                self._print_welcome()
                self._print_scan_info(args)
            
            # 执行扫描
            self._run_scan(args)
            
            if not args.quiet:
                print("\\n✅ 扫描完成!")
        
        except KeyboardInterrupt:
            print("\\n❌ 程序被用户中断")
            sys.exit(1)
        except Exception as e:
            print(f"❌ 程序运行时发生错误: {e}")
            sys.exit(1)


def main():
    """主入口函数"""
    app = FileScannerApp()
    app.run()


if __name__ == '__main__':
    main()