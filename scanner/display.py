"""
显示格式化模块
~~~~~~~~~~~~~~~

负责将扫描结果格式化为不同的显示格式。
"""

import json
import sys
from typing import List, Optional, Dict, Any
from enum import Enum
from .file_scanner import FileInfo


class DisplayFormat(Enum):
    """显示格式枚举"""
    TREE = "tree"
    LIST = "list"
    JSON = "json"
    SIMPLE = "simple"


class DisplayFormatter:
    """显示格式化器"""
    
    def __init__(self, format_type: DisplayFormat = DisplayFormat.TREE, 
                 max_items: Optional[int] = None, 
                 show_size: bool = True,
                 use_colors: bool = True):
        """
        初始化显示格式化器
        
        Args:
            format_type: 显示格式类型
            max_items: 最大显示项目数量
            show_size: 是否显示文件大小
            use_colors: 是否使用彩色输出（Windows CMD可能不支持）
        """
        self.format_type = format_type
        self.max_items = max_items
        self.show_size = show_size
        self.use_colors = use_colors and self._supports_color()
        
        # 图标和颜色定义
        self.icons = {
            'folder': '📁',
            'file': '📄',
            'tree_branch': '├── ',
            'tree_last': '└── ',
            'tree_pipe': '│   ',
            'tree_space': '    '
        }
        
        self.colors = {
            'folder': '\033[94m',      # 蓝色
            'file': '\033[92m',        # 绿色
            'size': '\033[93m',        # 黄色
            'path': '\033[96m',        # 青色
            'reset': '\033[0m',        # 重置
            'bold': '\033[1m',         # 粗体
            'dim': '\033[2m'           # 暗淡
        }
    
    def _supports_color(self) -> bool:
        """检查终端是否支持彩色输出"""
        return (
            hasattr(sys.stdout, 'isatty') and 
            sys.stdout.isatty() and 
            sys.platform != 'win32'  # Windows CMD通常不支持ANSI颜色
        )
    
    def _colorize(self, text: str, color_name: str) -> str:
        """给文本添加颜色"""
        if not self.use_colors:
            return text
        
        color = self.colors.get(color_name, '')
        reset = self.colors.get('reset', '')
        return f"{color}{text}{reset}"
    
    def _format_size(self, size_bytes: int) -> str:
        """
        格式化文件大小显示
        
        Args:
            size_bytes: 字节大小
            
        Returns:
            格式化后的大小字符串
        """
        if size_bytes == 0:
            return "0 B"
        
        units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
        unit_index = 0
        size = float(size_bytes)
        
        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1
        
        if unit_index == 0:
            return f"{int(size)} {units[unit_index]}"
        else:
            return f"{size:.1f} {units[unit_index]}"
    
    def _get_limited_children(self, file_info: FileInfo) -> List[FileInfo]:
        """获取限制数量的子项目"""
        if self.max_items is None:
            return file_info.children
        return file_info.children[:self.max_items]
    
    def _format_tree_item(self, file_info: FileInfo, prefix: str = "", 
                         is_last: bool = True) -> List[str]:
        """
        格式化树形结构的单个项目
        
        Args:
            file_info: 文件信息对象
            prefix: 前缀字符串
            is_last: 是否是最后一个项目
            
        Returns:
            格式化后的字符串列表
        """
        lines = []
        
        # 选择图标和颜色
        icon = self.icons['folder'] if file_info.is_directory else self.icons['file']
        color = 'folder' if file_info.is_directory else 'file'
        
        # 构建当前项目的显示文本
        name = self._colorize(file_info.name, color)
        size_str = f" ({self._colorize(self._format_size(file_info.size), 'size')})" if self.show_size else ""
        
        # 构建完整的行
        branch = self.icons['tree_last'] if is_last else self.icons['tree_branch']
        line = f"{prefix}{branch}{icon} {name}{size_str}"
        lines.append(line)
        
        # 处理子项目
        if file_info.is_directory and file_info.children:
            children = self._get_limited_children(file_info)
            child_prefix = prefix + (self.icons['tree_space'] if is_last else self.icons['tree_pipe'])
            
            for i, child in enumerate(children):
                is_child_last = (i == len(children) - 1)
                child_lines = self._format_tree_item(child, child_prefix, is_child_last)
                lines.extend(child_lines)
            
            # 如果有更多项目被截断，显示提示
            if self.max_items and len(file_info.children) > self.max_items:
                truncated_count = len(file_info.children) - self.max_items
                truncated_line = f"{child_prefix}{self.icons['tree_last']}... ({truncated_count} 个项目被隐藏)"
                lines.append(self._colorize(truncated_line, 'dim'))
        
        return lines
    
    def _format_list_item(self, file_info: FileInfo, 
                         current_path: str = "") -> List[Dict[str, Any]]:
        """
        格式化列表格式的项目
        
        Args:
            file_info: 文件信息对象
            current_path: 当前路径
            
        Returns:
            项目信息字典列表
        """
        items = []
        
        # 当前项目信息
        full_path = f"{current_path}/{file_info.name}" if current_path else file_info.name
        item = {
            'name': file_info.name,
            'path': full_path,
            'size': file_info.size,
            'size_formatted': self._format_size(file_info.size),
            'is_directory': file_info.is_directory,
            'type': 'folder' if file_info.is_directory else 'file'
        }
        items.append(item)
        
        # 递归处理子项目
        if file_info.is_directory and file_info.children:
            children = self._get_limited_children(file_info)
            for child in children:
                child_items = self._format_list_item(child, full_path)
                items.extend(child_items)
        
        return items
    
    def display_tree(self, file_info: FileInfo) -> str:
        """
        显示树形格式
        
        Args:
            file_info: 要显示的文件信息
            
        Returns:
            格式化后的树形字符串
        """
        if not file_info:
            return "没有数据可显示"
        
        lines = []
        
        # 根目录项目
        icon = self.icons['folder'] if file_info.is_directory else self.icons['file']
        color = 'folder' if file_info.is_directory else 'file'
        name = self._colorize(file_info.name, color)
        size_str = f" ({self._colorize(self._format_size(file_info.size), 'size')})" if self.show_size else ""
        
        root_line = f"{icon} {name}{size_str}"
        lines.append(root_line)
        
        # 子项目
        if file_info.is_directory and file_info.children:
            children = self._get_limited_children(file_info)
            for i, child in enumerate(children):
                is_last = (i == len(children) - 1)
                child_lines = self._format_tree_item(child, "", is_last)
                lines.extend(child_lines)
            
            # 截断提示
            if self.max_items and len(file_info.children) > self.max_items:
                truncated_count = len(file_info.children) - self.max_items
                truncated_line = f"... ({truncated_count} 个项目被隐藏)"
                lines.append(self._colorize(truncated_line, 'dim'))
        
        return "\n".join(lines)
    
    def display_list(self, file_info: FileInfo) -> str:
        """
        显示列表格式
        
        Args:
            file_info: 要显示的文件信息
            
        Returns:
            格式化后的列表字符串
        """
        if not file_info:
            return "没有数据可显示"
        
        items = self._format_list_item(file_info)
        
        # 按大小排序
        items.sort(key=lambda x: x['size'], reverse=True)
        
        # 限制显示数量
        if self.max_items:
            items = items[:self.max_items]
        
        lines = []
        lines.append(f"{'类型':<6} {'大小':<12} {'路径'}")
        lines.append("-" * 80)
        
        for item in items:
            type_icon = '📁' if item['is_directory'] else '📄'
            type_str = self._colorize(f"{type_icon} {item['type']}", 
                                    'folder' if item['is_directory'] else 'file')
            size_str = self._colorize(item['size_formatted'], 'size')
            path_str = self._colorize(item['path'], 'path')
            
            lines.append(f"{type_str:<6} {size_str:<12} {path_str}")
        
        return "\n".join(lines)
    
    def display_json(self, file_info: FileInfo) -> str:
        """
        显示JSON格式
        
        Args:
            file_info: 要显示的文件信息
            
        Returns:
            JSON格式字符串
        """
        def to_dict(info: FileInfo) -> Dict[str, Any]:
            """将FileInfo转换为字典"""
            result = {
                'name': info.name,
                'path': info.path,
                'size': info.size,
                'size_formatted': self._format_size(info.size),
                'is_directory': info.is_directory,
                'level': info.level
            }
            
            if info.is_directory and info.children:
                children = self._get_limited_children(info)
                result['children'] = [to_dict(child) for child in children]
            
            return result
        
        if not file_info:
            return json.dumps({'error': '没有数据可显示'}, indent=2, ensure_ascii=False)
        
        data = to_dict(file_info)
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    def display_simple(self, file_info: FileInfo) -> str:
        """
        显示简单格式（只显示名称和大小）
        
        Args:
            file_info: 要显示的文件信息
            
        Returns:
            简单格式字符串
        """
        if not file_info:
            return "没有数据可显示"
        
        lines = []
        
        def add_items(info: FileInfo, indent: int = 0):
            """递归添加项目"""
            prefix = "  " * indent
            icon = "📁" if info.is_directory else "📄"
            size_str = self._format_size(info.size)
            lines.append(f"{prefix}{icon} {info.name} - {size_str}")
            
            if info.is_directory and info.children:
                children = self._get_limited_children(info)
                for child in children:
                    add_items(child, indent + 1)
        
        add_items(file_info)
        return "\n".join(lines)
    
    def format_output(self, file_info: FileInfo) -> str:
        """
        根据设置的格式类型格式化输出
        
        Args:
            file_info: 要格式化的文件信息
            
        Returns:
            格式化后的字符串
        """
        if self.format_type == DisplayFormat.TREE:
            return self.display_tree(file_info)
        elif self.format_type == DisplayFormat.LIST:
            return self.display_list(file_info)
        elif self.format_type == DisplayFormat.JSON:
            return self.display_json(file_info)
        elif self.format_type == DisplayFormat.SIMPLE:
            return self.display_simple(file_info)
        else:
            return self.display_tree(file_info)  # 默认使用树形格式
    
    def save_to_file(self, file_info: FileInfo, filename: str):
        """
        将格式化后的结果保存到文件
        
        Args:
            file_info: 要保存的文件信息
            filename: 保存的文件名
        """
        output = self.format_output(file_info)
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"结果已保存到: {filename}")
        except Exception as e:
            print(f"保存文件时出错: {e}")


# 导出主要类
__all__ = ['DisplayFormatter', 'DisplayFormat']