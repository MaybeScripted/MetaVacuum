"""
base handler class for metadata removal tools.
just provides common functionality for ExifTool, mat2, and FFmpeg handlers.
"""

import os
import subprocess
import shutil
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Any


class BaseHandler(ABC):
    """base class for metadata removal handlers."""
    
    def __init__(self, tool_path: str):
        """
        initializing the base handler.
        
        Args:
            tool_path: Path to the tool executable
        """
        self.tool_path = tool_path
    
    @abstractmethod
    def _build_remove_command(self, file_path: str, create_backup: bool) -> List[str]:
        """building the command to remove metadata from a file."""
        pass
    
    @abstractmethod
    def _build_metadata_command(self, file_path: str) -> List[str]:
        """building the command to get metadata from a file."""
        pass
    
    @abstractmethod
    def _parse_metadata_output(self, output: str) -> Dict[str, str]:
        """parsing tool output to extract metadata."""
        pass
    
    def _run_command(self, cmd: List[str], timeout: int = 30) -> Tuple[bool, str, str]:
        """
        running a command and returning success status and output.
        
        Args:
            cmd: Command to run
            timeout: Timeout in seconds
            
        Returns:
            Tuple[bool, str, str]: (success, stdout, stderr)
        """
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Operation timed out"
        except FileNotFoundError:
            return False, "", f"{self.tool_path} not found"
        except Exception as e:
            return False, "", f"Unexpected error: {str(e)}"
    
    def remove_metadata_single(self, file_path: str, create_backup: bool = False) -> Tuple[bool, str, Dict[str, str], Dict[str, str]]:
        """
        removing metadata from a single file.
        
        Args:
            file_path: Path to the file
            create_backup: Whether to create a backup file
            
        Returns:
            Tuple[bool, str, dict, dict]: (success, message, before_metadata, after_metadata)
        """
        if not os.path.isfile(file_path):
            return False, f"File not found: {file_path}", {}, {}
        
        # getting metadata before processing
        before_metadata = self.get_metadata_info(file_path)
        
        # and if the user wants a backup, create one.
        if create_backup:
            backup_path = file_path + ".backup"
            try:
                shutil.copy2(file_path, backup_path)
            except Exception as e:
                return False, f"Failed to create backup: {str(e)}", before_metadata, {}
        
        # building and running the removal command
        cmd = self._build_remove_command(file_path, create_backup)
        success, stdout, stderr = self._run_command(cmd)
        
        if success:
            # getting the metadata after processing
            after_metadata = self.get_metadata_info(file_path)
            return True, "Metadata removed successfully", before_metadata, after_metadata
        else:
            error_msg = stderr.strip() or stdout.strip() or "Unknown error"
            return False, f"Tool error: {error_msg}", before_metadata, {}
    
    def remove_metadata_batch(self, file_paths: List[str], create_backup: bool = False) -> List[Tuple[str, bool, str, Dict[str, str], Dict[str, str]]]:
        """
        removing metadata from multiple files.
        
        Args:
            file_paths: List of file paths
            create_backup: Whether to create backup files for each file
            
        Returns:
            List of (file_path, success, message, before_metadata, after_metadata) tuples
        """
        results = []
        for file_path in file_paths:
            success, message, before_meta, after_meta = self.remove_metadata_single(file_path, create_backup)
            results.append((file_path, success, message, before_meta, after_meta))
        return results
    
    def get_metadata_info(self, file_path: str) -> Dict[str, str]:
        """
        getting metadata information from a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dict[str, str]: Metadata key-value pairs
        """
        if not os.path.isfile(file_path):
            return {}
        
        cmd = self._build_metadata_command(file_path)
        success, stdout, stderr = self._run_command(cmd)
        
        if success:
            return self._parse_metadata_output(stdout)
        return {}
    
    def has_metadata(self, file_path: str) -> bool:
        """
        checking if a file has metadata.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if file has metadata, False otherwise
        """
        metadata = self.get_metadata_info(file_path)
        # filtering out basic file info, keeping only the metadata
        metadata_keys = [k for k in metadata.keys() 
                        if not k.startswith('SourceFile') and not k.startswith('File:')]
        return len(metadata_keys) > 0
