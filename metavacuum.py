#!/usr/bin/env python3
"""
MetaVacuum - literally just a metadata removal tool

TL;DR: just a Python automation tool for removing metadata from various file types
using ExifTool, mat2, and FFmpeg.
"""

import os
import sys
from typing import List, Tuple, Dict

from core.dependency_checker import DependencyChecker
from core.file_processor import FileProcessor, FileType
from core.exif_handler import ExifHandler
from core.mat2_handler import Mat2Handler
from core.ffmpeg_handler import FFmpegHandler
from utils.file_scanner import FileScanner
from utils.logger import MetaVacuumLogger


class MetaVacuum:
    """Main MetaVacuum application class."""
    
    def __init__(self):
        """Initialize MetaVacuum application."""
        self.logger = MetaVacuumLogger()
        self.dependency_checker = DependencyChecker()
        self.file_processor = FileProcessor()
        self.file_scanner = FileScanner()
        
        # init handlers (will be set after dependency check stuffies)
        self.exif_handler = None
        self.mat2_handler = None
        self.ffmpeg_handler = None
    
    def run(self) -> None:
        """Main application entry point."""
        self.logger.print_header("MetaVacuum - Metadata Removal Tool")
        
        # check deps (just read the code bro)
        if not self.dependency_checker.check_all_dependencies():
            self.logger.print_dependency_status({
                'exiftool': self.dependency_checker.is_tool_available('exiftool'),
                'mat2': self.dependency_checker.is_tool_available('mat2'),
                'ffmpeg': self.dependency_checker.is_tool_available('ffmpeg')
            })
            print(self.dependency_checker.get_installation_instructions())
            sys.exit(1)
        
        # init handlers with tool paths
        self.exif_handler = ExifHandler(self.dependency_checker.get_tool_path('exiftool'))
        self.mat2_handler = Mat2Handler(self.dependency_checker.get_tool_path('mat2'))
        self.ffmpeg_handler = FFmpegHandler(self.dependency_checker.get_tool_path('ffmpeg'))
        
        self.logger.print_dependency_status({
            'exiftool': True,
            'mat2': True,
            'ffmpeg': True
        })
        
        # Main application loop
        while True:
            self.show_main_menu()
    
    def show_main_menu(self) -> None:
        """Display main menu and handle user selection."""
        menu_options = [
            "Process single file",
            "Process directory", 
            "View metadata (scan only)"
        ]
        
        self.logger.print_menu("Main Menu", menu_options)
        print("Type 'exit' to quit the application\n")
        
        try:
            choice = self.logger.get_user_input("Your choice: ").strip().lower()
            
            menu_actions = {
                "1": self.process_single_file,
                "2": self.process_directory,
                "3": self.view_metadata,
                "exit": lambda: (self.logger.print_info("Cya, shutting it down."), sys.exit(0))[0]
            }
            
            if choice in menu_actions:
                menu_actions[choice]()
            else:
                self.logger.print_warning("Invalid choice bruh. select 1, 2, 3, or type 'exit' to quit.")
                
        except KeyboardInterrupt:
            self.logger.print_info("\npressed ctrl+c to quit. so we quitting.")
            sys.exit(0)
        except Exception as e:
            self.logger.print_error(f"Unexpected error: {str(e)}")
    
    def _get_file_info(self, file_path: str) -> Tuple[str, FileType] | None:
        """gettin file info and validate support."""
        if not file_path:
            self.logger.print_warning("No file path provided.")
            return None
        
        file_info = self.file_scanner.scan_single_file(file_path)
        if not file_info:
            self.logger.print_error("File not found or not supported.")
            return None
        
        return file_info
    
    def _process_single_file_with_handler(self, file_path: str, file_type: FileType, create_backup: bool) -> Tuple[bool, str, Dict[str, str], Dict[str, str]]:
        """processingg a single file using the appropriate handler."""
        handler_map = {
            FileType.IMAGE: self.exif_handler,
            FileType.DOCUMENT: self.mat2_handler,
            FileType.VIDEO: self.ffmpeg_handler,
            FileType.AUDIO: self.mat2_handler
        }
        
        handler = handler_map.get(file_type)
        if not handler:
            return False, "Unsupported file type", {}, {}
        
        return handler.remove_metadata_single(file_path, create_backup)
    
    def process_single_file(self) -> None:
        """processin a single file."""
        file_path = self.logger.get_user_input("Enter file path: ").strip()
        file_info = self._get_file_info(file_path)
        
        if not file_info:
            return
        
        file_path, file_type = file_info
        
        # showin file info
        self.logger.print_info(f"File: {os.path.basename(file_path)}")
        self.logger.print_info(f"Type: {self.file_processor.get_file_type_description(file_type)}")
        
        # asking the user if they wanna create a backup before processing
        create_backup = self.logger.get_yes_no_input("You wanna create a backup before processing?")
        
        # confirming the magical processing
        if not self.logger.get_yes_no_input("Proceed with metadata removal?"):
            self.logger.print_info("Operation cancelled.")
            return
        
        # processing file magicly using the appropriate handler
        self.logger.reset_counters()
        self.logger.set_total_files(1)
        
        success, message, before_meta, after_meta = self._process_single_file_with_handler(file_path, file_type, create_backup)
        self.logger.print_file_result(file_path, success, message, before_meta, after_meta)
        
        # calculating metadata stats for single file (so difficult to do, ugh and definitely not so easy to do Ehum.)
        before_count = len([k for k in before_meta.keys() if not k.startswith('SourceFile') and not k.startswith('File:')])
        after_count = len([k for k in after_meta.keys() if not k.startswith('SourceFile') and not k.startswith('File:')])
        
        metadata_stats = {
            'total_before': before_count,
            'total_after': after_count
        }
        self.logger.print_summary(metadata_stats)
    
    def view_metadata(self) -> None:
        """View metadata from files without removing it."""
        self.logger.print_info("View Metadata Mode - No files will be modified")
        
        view_options = [
            "View single file metadata",
            "View directory metadata",
            "Back to main menu"
        ]
        
        self.logger.print_menu("View Options", view_options)
        choice = self.logger.get_user_input("Your choice: ").strip()
        
        view_actions = {
            "1": self.view_single_file_metadata,
            "2": self.view_directory_metadata,
            "3": lambda: None
        }
        
        if choice in view_actions:
            view_actions[choice]()
        else:
            self.logger.print_warning("Invalid choice.")
    
    def view_single_file_metadata(self) -> None:
        """View metadata from a single file."""
        file_path = self.logger.get_user_input("Enter file path: ").strip()
        file_info = self._get_file_info(file_path)
        
        if not file_info:
            return
        
        file_path, file_type = file_info
        
        # file info display thing
        self.logger.print_info(f"File: {os.path.basename(file_path)}")
        self.logger.print_info(f"Type: {self.file_processor.get_file_type_description(file_type)}")
        
        # actually getting and displaying metadata
        metadata = self.get_file_metadata(file_path, file_type)
        self.display_metadata(metadata, os.path.basename(file_path))
    
    def view_directory_metadata(self) -> None:
        """viewing metadata from all files in a directory."""
        directory_path = self.logger.get_user_input("Enter directory path: ").strip()
        
        if not directory_path:
            self.logger.print_warning("No directory path provided.")
            return
        
        if not os.path.isdir(directory_path):
            self.logger.print_error("Directory not found.")
            return
        
        # asking the user if they wanna scan subdirectories
        recursive = self.logger.get_yes_no_input("Scan subdirectories?")
        
        # scanning for supported files
        self.logger.print_info("Scanning for supported files...")
        files = self.file_scanner.scan_directory(directory_path, recursive)
        
        if not files:
            self.logger.print_warning("No supported files found in directory.")
            return
        
        # showing file summary
        file_counts = self.file_scanner.get_file_counts_by_type(files)
        total_size = self.file_scanner.get_total_size(files)
        
        self.logger.print_info(f"Found {len(files)} files ({self.file_scanner.format_size(total_size)}):")
        for file_type, count in file_counts.items():
            if count > 0:
                description = self.file_processor.get_file_type_description(file_type)
                self.logger.print_info(f"  - {count} {description}")
        
        # asking the user how many files to show metadata for (limit to 50 files max)
        max_files = min(50, len(files)) # set absolute max to 50 files
        if len(files) > 10:
            show_all = self.logger.get_yes_no_input(f"Show metadata for all {len(files)} files? (y/n, or 'n' to show first 10)")
            if not show_all:
                max_files = 10
        
        # displaying metadata for selected files
        self.logger.print_info(f"Displaying metadata for first {max_files} files...")
        
        for i, (file_path, file_type) in enumerate(files[:max_files]):
            if i > 0:
                self.logger.get_user_input("Press Enter to continue...")
            
            self.logger.print_header(f"File {i+1}/{max_files}: {os.path.basename(file_path)}")
            metadata = self.get_file_metadata(file_path, file_type)
            self.display_metadata(metadata, os.path.basename(file_path))
        
        if len(files) > max_files:
            self.logger.print_info(f"... and {len(files) - max_files} more files (use 'Process directory' to clean all)")
    
    def get_file_metadata(self, file_path: str, file_type: FileType) -> Dict[str, str]:
        """getting metadata from a file using the appropriate handler."""
        handler_map = {
            FileType.IMAGE: self.exif_handler,
            FileType.DOCUMENT: self.mat2_handler,
            FileType.VIDEO: self.ffmpeg_handler,
            FileType.AUDIO: self.mat2_handler
        }
        
        handler = handler_map.get(file_type)
        return handler.get_metadata_info(file_path) if handler else {}
    
    def display_metadata(self, metadata: Dict[str, str], filename: str) -> None:
        """displaying metadata in a formatted way."""
        if not metadata:
            self.logger.print_warning(f"No metadata found in {filename}")
            return
        
        # filterin basic file info, keeping only metadata
        metadata_items = {k: v for k, v in metadata.items() 
                         if not k.startswith('SourceFile') and not k.startswith('File:')}
        
        # and then additional filtering for video files to remove technical output
        filtered_items = {}
        for key, value in metadata_items.items():
            value_str = str(value)
            # skipping "le technical" FFmpeg output lines
            if any(skip in value_str.lower() for skip in [
                'out#', 'video:', 'audio:', 'subtitle:', 'frame=', 'size=', 'time=',
                'stream mapping', 'global headers', 'muxing overhead'
            ]):
                continue
            # skipping very long technical values
            if len(value_str) > 200:
                continue
            filtered_items[key] = value_str
        
        if not filtered_items:
            self.logger.print_warning(f"No meaningful metadata found in {filename}")
            return
        
        self.logger.print_info(f"Metadata found in {filename} ({len(filtered_items)} fields):")
        
        # importing good old colorama colors for direct use
        from colorama import Fore, Style
        print(f"{Fore.CYAN}{'─' * 50}{Style.RESET_ALL}")
        
        for key, value in sorted(filtered_items.items()):
            # truncate the stupid very long values
            display_value = str(value)
            if len(display_value) > 80:
                display_value = display_value[:77] + "..."
            
            print(f"{Fore.YELLOW}{key:<25}{Style.RESET_ALL}: {display_value}")
        
        print(f"{Fore.CYAN}{'─' * 50}{Style.RESET_ALL}")
    
    def _scan_directory(self, directory_path: str) -> List[Tuple[str, FileType]] | None:
        """scanning directory for supported files."""
        if not directory_path:
            self.logger.print_warning("No directory path provided.")
            return None
        
        if not os.path.isdir(directory_path):
            self.logger.print_error("Directory not found. double check the path bruh.")
            return None
        
        recursive = self.logger.get_yes_no_input("Scan subdirectories?")
        
        self.logger.print_info("Scanning for supported files...")
        files = self.file_scanner.scan_directory(directory_path, recursive)
        
        if not files:
            self.logger.print_warning("No supported files found in directory.")
            return None
        
        return files
    
    def _show_file_summary(self, files: List[Tuple[str, FileType]]) -> None:
        """showing summary of files found."""
        file_counts = self.file_scanner.get_file_counts_by_type(files)
        total_size = self.file_scanner.get_total_size(files)
        
        self.logger.print_info(f"Found {len(files)} files ({self.file_scanner.format_size(total_size)}):")
        for file_type, count in file_counts.items():
            if count > 0:
                description = self.file_processor.get_file_type_description(file_type)
                self.logger.print_info(f"  - {count} {description}")
    
    def process_directory(self) -> None:
        """processing a directory."""
        directory_path = self.logger.get_user_input("Enter directory path: ").strip()
        files = self._scan_directory(directory_path)
        
        if not files:
            return
        
        self._show_file_summary(files)
        
        # ask the user if they wanna create a backup before processing
        create_backup = self.logger.get_yes_no_input("Create backups before processing?")
        
        # confirming the magical processing
        if not self.logger.get_yes_no_input("Proceed with metadata removal?"):
            self.logger.print_info("Operation cancelled.")
            return
        
        # processing the files
        self.logger.reset_counters()
        self.logger.set_total_files(len(files))
        self.process_files(files, create_backup)
    
    def _collect_metadata_stats(self, results: List[Tuple[str, bool, str, Dict[str, str], Dict[str, str]]]) -> Tuple[int, int]:
        """collecting metadata statistics from batch results."""
        total_before = 0
        total_after = 0
        
        for result in results:
            if len(result) == 5:
                _, _, _, before_meta, after_meta = result
                before_count = len([k for k in before_meta.keys() if not k.startswith('SourceFile') and not k.startswith('File:')])
                after_count = len([k for k in after_meta.keys() if not k.startswith('SourceFile') and not k.startswith('File:')])
                total_before += before_count
                total_after += after_count
        
        return total_before, total_after
    
    def _process_files_by_type(self, files_by_type: Dict[FileType, List[str]], create_backup: bool) -> Tuple[int, int]:
        """processing files grouped by type and returnin metadata statistics."""
        total_before = 0
        total_after = 0
        
        handler_map = {
            FileType.IMAGE: (self.exif_handler, "images with ExifTool"),
            FileType.DOCUMENT: (self.mat2_handler, "documents with mat2"),
            FileType.VIDEO: (self.ffmpeg_handler, "videos with FFmpeg"),
            FileType.AUDIO: (self.mat2_handler, "audio files with mat2")
        }
        
        for file_type, file_list in files_by_type.items():
            if file_list:
                handler, description = handler_map[file_type]
                self.logger.print_info(f"Processing {len(file_list)} {description}...")
                results = handler.remove_metadata_batch(file_list, create_backup)
                self.logger.print_batch_result(results)
                
                before, after = self._collect_metadata_stats(results)
                total_before += before
                total_after += after
        
        return total_before, total_after
    
    def process_files(self, files: List[Tuple[str, FileType]], create_backup: bool) -> None:
        """processing a list of files."""
        self.logger.print_info("Processing files...")
        
        # grouping files by type for batch processing
        files_by_type = self.file_processor.categorize_files([file_path for file_path, _ in files])
        
        # processin files by type
        total_before, total_after = self._process_files_by_type(files_by_type, create_backup)
        
        # showing summary with metadata statistics
        metadata_stats = {
            'total_before': total_before,
            'total_after': total_after
        }
        self.logger.print_summary(metadata_stats)


def main() -> None:
    """main entry point lol"""
    try:
        app = MetaVacuum()
        app.run()
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
