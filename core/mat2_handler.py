"""
mat2 handler for removing metadata from documents and audio files.
"""

import os
from typing import Dict, List, Tuple
from .base_handler import BaseHandler


class Mat2Handler(BaseHandler):
    """handling metadata removal from documents and audio using mat2."""
    
    def _build_remove_command(self, file_path: str, create_backup: bool) -> List[str]:
        """building mat2 command to remove metadata."""
        cmd = [self.tool_path]
        if not create_backup:
            cmd.append("--inplace")
        cmd.append(file_path)
        return cmd
    
    def _build_metadata_command(self, file_path: str) -> List[str]:
        """building mat2 command to get metadata."""
        return [self.tool_path, "--show", file_path]
    
    def _parse_metadata_output(self, output: str) -> Dict[str, str]:
        """parsing mat2 output to extract metadata."""
        metadata = {}
        if output.strip():
            for line in output.strip().split('\n'):
                if ':' in line and not line.startswith('File:'):
                    key, value = line.split(':', 1)
                    metadata[key.strip()] = value.strip()
        return metadata
    
    def remove_metadata_single(self, file_path: str, create_backup: bool = False) -> Tuple[bool, str, Dict[str, str], Dict[str, str]]:
        """removing metadata from a single file with mat2-specific logic."""
        if not os.path.isfile(file_path):
            return False, f"File not found: {file_path}", {}, {}
        
        before_metadata = self.get_metadata_info(file_path)
        
        if create_backup:
            backup_path = file_path + ".backup"
            try:
                import shutil
                shutil.copy2(file_path, backup_path)
            except Exception as e:
                return False, f"Failed to create backup: {str(e)}", before_metadata, {}
        
        cmd = self._build_remove_command(file_path, create_backup)
        success, stdout, stderr = self._run_command(cmd, timeout=60)
        
        if success:
            after_metadata = self.get_metadata_info(file_path)
            if "No metadata found" in stdout:
                return True, "No metadata found (file was already clean)", before_metadata, after_metadata
            else:
                return True, "Metadata removed successfully", before_metadata, after_metadata
        else:
            error_msg = stderr.strip() or stdout.strip() or "Unknown error"
            return False, f"mat2 error: {error_msg}", before_metadata, {}
    
    def remove_metadata_directory(self, directory_path: str, create_backup: bool = False, recursive: bool = True) -> Tuple[bool, str]:
        """removing metadata from all supported files in a directory."""
        if not os.path.isdir(directory_path):
            return False, f"Directory not found: {directory_path}"
        
        cmd = [self.tool_path]
        if not create_backup:
            cmd.append("--inplace")
        if recursive:
            cmd.append("--recursive")
        cmd.append(directory_path)
        
        success, stdout, stderr = self._run_command(cmd, timeout=600)
        
        if success:
            output_lines = stdout.strip().split('\n')
            processed_files = [line for line in output_lines if 'Cleaned' in line or 'No metadata found' in line]
            return True, f"Processed {len(processed_files)} files successfully"
        else:
            error_msg = stderr.strip() or "Unknown error"
            return False, f"mat2 error: {error_msg}"
    
    def get_supported_files(self, directory_path: str) -> List[str]:
        """getting the list of supported files that mat2 can process in a directory."""
        if not os.path.isdir(directory_path):
            return []
        
        cmd = [self.tool_path, "--list", directory_path]
        success, stdout, stderr = self._run_command(cmd, timeout=30)
        
        if success:
            files = []
            for line in stdout.strip().split('\n'):
                if line.strip() and not line.startswith('Supported'):
                    files.append(line.strip())
            return files
        return []
