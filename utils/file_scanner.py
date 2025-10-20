"""
file scanner for recursively finding supported files in directories.
"""

import os
from typing import List, Tuple, Dict
from core.file_processor import FileProcessor, FileType


class FileScanner:
    """scanning directories for files that can be processed by MetaVacuum."""
    
    def __init__(self):
        """initializing file scanner with file processor."""
        self.file_processor = FileProcessor()
    
    def scan_directory(self, directory_path: str, recursive: bool = True) -> List[Tuple[str, FileType]]:
        """
        scanning a directory for supported files.
        
        Args:
            directory_path: Path to the directory to scan
            recursive: whether to scan subdirectories
            
        Returns:
            List[Tuple[str, FileType]]: list of (file_path, file_type) tuples
        """
        if not os.path.isdir(directory_path):
            return []
        
        supported_files = []
        
        try:
            if recursive:
                # walkin through all subdirectories
                for root, dirs, files in os.walk(directory_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        if self.file_processor.is_supported_file(file_path):
                            file_type = self.file_processor.get_file_type(file_path)
                            supported_files.append((file_path, file_type))
            else:
                # only scanning the specified directory
                for file in os.listdir(directory_path):
                    file_path = os.path.join(directory_path, file)
                    if os.path.isfile(file_path) and self.file_processor.is_supported_file(file_path):
                        file_type = self.file_processor.get_file_type(file_path)
                        supported_files.append((file_path, file_type))
        
        except PermissionError:
            # handling permission errors gracefully
            pass
        except Exception:
            # handling other errors gracefully
            pass
        
        return supported_files
    
    def scan_single_file(self, file_path: str) -> Tuple[str, FileType] | None:
        """
        checking if a single file is supported.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Tuple[str, FileType] | None: (file_path, file_type) if supported, None otherwise
        """
        if not os.path.isfile(file_path):
            return None
        
        if self.file_processor.is_supported_file(file_path):
            file_type = self.file_processor.get_file_type(file_path)
            return (file_path, file_type)
        
        return None
    
    def get_file_counts_by_type(self, files: List[Tuple[str, FileType]]) -> Dict[FileType, int]:
        """getting count of files by type."""
        counts = {file_type: 0 for file_type in FileType}
        
        for _, file_type in files:
            counts[file_type] += 1
        
        return counts
    
    def filter_files_by_type(self, files: List[Tuple[str, FileType]], file_type: FileType) -> List[str]:
        """filtering files by type."""
        return [file_path for file_path, ftype in files if ftype == file_type]
    
    def get_file_size(self, file_path: str) -> int:
        """get the file size in bytes."""
        try:
            return os.path.getsize(file_path)
        except (OSError, FileNotFoundError):
            return 0
    
    def get_total_size(self, files: List[Tuple[str, FileType]]) -> int:
        """getting total size of all files in bytes."""
        return sum(self.get_file_size(file_path) for file_path, _ in files)
    
    def format_size(self, size_bytes: int) -> str:
        """format file size in readable format."""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"
