"""
文件大小扫描工具 - 图形用户界面
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

为用户提供友好的图形界面来操作文件大小扫描工具。
支持所有命令行功能，但通过图形界面操作。
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import queue
import time

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from scanner import FileScanner, DisplayFormatter, DisplayFormat


class ScannerGUI:
    """文件大小扫描工具图形界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("文件大小扫描工具 v1.0.0")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # 设置图标和样式
        self.setup_styles()
        
        # 创建变量
        self.scan_path = tk.StringVar(value=".")
        self.scan_depth = tk.IntVar(value=0)  # 0表示无限制
        self.max_items = tk.IntVar(value=0)   # 0表示显示所有
        self.output_format = tk.StringVar(value="tree")
        self.output_file = tk.StringVar()
        self.show_size = tk.BooleanVar(value=True)
        self.use_colors = tk.BooleanVar(value=True)
        self.quiet_mode = tk.BooleanVar(value=False)
        
        # 扫描状态
        self.is_scanning = False
        self.scanner = None
        self.scan_queue = queue.Queue()
        
        # 创建界面
        self.create_widgets()
        
        # 启动消息处理
        self.process_messages()
    
    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置样式
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 10, 'bold'))
        style.configure('Success.TLabel', foreground='green')
        style.configure('Warning.TLabel', foreground='orange')
        style.configure('Error.TLabel', foreground='red')
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="文件大小扫描工具", style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 扫描设置框架
        settings_frame = ttk.LabelFrame(main_frame, text="扫描设置", padding="10")
        settings_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        settings_frame.columnconfigure(1, weight=1)
        
        # 扫描路径
        ttk.Label(settings_frame, text="扫描路径:").grid(row=0, column=0, sticky=tk.W, pady=5)
        path_frame = ttk.Frame(settings_frame)
        path_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        path_frame.columnconfigure(0, weight=1)
        
        self.path_entry = ttk.Entry(path_frame, textvariable=self.scan_path, width=50)
        self.path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(path_frame, text="浏览", command=self.browse_path).grid(row=0, column=1)
        ttk.Button(path_frame, text="全盘扫描", command=self.set_full_scan).grid(row=0, column=2, padx=(5, 0))
        
        # 扫描选项
        options_frame = ttk.Frame(settings_frame)
        options_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 深度限制
        ttk.Label(options_frame, text="扫描深度:").grid(row=0, column=0, sticky=tk.W)
        depth_spinbox = ttk.Spinbox(options_frame, from_=0, to=10, textvariable=self.scan_depth, width=10)
        depth_spinbox.grid(row=0, column=1, padx=(5, 20))
        ttk.Label(options_frame, text="(0=无限制)").grid(row=0, column=2, sticky=tk.W)
        
        # 显示数量
        ttk.Label(options_frame, text="显示数量:").grid(row=0, column=3, sticky=tk.W)
        items_spinbox = ttk.Spinbox(options_frame, from_=0, to=1000, textvariable=self.max_items, width=10)
        items_spinbox.grid(row=0, column=4, padx=(5, 20))
        ttk.Label(options_frame, text="(0=显示所有)").grid(row=0, column=5, sticky=tk.W)
        
        # 显示选项框架
        display_frame = ttk.LabelFrame(main_frame, text="显示选项", padding="10")
        display_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 输出格式
        ttk.Label(display_frame, text="输出格式:").grid(row=0, column=0, sticky=tk.W, pady=5)
        format_combo = ttk.Combobox(display_frame, textvariable=self.output_format, 
                                   values=["tree", "list", "json", "simple"], 
                                   state="readonly", width=15)
        format_combo.grid(row=0, column=1, padx=(10, 20), pady=5)
        
        # 复选框选项
        checkboxes_frame = ttk.Frame(display_frame)
        checkboxes_frame.grid(row=0, column=2, sticky=tk.W, pady=5)
        
        ttk.Checkbutton(checkboxes_frame, text="显示文件大小", variable=self.show_size).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(checkboxes_frame, text="使用颜色", variable=self.use_colors).grid(row=0, column=1, sticky=tk.W, padx=(20, 0))
        ttk.Checkbutton(checkboxes_frame, text="静默模式", variable=self.quiet_mode).grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        
        # 输出文件
        ttk.Label(display_frame, text="保存到文件:").grid(row=1, column=0, sticky=tk.W, pady=5)
        file_frame = ttk.Frame(display_frame)
        file_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        file_frame.columnconfigure(0, weight=1)
        
        self.file_entry = ttk.Entry(file_frame, textvariable=self.output_file, width=40)
        self.file_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(file_frame, text="选择文件", command=self.browse_output_file).grid(row=0, column=1)
        
        # 控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        self.scan_button = ttk.Button(button_frame, text="开始扫描", command=self.start_scan)
        self.scan_button.grid(row=0, column=0, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="停止扫描", command=self.stop_scan, state="disabled")
        self.stop_button.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Button(button_frame, text="清空结果", command=self.clear_results).grid(row=0, column=2, padx=(0, 10))
        ttk.Button(button_frame, text="帮助", command=self.show_help).grid(row=0, column=3)
        
        # 进度条
        self.progress_var = tk.StringVar(value="就绪")
        progress_label = ttk.Label(main_frame, textvariable=self.progress_var, style='Header.TLabel')
        progress_label.grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 结果显示区域
        result_frame = ttk.LabelFrame(main_frame, text="扫描结果", padding="5")
        result_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        # 创建文本区域和滚动条
        text_frame = ttk.Frame(result_frame)
        text_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, height=20)
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E))
    
    def browse_path(self):
        """浏览选择扫描路径"""
        path = filedialog.askdirectory(title="选择要扫描的目录")
        if path:
            self.scan_path.set(path)
    
    def set_full_scan(self):
        """设置为全盘扫描"""
        self.scan_path.set("FULL_SCAN")
    
    def browse_output_file(self):
        """浏览选择输出文件"""
        file_types = [
            ("文本文件", "*.txt"),
            ("JSON文件", "*.json"),
            ("所有文件", "*.*")
        ]
        filename = filedialog.asksaveasfilename(
            title="选择保存文件",
            filetypes=file_types,
            defaultextension=".txt"
        )
        if filename:
            self.output_file.set(filename)
    
    def start_scan(self):
        """开始扫描"""
        if self.is_scanning:
            return
        
        # 验证路径
        path = self.scan_path.get()
        if path == "FULL_SCAN":
            # 全盘扫描
            pass
        elif not os.path.exists(path):
            messagebox.showerror("错误", f"路径不存在: {path}")
            return
        
        # 更新界面状态
        self.is_scanning = True
        self.scan_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress_bar.start()
        self.progress_var.set("正在扫描...")
        self.status_var.set("扫描中...")
        
        # 清空结果
        self.result_text.delete(1.0, tk.END)
        
        # 在新线程中执行扫描
        scan_thread = threading.Thread(target=self.scan_worker, daemon=True)
        scan_thread.start()
    
    def scan_worker(self):
        """扫描工作线程"""
        try:
            # 创建扫描器
            depth = self.scan_depth.get() if self.scan_depth.get() > 0 else None
            self.scanner = FileScanner(
                max_depth=depth,
                show_progress=not self.quiet_mode.get()
            )
            
            # 获取扫描参数
            path = self.scan_path.get()
            max_items = self.max_items.get() if self.max_items.get() > 0 else None
            
            # 创建格式化器
            format_map = {
                "tree": DisplayFormat.TREE,
                "list": DisplayFormat.LIST,
                "json": DisplayFormat.JSON,
                "simple": DisplayFormat.SIMPLE
            }
            
            formatter = DisplayFormatter(
                format_type=format_map.get(self.output_format.get(), DisplayFormat.TREE),
                max_items=max_items,
                show_size=self.show_size.get(),
                use_colors=self.use_colors.get()
            )
            
            # 执行扫描
            if path == "FULL_SCAN":
                self.scan_queue.put(("progress", "开始全盘扫描..."))
                results = self.scanner.scan_full_system()
                
                if not results:
                    self.scan_queue.put(("error", "没有找到任何可扫描的驱动器"))
                    return
                
                # 显示每个驱动器的结果
                for i, result in enumerate(results):
                    if i > 0:
                        self.scan_queue.put(("output", "\n" + "=" * 60 + "\n"))
                    
                    output = formatter.format_output(result)
                    self.scan_queue.put(("output", output))
                    
                    # 保存到文件
                    if self.output_file.get():
                        drive_name = result.name.replace(':', '').replace('\\', '_')
                        output_path = f"{Path(self.output_file.get()).stem}_{drive_name}{Path(self.output_file.get()).suffix}"
                        formatter.save_to_file(result, output_path)
                        self.scan_queue.put(("progress", f"结果已保存到: {output_path}"))
            
            else:
                self.scan_queue.put(("progress", f"开始扫描路径: {path}"))
                result = self.scanner.scan_path(path)
                
                if not result:
                    self.scan_queue.put(("error", "扫描失败或没有找到任何文件"))
                    return
                
                # 显示结果
                output = formatter.format_output(result)
                self.scan_queue.put(("output", "=" * 60 + "\n"))
                self.scan_queue.put(("output", "📊 扫描结果:\n"))
                self.scan_queue.put(("output", "=" * 60 + "\n"))
                self.scan_queue.put(("output", output))
                
                # 保存到文件
                if self.output_file.get():
                    formatter.save_to_file(result, self.output_file.get())
                    self.scan_queue.put(("progress", f"结果已保存到: {self.output_file.get()}"))
            
            self.scan_queue.put(("success", "扫描完成！"))
            
        except Exception as e:
            self.scan_queue.put(("error", f"扫描过程中发生错误: {e}"))
    
    def stop_scan(self):
        """停止扫描"""
        if self.scanner:
            self.scanner.stop_scan()
        
        self.is_scanning = False
        self.scan_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.progress_bar.stop()
        self.progress_var.set("扫描已停止")
        self.status_var.set("已停止")
    
    def clear_results(self):
        """清空结果显示"""
        self.result_text.delete(1.0, tk.END)
        self.status_var.set("结果已清空")
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """
文件大小扫描工具 - 使用帮助

🎯 基本功能:
• 扫描指定目录或全盘扫描
• 按文件大小排序显示
• 支持多种显示格式
• 可保存扫描结果

📋 参数说明:
• 扫描路径: 选择要扫描的目录，或选择"全盘扫描"
• 扫描深度: 限制扫描层级，0表示无限制
• 显示数量: 只显示前N个最大项目，0表示显示所有
• 输出格式: tree(树形)、list(列表)、json(JSON)、simple(简单)
• 显示选项: 控制是否显示文件大小、使用颜色等
• 保存文件: 将扫描结果保存到指定文件

💡 使用技巧:
1. 首次使用建议先扫描小目录测试
2. 大目录扫描时可以使用深度限制
3. 使用列表格式快速找到大文件
4. 重要扫描结果建议保存到文件

⚠️ 注意事项:
• 全盘扫描可能需要较长时间
• 某些系统目录可能需要管理员权限
• 可以随时使用"停止扫描"按钮中断
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("使用帮助")
        help_window.geometry("600x500")
        help_window.resizable(True, True)
        
        text_widget = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(1.0, help_text)
        text_widget.config(state=tk.DISABLED)
    
    def process_messages(self):
        """处理扫描消息"""
        try:
            while True:
                msg_type, message = self.scan_queue.get_nowait()
                
                if msg_type == "output":
                    self.result_text.insert(tk.END, message + "\n")
                    self.result_text.see(tk.END)
                elif msg_type == "progress":
                    self.progress_var.set(message)
                    self.status_var.set(message)
                elif msg_type == "success":
                    self.progress_var.set(message)
                    self.status_var.set("扫描完成")
                    self.is_scanning = False
                    self.scan_button.config(state="normal")
                    self.stop_button.config(state="disabled")
                    self.progress_bar.stop()
                elif msg_type == "error":
                    self.progress_var.set("扫描出错")
                    self.status_var.set("扫描失败")
                    self.is_scanning = False
                    self.scan_button.config(state="normal")
                    self.stop_button.config(state="disabled")
                    self.progress_bar.stop()
                    messagebox.showerror("错误", message)
                
        except queue.Empty:
            pass
        
        # 每100ms检查一次消息
        self.root.after(100, self.process_messages)


def main():
    """主函数"""
    root = tk.Tk()
    app = ScannerGUI(root)
    
    # 设置窗口图标（如果有的话）
    try:
        root.iconbitmap("icon.ico")
    except:
        pass
    
    # 启动主循环
    root.mainloop()


if __name__ == "__main__":
    main() 