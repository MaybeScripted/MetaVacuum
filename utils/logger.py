"""
logger utility for MetaVacuum. duh
"""

from typing import List, Tuple, Dict, Any
from colorama import init, Fore, Style


class MetaVacuumLogger:
    """Logger for MetaVacuum with colored output and progress tracking."""
    
    # message config type thingies (color and icon)
    MESSAGE_TYPES = {
        'success': (Fore.GREEN, '[✓]'),
        'error': (Fore.RED, '[✗]'),
        'warning': (Fore.YELLOW, '[!]'),
        'info': (Fore.BLUE, '[i]')
    }
    
    def __init__(self):
        """Initialize logger with colorama."""
        init(autoreset=True)
        self.counters = {
            'processed': 0,
            'success': 0,
            'failure': 0,
            'total_files': 0
        }
    
    def _print_message(self, msg_type: str, message: str) -> None:
        """printing a formatted message with color and icon."""
        color, icon = self.MESSAGE_TYPES[msg_type]
        print(f"{color}{icon}{Style.RESET_ALL} {message}")
    
    def print_header(self, title: str) -> None:
        """print the formatted header."""
        print(f"\n{Fore.CYAN}{'=' * 50}")
        print(f"{Fore.CYAN}{title}")
        print(f"{Fore.CYAN}{'=' * 50}{Style.RESET_ALL}\n")
    
    def print_success(self, message: str) -> None:
        """success message."""
        self._print_message('success', message)
    
    def print_error(self, message: str) -> None:
        """error message."""
        self._print_message('error', message)
    
    def print_warning(self, message: str) -> None:
        """warning message."""
        self._print_message('warning', message)
    
    def print_info(self, message: str) -> None:
        """info message."""
        self._print_message('info', message)
    
    def print_progress(self, current: int, total: int, filename: str) -> None:
        """Print progress information."""
        percentage = (current / total) * 100 if total > 0 else 0
        print(f"{Fore.CYAN}[{current}/{total}]{Style.RESET_ALL} ({percentage:.1f}%) - {filename}")
    
    def _count_metadata_fields(self, metadata: Dict[str, Any]) -> int:
        """counting meaningful metadata fields (excluding file info)."""
        return len([k for k in metadata.keys() 
                   if not k.startswith('SourceFile') and not k.startswith('File:')])
    
    def print_file_result(self, file_path: str, success: bool, message: str, 
                         before_metadata: Dict[str, Any] = None, 
                         after_metadata: Dict[str, Any] = None) -> None:
        """printing the result of a single file with metadata comparison."""
        filename = file_path.split('/')[-1]
        
        if success:
            self.print_success(f"{filename} - {message}")
            
            if before_metadata and after_metadata:
                before_count = self._count_metadata_fields(before_metadata)
                after_count = self._count_metadata_fields(after_metadata)
                
                if before_count > 0:
                    print(f"    {Fore.CYAN}Before: {before_count} metadata fields{Style.RESET_ALL}")
                    print(f"    {Fore.GREEN}After:  {after_count} metadata fields{Style.RESET_ALL}")
                    
                    if after_count == 0:
                        print(f"    {Fore.GREEN}[✓] All metadata removed!{Style.RESET_ALL}")
                    else:
                        removed = before_count - after_count
                        print(f"    {Fore.YELLOW}[!] {removed} fields removed, {after_count} remaining{Style.RESET_ALL}")
                else:
                    print(f"    {Fore.BLUE}[i] No metadata found (file was already clean){Style.RESET_ALL}")
            
            self.counters['success'] += 1
        else:
            self.print_error(f"{filename} - {message}")
            self.counters['failure'] += 1
        
        self.counters['processed'] += 1
    
    def print_batch_result(self, results: List[Tuple[str, bool, str, Dict[str, Any], Dict[str, Any]]]) -> None:
        """printing results for a batch of files with metadata comparison."""
        for result in results:
            if len(result) == 5:
                file_path, success, message, before_meta, after_meta = result
                self.print_file_result(file_path, success, message, before_meta, after_meta)
            else:
                # fallback for old format (for like when the result is not a tuple of 5 items yk)
                file_path, success, message = result
                self.print_file_result(file_path, success, message)
    
    def _print_metadata_stats(self, metadata_stats: Dict[str, int]) -> None:
        """printing metadata cleaning stats."""
        print(f"\n{Fore.YELLOW}METADATA CLEANING STATS{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'─' * 25}{Style.RESET_ALL}")
        
        total_before = metadata_stats.get('total_before', 0)
        total_after = metadata_stats.get('total_after', 0)
        total_removed = total_before - total_after
        
        print(f"Total metadata fields before: {Fore.RED}{total_before}{Style.RESET_ALL}")
        print(f"Total metadata fields after:  {Fore.GREEN}{total_after}{Style.RESET_ALL}")
        print(f"Fields removed: {Fore.YELLOW}{total_removed}{Style.RESET_ALL}")
        
        if total_before > 0:
            removal_rate = (total_removed / total_before) * 100
            status_messages = {
                (0, 0): f"{Fore.GREEN}🎉 All metadata successfully removed!{Style.RESET_ALL}",
                (80, 100): f"{Fore.GREEN}[✓] Excellent metadata removal!{Style.RESET_ALL}",
                (50, 80): f"{Fore.YELLOW}[✓] Good metadata removal{Style.RESET_ALL}",
                (0, 50): f"{Fore.YELLOW}[!] Some metadata may remain{Style.RESET_ALL}"
            }
            
            for (min_rate, max_rate), message in status_messages.items():
                if min_rate <= removal_rate < max_rate or (min_rate == 0 and removal_rate == 0):
                    print(message)
                    break
    
    def print_summary(self, metadata_stats: Dict[str, int] = None) -> None:
        """printing process summary with metadata statistics."""
        print(f"\n{Fore.CYAN}{'=' * 40}")
        print(f"{Fore.CYAN}SUMMARY")
        print(f"{Fore.CYAN}{'=' * 40}{Style.RESET_ALL}")
        print(f"Total files: {self.counters['total_files']}")
        print(f"{Fore.GREEN}Success: {self.counters['success']}{Style.RESET_ALL}")
        print(f"{Fore.RED}Failed: {self.counters['failure']}{Style.RESET_ALL}")
        
        if metadata_stats:
            self._print_metadata_stats(metadata_stats)
    
    def print_file_list(self, files: List[Tuple[str, str]]) -> None:
        """printing a list of files with their types."""
        if not files:
            self.print_warning("No supported files found")
            return
        
        print(f"\nFound {len(files)} files:")
        
        # grouping files by type
        type_groups = {}
        for file_path, file_type in files:
            type_groups.setdefault(file_type, []).append(file_path)
        
        # and then printing each type group
        for file_type, file_list in type_groups.items():
            print(f"\n  - {len(file_list)} {file_type}")
            for file_path in file_list[:5]:  # basically just showing the first 5 files
                print(f"    {file_path.split('/')[-1]}")
            
            if len(file_list) > 5:
                print(f"    ... and {len(file_list) - 5} more")
    
    def print_dependency_status(self, dependencies: Dict[str, bool]) -> None:
        """printing deps check status."""
        print("Checking dependencies...")
        
        for tool_name, available in dependencies.items():
            if available:
                self.print_success(f"{tool_name} found")
            else:
                self.print_error(f"{tool_name} not found")
    
    def print_menu(self, title: str, options: List[str]) -> None:
        """printing a menu with options."""
        print(f"\n{Fore.CYAN}{title}{Style.RESET_ALL}")
        print("-" * len(title))
        
        for i, option in enumerate(options, 1):
            print(f"{i}. {option}")
        print()
    
    def get_user_input(self, prompt: str) -> str:
        """getting user input with a prompt."""
        return input(f"{Fore.YELLOW}{prompt}{Style.RESET_ALL}")
    
    def get_yes_no_input(self, prompt: str) -> bool:
        """yes/no input from the user."""
        while True:
            response = self.get_user_input(f"{prompt} (y/n): ").lower().strip()
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            else:
                self.print_warning("enter 'y' for yes or 'n' for no")
    
    def reset_counters(self) -> None:
        """resetting processing counters."""
        self.counters = {key: 0 for key in self.counters}
    
    def set_total_files(self, total: int) -> None:
        """and then setting the total number of files to process."""
        self.counters['total_files'] = total
