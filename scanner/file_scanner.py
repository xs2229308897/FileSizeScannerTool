"""
文件扫描器核心模块
~~~~~~~~~~~~~~~~~~~

负责文件系统的递归扫描、大小统计和数据整理。
"""

import os
import sys
import time
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Union
from dataclasses import dataclass
from collections import defaultdict


@dataclass
class FileInfo:
    """文件信息数据类"""
    name: str
    path: str
    size: int
    is_directory: bool
    children: List['FileInfo'] = None
    level: int = 0
    
    def __post_init__(self):
        if self.children is None:
            self.children = []
    
    def add_child(self, child: 'FileInfo'):
        """添加子项目"""
        child.level = self.level + 1
        self.children.append(child)
    
    def sort_children(self, reverse: bool = True):
        """按大小排序子项目"""
        if self.children:
            self.children.sort(key=lambda x: x.size, reverse=reverse)
            # 递归排序子目录
            for child in self.children:
                if child.is_directory:
                    child.sort_children(reverse)


class ScanProgress:
    """扫描进度跟踪器"""
    
    def __init__(self):
        self.files_scanned = 0
        self.dirs_scanned = 0
        self.total_size = 0
        self.start_time = None
        self.current_path = ""
        self.errors = []
    
    def start(self):
        """开始扫描"""
        self.start_time = time.time()
    
    def update(self, path: str, is_dir: bool, size: int = 0):
        """更新进度"""
        self.current_path = path
        if is_dir:
            self.dirs_scanned += 1
        else:
            self.files_scanned += 1
            self.total_size += size
    
    def add_error(self, path: str, error: str):
        """添加错误记录"""
        self.errors.append((path, error))
    
    def get_elapsed_time(self) -> float:
        """获取已用时间"""
        if self.start_time:
            return time.time() - self.start_time
        return 0.0
    
    def get_summary(self) -> Dict:
        """获取扫描摘要"""
        return {
            'files_count': self.files_scanned,
            'dirs_count': self.dirs_scanned,
            'total_size': self.total_size,
            'elapsed_time': self.get_elapsed_time(),
            'errors_count': len(self.errors),
            'errors': self.errors
        }


class FileScanner:
    """文件扫描器主类"""
    
    def __init__(self, max_depth: Optional[int] = None, show_progress: bool = True):
        """
        初始化文件扫描器
        
        Args:
            max_depth: 最大扫描深度，None表示无限制
            show_progress: 是否显示扫描进度
        """
        self.max_depth = max_depth
        self.show_progress = show_progress
        self.progress = ScanProgress()
        self._should_stop = False
    
    def get_drives(self) -> List[str]:
        """获取系统所有驱动器"""
        drives = []
        if sys.platform == 'win32':
            # Windows系统
            import string
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.exists(drive):
                    drives.append(drive)
        else:
            # Unix-like系统
            drives = ['/']
        return drives
    
    def _get_directory_size(self, path: str) -> int:
        """
        递归计算目录大小
        
        Args:
            path: 目录路径
            
        Returns:
            目录总大小（字节）
        """
        total_size = 0
        try:
            for item in os.listdir(path):
                item_path = os.path.join(path, item)
                try:
                    if os.path.isfile(item_path):
                        total_size += os.path.getsize(item_path)
                    elif os.path.isdir(item_path):
                        total_size += self._get_directory_size(item_path)
                except (OSError, PermissionError) as e:
                    self.progress.add_error(item_path, str(e))
                    continue
        except (OSError, PermissionError) as e:
            self.progress.add_error(path, str(e))
        
        return total_size
    
    def _scan_directory(self, path: str, current_depth: int = 0) -> FileInfo:
        """
        递归扫描目录
        
        Args:
            path: 要扫描的路径
            current_depth: 当前扫描深度
            
        Returns:
            FileInfo对象
        """
        if self._should_stop:
            return None
        
        # 检查深度限制
        if self.max_depth is not None and current_depth > self.max_depth:
            return None
        
        try:
            path_obj = Path(path)
            if not path_obj.exists():
                return None
            
            # 显示进度
            if self.show_progress and current_depth == 0:
                print(f"正在扫描: {path}")
            
            # 创建当前目录的FileInfo对象
            dir_info = FileInfo(
                name=path_obj.name or str(path_obj),
                path=str(path_obj),
                size=0,
                is_directory=True,
                level=current_depth
            )
            
            self.progress.update(path, True)
            
            # 扫描目录内容
            try:
                items = []
                for item in os.listdir(path):
                    item_path = os.path.join(path, item)
                    try:
                        if os.path.isfile(item_path):
                            # 处理文件
                            file_size = os.path.getsize(item_path)
                            file_info = FileInfo(
                                name=item,
                                path=item_path,
                                size=file_size,
                                is_directory=False,
                                level=current_depth + 1
                            )
                            items.append(file_info)
                            self.progress.update(item_path, False, file_size)
                            
                        elif os.path.isdir(item_path):
                            # 递归处理子目录
                            subdir_info = self._scan_directory(item_path, current_depth + 1)
                            if subdir_info:
                                items.append(subdir_info)
                                
                    except (OSError, PermissionError) as e:
                        self.progress.add_error(item_path, str(e))
                        continue
                
                # 将扫描到的项目添加到当前目录
                for item in items:
                    dir_info.add_child(item)
                    dir_info.size += item.size
                
                # 按大小排序
                dir_info.sort_children()
                
            except (OSError, PermissionError) as e:
                self.progress.add_error(path, str(e))
            
            return dir_info
            
        except Exception as e:
            self.progress.add_error(path, str(e))
            return None
    
    def scan_path(self, path: str) -> Optional[FileInfo]:
        """
        扫描指定路径
        
        Args:
            path: 要扫描的路径
            
        Returns:
            扫描结果FileInfo对象
        """
        self.progress.start()
        self._should_stop = False
        
        if not os.path.exists(path):
            raise ValueError(f"路径不存在: {path}")
        
        print(f"开始扫描路径: {path}")
        result = self._scan_directory(path)
        
        if result and self.show_progress:
            summary = self.progress.get_summary()
            print(f"\n扫描完成!")
            print(f"文件数: {summary['files_count']:,}")
            print(f"文件夹数: {summary['dirs_count']:,}")
            print(f"总大小: {self._format_size(summary['total_size'])}")
            print(f"用时: {summary['elapsed_time']:.2f}秒")
            if summary['errors_count'] > 0:
                print(f"错误数: {summary['errors_count']}")
        
        return result
    
    def scan_full_system(self) -> List[FileInfo]:
        """
        全盘扫描系统
        
        Returns:
            所有驱动器的扫描结果列表
        """
        drives = self.get_drives()
        results = []
        
        print(f"检测到 {len(drives)} 个驱动器: {', '.join(drives)}")
        
        for drive in drives:
            print(f"\n正在扫描驱动器: {drive}")
            try:
                result = self.scan_path(drive)
                if result:
                    results.append(result)
            except Exception as e:
                print(f"扫描驱动器 {drive} 时出错: {e}")
                self.progress.add_error(drive, str(e))
        
        # 按大小排序驱动器
        results.sort(key=lambda x: x.size, reverse=True)
        
        return results
    
    def stop_scan(self):
        """停止当前扫描"""
        self._should_stop = True
    
    @staticmethod
    def _format_size(size_bytes: int) -> str:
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


# 导出主要类
__all__ = ['FileScanner', 'FileInfo', 'ScanProgress']