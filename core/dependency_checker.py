"""
dependency checker for MetaVacuum external tools.
( literally just checks for exiftool, mat2, and ffmpeg installation. )
"""

import shutil
import sys
from typing import Dict, List, Tuple


class DependencyChecker:
    """checking for required external dependencies."""
    
    REQUIRED_TOOLS = {
        'exiftool': {
            'command': 'exiftool',
            'arch_package': 'perl-image-exiftool',
            'description': 'Metadata extraction and editing tool for images'
        },
        'mat2': {
            'command': 'mat2',
            'arch_package': 'mat2',
            'description': 'Metadata anonymization toolkit'
        },
        'ffmpeg': {
            'command': 'ffmpeg',
            'arch_package': 'ffmpeg',
            'description': 'Multimedia framework for video/audio processing'
        },
        'ffprobe': {
            'command': 'ffprobe',
            'arch_package': 'ffmpeg',
            'description': 'FFmpeg metadata extraction tool (included with ffmpeg)'
        }
    }
    
    def __init__(self):
        self.missing_tools: List[str] = []
        self.available_tools: Dict[str, str] = {}
    
    def check_all_dependencies(self) -> bool:
        """
        checking all required dependencies.
        
        Returns:
            bool: True if all dependencies are available, False otherwise
        """
        self.missing_tools.clear()
        self.available_tools.clear()
        
        for tool_name, tool_info in self.REQUIRED_TOOLS.items():
            command_path = shutil.which(tool_info['command'])
            if command_path:
                self.available_tools[tool_name] = command_path
            else:
                self.missing_tools.append(tool_name)
        
        return len(self.missing_tools) == 0
    
    def get_installation_instructions(self) -> str:
        """
        getting installation instructions for missing tools.
        
        Returns:
            str: Formatted installation instructions
        """
        if not self.missing_tools:
            return ""
        
        instructions = "\nYou're missing some dependencies lol, here's how to fix it:\n"
        instructions += "=" * 40 + "\n\n"
        instructions += "To install missing tools on Arch Linux, run:\n\n"
        
        for tool_name in self.missing_tools:
            tool_info = self.REQUIRED_TOOLS[tool_name]
            instructions += f"sudo pacman -S {tool_info['arch_package']}\n"
            instructions += f"  # {tool_info['description']}\n\n"
        
        instructions += "after the whole installation process, run metavacuum again.\n"
        return instructions
    
    def print_status(self) -> None:
        """printing dependency check status."""
        print("checking dependencies...")
        
        for tool_name, tool_info in self.REQUIRED_TOOLS.items():
            if tool_name in self.available_tools:
                print(f"[✓] {tool_name} found")
            else:
                print(f"[✗] {tool_name} not found")
        
        if self.missing_tools:
            print("\n" + self.get_installation_instructions())
            sys.exit(1)
        else:
            print("all dependencies found!\n")
    
    def is_tool_available(self, tool_name: str) -> bool:
        """
        checking if a specific tool is available.
        
        Args:
            tool_name: Name of the tool to check
            
        Returns:
            bool: True if tool is available, False otherwise
        """
        return tool_name in self.available_tools
    
    def get_tool_path(self, tool_name: str) -> str:
        """
        getting the full path to a tool.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            str: Full path to the tool executable
            
        Raises:
            KeyError: If tool is not available
        """
        if tool_name not in self.available_tools:
            raise KeyError(f"Tool '{tool_name}' is not available")
        return self.available_tools[tool_name]
