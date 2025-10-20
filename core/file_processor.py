"""
file type detection and routing logic.
basically just routes files to appropriate handlers based on file extensions.
"""

import os
from typing import Dict, List, Tuple
from enum import Enum


class FileType(Enum):
    """supported file types for metadata removal."""
    IMAGE = "image"
    DOCUMENT = "document"
    VIDEO = "video"
    AUDIO = "audio"
    UNSUPPORTED = "unsupported"


class FileProcessor:
    """handling file type detection and routing to appropriate handlers."""
    
    # File extension mappings based on mat2's supported formats
    EXTENSION_MAPPINGS = {
        # Images - handled by ExifTool
        FileType.IMAGE: {
            '.jpg', '.jpeg', '.jpe', '.jfif',
            '.png', '.gif', '.bmp', '.dib',
            '.tiff', '.tif', '.heic', '.svg', '.svgz',
            '.ppm', '.xpm', '.xbm', '.webp'
        },
        # Documents - handled by mat2
        FileType.DOCUMENT: {
            '.pdf', '.epub', '.odc', '.odf', '.odg', '.odi',
            '.odp', '.ods', '.odt', '.pptx', '.xlsx', '.docx',
            '.torrent', '.ncx', '.tar', '.xhtml', '.xhtm', '.xht',
            '.zip', '.css', '.html', '.htm', '.txt', '.text',
            '.conf', '.log', '.c', '.cpp', '.cc', '.cxx', '.h',
            '.hpp', '.hxx', '.py', '.js', '.java', '.xml',
            '.json', '.yaml', '.yml', '.ini', '.cfg'
        },
        # Videos - handled by FFmpeg
        FileType.VIDEO: {
            '.mp4', '.m4v', '.mpg4', '.wmv', '.avi',
            '.mov', '.mkv', '.webm', '.flv', '.m4a'
        },
        # Audio - handled by mat2 or FFmpeg
        FileType.AUDIO: {
            '.mp3', '.mp2', '.mp1', '.mpga', '.opus', '.ogg',
            '.spx', '.oga', '.aif', '.aifc', '.aiff', '.flac',
            '.wav', '.m4a', '.aac'
        }
    }
    
    def __init__(self):
        # Create reverse mapping for quick lookup
        self._extension_to_type: Dict[str, FileType] = {
            ext.lower(): file_type 
            for file_type, extensions in self.EXTENSION_MAPPINGS.items()
            for ext in extensions
        }
    
    def get_file_type(self, file_path: str) -> FileType:
        """
        determining the file type based on file extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            FileType: Detected file type or UNSUPPORTED
        """
        if not os.path.isfile(file_path):
            return FileType.UNSUPPORTED
        
        _, ext = os.path.splitext(file_path.lower())
        return self._extension_to_type.get(ext, FileType.UNSUPPORTED)
    
    def get_handler_for_file(self, file_path: str) -> str:
        """Get the appropriate handler name for a file."""
        file_type = self.get_file_type(file_path)
        
        handler_mapping = {
            FileType.IMAGE: 'exif_handler',
            FileType.DOCUMENT: 'mat2_handler',
            FileType.VIDEO: 'ffmpeg_handler',
            FileType.AUDIO: 'mat2_handler',  # mat2 handles audio better apparently lol.
            FileType.UNSUPPORTED: 'unsupported'
        }
        
        return handler_mapping[file_type]
    
    def is_supported_file(self, file_path: str) -> bool:
        """Check if a file is supported for metadata removal."""
        return self.get_file_type(file_path) != FileType.UNSUPPORTED
    
    def categorize_files(self, file_paths: List[str]) -> Dict[FileType, List[str]]:
        """Categorize a list of files by their type."""
        categorized = {file_type: [] for file_type in FileType}
        
        for file_path in file_paths:
            file_type = self.get_file_type(file_path)
            categorized[file_type].append(file_path)
        
        return categorized
    
    def get_supported_extensions(self) -> List[str]:
        """getting a list of all supported file extensions."""
        return sorted({
            ext 
            for extensions in self.EXTENSION_MAPPINGS.values() 
            for ext in extensions
        })
    
    def get_file_type_description(self, file_type: FileType) -> str:
        """and then getting a human-readable description of a file type."""
        descriptions = {
            FileType.IMAGE: "Images (ExifTool)",
            FileType.DOCUMENT: "Documents (mat2)",
            FileType.VIDEO: "Videos (FFmpeg)",
            FileType.AUDIO: "Audio (mat2)",
            FileType.UNSUPPORTED: "Unsupported files"
        }
        return descriptions[file_type]
