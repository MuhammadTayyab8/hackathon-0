"""
File System Watcher Module

Monitors a drop folder for new files and creates action files.
This is the simplest watcher to test - just drop a file in the inbox!
"""

import shutil
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

# from .base_watcher import BaseWatcher
from base_watcher import BaseWatcher


class FileDropWatcher(BaseWatcher):
    """
    Watches a drop folder for new files.
    When a file is added, creates an action file in Needs_Action.
    """
    
    def __init__(
        self,
        vault_path: str,
        drop_folder: str = None,
        check_interval: int = 30,
        dry_run: bool = False
    ):
        """
        Initialize File Drop Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            drop_folder: Path to drop folder (defaults to vault/Inbox)
            check_interval: Seconds between checks (default: 30)
            dry_run: If True, log actions without creating files
        """
        super().__init__(vault_path, check_interval)
        
        self.drop_folder = Path(drop_folder) if drop_folder else self.inbox
        self.dry_run = dry_run
        
        # Track file hashes to detect new files
        self.known_files: Dict[str, str] = {}
        
        # Load existing files on startup
        self._scan_existing_files()
        
        self.logger.info(f'Watching folder: {self.drop_folder}')
    
    def _scan_existing_files(self):
        """Scan existing files on startup to avoid processing old files."""
        if not self.drop_folder.exists():
            return
            
        for filepath in self.drop_folder.iterdir():
            if filepath.is_file():
                file_hash = self._hash_file(filepath)
                self.known_files[str(filepath)] = file_hash
                self.logger.debug(f'Known file: {filepath.name}')
    
    def _hash_file(self, filepath: Path) -> str:
        """Calculate MD5 hash of a file."""
        hash_md5 = hashlib.md5()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def check_for_updates(self) -> List[Path]:
        """
        Check for new files in the drop folder.
        
        Returns:
            List of new file paths
        """
        if not self.drop_folder.exists():
            self.logger.warning(f'Drop folder does not exist: {self.drop_folder}')
            return []
        
        new_files = []
        
        try:
            for filepath in self.drop_folder.iterdir():
                if not filepath.is_file():
                    continue
                
                # Skip hidden files and action files
                if filepath.name.startswith('.') or filepath.suffix == '.md':
                    continue
                
                file_hash = self._hash_file(filepath)
                filepath_str = str(filepath)
                
                # Check if this is a new file
                if filepath_str not in self.known_files:
                    new_files.append(filepath)
                    self.known_files[filepath_str] = file_hash
                    self.logger.info(f'New file detected: {filepath.name}')
                elif self.known_files[filepath_str] != file_hash:
                    # File was modified
                    new_files.append(filepath)
                    self.known_files[filepath_str] = file_hash
                    self.logger.info(f'File modified: {filepath.name}')
            
            return new_files
            
        except Exception as e:
            self.logger.error(f'Error checking drop folder: {e}')
            return []
    
    def create_action_file(self, filepath: Path) -> Optional[Path]:
        """
        Create an action file for a dropped file.
        
        Args:
            filepath: Path to the dropped file
            
        Returns:
            Path to created action file, or None if failed
        """
        # Generate filename
        safe_name = filepath.name.replace(' ', '_').replace('.', '_')
        filename = self._generate_filename('FILE', safe_name)
        action_filepath = self.needs_action / filename
        
        # Get file info
        try:
            stat = filepath.stat()
            file_size = stat.st_size
            file_type = filepath.suffix.lower()
        except Exception as e:
            self.logger.error(f'Error getting file info: {e}')
            return None
        
        # Create content
        content = f'''{self._create_frontmatter(
            item_type='file_drop',
            original_name=filepath.name,
            file_type=file_type,
            size=file_size,
            priority='normal'
        )}

## File Details

- **Original Name:** {filepath.name}
- **File Type:** {file_type}
- **Size:** {self._format_size(file_size)}
- **Detected:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Description

A new file was dropped in the inbox for processing.

## File Location

- **Source:** `{filepath}`
- **Action File:** `{action_filepath}`

## Suggested Actions

- [ ] Review the file content
- [ ] Determine required action
- [ ] Process or respond as needed
- [ ] Move to archive when complete

## Notes

'''
        
        if self.dry_run:
            self.logger.info(f'[DRY RUN] Would create: {action_filepath.name}')
            return None
        
        try:
            action_filepath.write_text(content, encoding='utf-8')
            self.logger.info(f'Created action file: {action_filepath.name}')
            return action_filepath
        except Exception as e:
            self.logger.error(f'Failed to create action file: {e}')
            return None
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f'{size_bytes:.2f} {unit}'
            size_bytes /= 1024.0
        return f'{size_bytes:.2f} TB'


def main():
    """Main entry point for File Drop Watcher."""
    import argparse
    
    parser = argparse.ArgumentParser(description='File Drop Watcher for AI Employee')
    parser.add_argument('--vault', type=str, default='../vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--drop-folder', type=str, default=None,
                       help='Path to drop folder (defaults to vault/Inbox)')
    parser.add_argument('--interval', type=int, default=30,
                       help='Check interval in seconds')
    parser.add_argument('--dry-run', action='store_true',
                       help='Log actions without creating files')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault).resolve()
    
    watcher = FileDropWatcher(
        str(vault_path),
        args.drop_folder,
        args.interval,
        args.dry_run
    )
    watcher.run()


if __name__ == '__main__':
    main()
