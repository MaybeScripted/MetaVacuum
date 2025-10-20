"""
FFmpeg handler for removing metadata from video and audio files.
"""

import json
import os
import tempfile
import shutil
from typing import Dict, List, Tuple
from .base_handler import BaseHandler


class FFmpegHandler(BaseHandler):
    """Handles metadata removal from videos and audio using FFmpeg."""
    
    def _build_remove_command(self, file_path: str, create_backup: bool) -> List[str]:
        """Build FFmpeg command to remove metadata."""
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, f"metavacuum_temp_{os.path.basename(file_path)}")
        
        # i stole this from the internet lol
        cmd = [
            self.tool_path,
            "-i", file_path,                    # Input file
            "-map_metadata", "-1",              # removing all metadata
            "-c:v", "copy",                     # copying video stream without re-encoding
            "-c:a", "copy",                     # copying audio stream without re-encoding
            "-y",                               # overwriting output file
            temp_file                           # output file
        ]
        return cmd
    
    def _build_metadata_command(self, file_path: str) -> List[str]:
        """building FFprobe command to get metadata."""
        return [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            file_path
        ]
    
    def _parse_metadata_output(self, output: str) -> Dict[str, str]:
        """parsing FFprobe JSON output to extract metadata."""
        try:
            data = json.loads(output)
            metadata = {}
            
            # extracting format metadata
            if 'format' in data and 'tags' in data['format']:
                for key, value in data['format']['tags'].items():
                    metadata[key] = str(value)
            
            # extracting stream metadata
            if 'streams' in data:
                for stream in data['streams']:
                    if 'tags' in stream:
                        for key, value in stream['tags'].items():
                            metadata[f"stream_{key}"] = str(value)
            
            return metadata
        except (json.JSONDecodeError, KeyError):
            return {}
    
    def remove_metadata_single(self, file_path: str, create_backup: bool = False) -> Tuple[bool, str, Dict[str, str], Dict[str, str]]:
        """removing metadata from a single video/audio file with FFmpeg-specific logic."""
        if not os.path.isfile(file_path):
            return False, f"File not found: {file_path}", {}, {}
        
        before_metadata = self.get_metadata_info(file_path)
        
        if create_backup:
            backup_path = file_path + ".backup"
            try:
                shutil.copy2(file_path, backup_path)
            except Exception as e:
                return False, f"Failed to create backup: {str(e)}", before_metadata, {}
        
        # creating temporary output file because FFmpeg is dumb and doesnt support in-place editing
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, f"metavacuum_temp_{os.path.basename(file_path)}")
        
        try:
            cmd = self._build_remove_command(file_path, create_backup)
            success, stdout, stderr = self._run_command(cmd, timeout=300)
            
            if success:
                # replacing original file with cleaned version
                shutil.move(temp_file, file_path)
                after_metadata = self.get_metadata_info(file_path)
                return True, "Metadata removed successfully", before_metadata, after_metadata
            else:
                # cleaning up temp file on failure
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                error_msg = stderr.strip() or "Unknown error"
                return False, f"FFmpeg error: {error_msg}", before_metadata, {}
                
        except Exception as e:
            # cleaning up temp file on error
            if os.path.exists(temp_file):
                os.remove(temp_file)
            return False, f"Unexpected error: {str(e)}", before_metadata, {}
    
    def get_file_info(self, file_path: str) -> Dict[str, str]:
        """getting basic file information (duration, codec, etc.)."""
        if not os.path.isfile(file_path):
            return {}
        
        cmd = [self.tool_path, "-i", file_path, "-f", "null", "-"]
        success, stdout, stderr = self._run_command(cmd, timeout=30)
        
        if success or "Stream mapping:" in stderr:
            info = {}
            lines = stderr.split('\n')
            
            for line in lines:
                if 'Duration:' in line:
                    info['duration'] = line.split('Duration:')[1].split(',')[0].strip()
                elif 'Stream #0:' in line and 'Video:' in line:
                    info['video_codec'] = line.split('Video:')[1].split()[0]
                elif 'Stream #0:' in line and 'Audio:' in line:
                    info['audio_codec'] = line.split('Audio:')[1].split()[0]
            
            return info
        return {}
