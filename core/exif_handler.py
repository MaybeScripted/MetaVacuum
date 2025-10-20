"""
ExifTool handler for removing metadata from image files.
"""

import os
import json
from typing import Dict, List, Tuple
from .base_handler import BaseHandler


class ExifHandler(BaseHandler):
    """handling metadata removal from images using ExifTool."""
    
    def _build_remove_command(self, file_path: str, create_backup: bool) -> List[str]:
        """building ExifTool command to remove metadata."""
        cmd = [self.tool_path, "-all:all="]
        if not create_backup:
            cmd.append("-overwrite_original")
        cmd.append(file_path)
        return cmd
    
    def _build_metadata_command(self, file_path: str) -> List[str]:
        """building ExifTool command to get metadata."""
        return [self.tool_path, "-json", file_path]
    
    def _parse_metadata_output(self, output: str) -> Dict[str, str]:
        """parsing ExifTool JSON output to extract metadata."""
        try:
            data = json.loads(output)
            if data and len(data) > 0:
                return data[0]
        except (json.JSONDecodeError, IndexError):
            pass
        return {}
    
    def remove_metadata_directory(self, directory_path: str, create_backup: bool = False, recursive: bool = True) -> Tuple[bool, str]:
        """removing metadata from all images in a directory."""
        if not os.path.isdir(directory_path):
            return False, f"Directory not found: {directory_path}"
        
        cmd = [self.tool_path, "-all:all="]
        if recursive:
            cmd.append("-r")
        if not create_backup:
            cmd.append("-overwrite_original")
        cmd.append(directory_path)
        
        success, stdout, stderr = self._run_command(cmd, timeout=300)
        
        if success:
            output_lines = stdout.strip().split('\n')
            processed_count = len([line for line in output_lines if 'image files' in line])
            return True, f"Processed {processed_count} files successfully"
        else:
            error_msg = stderr.strip() or "Unknown error"
            return False, f"ExifTool error: {error_msg}"
