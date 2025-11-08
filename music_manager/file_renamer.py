"""
File Renamer Module
Renames audio files based on metadata patterns.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple


class FileRenamer:
    """Handles renaming audio files based on metadata."""

    # Common naming patterns
    PATTERNS = {
        'artist_title': '{artist} - {title}',
        'title_artist': '{title} - {artist}',
        'track_title': '{track} - {title}',
        'artist_album_title': '{artist} - {album} - {title}',
        'track_artist_title': '{track} - {artist} - {title}',
        'album_track_title': '{album} - {track} - {title}',
    }

    def __init__(self, dry_run: bool = True):
        """
        Initialize FileRenamer.

        Args:
            dry_run: If True, simulate renaming without actual file changes
        """
        self.dry_run = dry_run
        self.rename_log = []

    def rename_file(self, metadata: Dict, pattern: str,
                   organize_by_artist: bool = False) -> Optional[Tuple[str, str]]:
        """
        Rename a single file based on pattern.

        Args:
            metadata: Song metadata dictionary
            pattern: Naming pattern (can use {artist}, {title}, {album}, {track})
            organize_by_artist: If True, organize into Artist/Album/ folder structure

        Returns:
            Tuple of (old_path, new_path) or None if renaming fails
        """
        old_path = metadata.get('file_path')
        if not old_path or not os.path.exists(old_path):
            return None

        # Extract file extension
        file_ext = Path(old_path).suffix

        # Prepare metadata values
        values = {
            'artist': self._sanitize(metadata.get('artist', 'Unknown')),
            'title': self._sanitize(metadata.get('title', 'Unknown')),
            'album': self._sanitize(metadata.get('album', 'Unknown')),
            'genre': self._sanitize(metadata.get('genre', 'Unknown')),
            'track': self._sanitize(metadata.get('track', '00')),
            'date': self._sanitize(metadata.get('date', '0000')),
        }

        # Format filename using pattern
        try:
            new_filename = pattern.format(**values) + file_ext
        except KeyError as e:
            print(f"Invalid pattern: missing key {e}")
            return None

        # Determine new directory
        old_dir = os.path.dirname(old_path)

        if organize_by_artist:
            # Create Artist/Album directory structure
            artist_dir = os.path.join(old_dir, values['artist'])
            album_dir = os.path.join(artist_dir, values['album'])
            new_dir = album_dir
        else:
            new_dir = old_dir

        new_path = os.path.join(new_dir, new_filename)

        # Avoid overwriting existing files
        if os.path.exists(new_path) and old_path != new_path:
            # Add number suffix
            base, ext = os.path.splitext(new_path)
            counter = 1
            while os.path.exists(new_path):
                new_path = f"{base}_{counter}{ext}"
                counter += 1

        # Perform rename
        if not self.dry_run:
            try:
                # Create directory if it doesn't exist
                os.makedirs(new_dir, exist_ok=True)

                # Rename file
                os.rename(old_path, new_path)
                self.rename_log.append({
                    'old': old_path,
                    'new': new_path,
                    'status': 'success'
                })
            except Exception as e:
                print(f"Error renaming {old_path}: {e}")
                self.rename_log.append({
                    'old': old_path,
                    'new': new_path,
                    'status': 'failed',
                    'error': str(e)
                })
                return None
        else:
            self.rename_log.append({
                'old': old_path,
                'new': new_path,
                'status': 'dry_run'
            })

        return (old_path, new_path)

    def rename_batch(self, metadata_list: List[Dict], pattern: str,
                    organize_by_artist: bool = False) -> List[Tuple[str, str]]:
        """
        Rename multiple files based on pattern.

        Args:
            metadata_list: List of song metadata
            pattern: Naming pattern
            organize_by_artist: If True, organize into folder structure

        Returns:
            List of (old_path, new_path) tuples
        """
        results = []

        for metadata in metadata_list:
            result = self.rename_file(metadata, pattern, organize_by_artist)
            if result:
                results.append(result)

        return results

    def preview_rename(self, metadata_list: List[Dict], pattern: str,
                      organize_by_artist: bool = False) -> List[Dict]:
        """
        Preview what renaming would do without actually renaming.

        Args:
            metadata_list: List of song metadata
            pattern: Naming pattern
            organize_by_artist: If True, organize into folder structure

        Returns:
            List of preview dictionaries
        """
        # Temporarily set dry_run to True
        original_dry_run = self.dry_run
        self.dry_run = True

        previews = []
        for metadata in metadata_list:
            result = self.rename_file(metadata, pattern, organize_by_artist)
            if result:
                old_path, new_path = result
                previews.append({
                    'old_path': old_path,
                    'new_path': new_path,
                    'old_filename': os.path.basename(old_path),
                    'new_filename': os.path.basename(new_path),
                    'changed': old_path != new_path
                })

        # Restore original dry_run setting
        self.dry_run = original_dry_run

        return previews

    def organize_by_structure(self, metadata_list: List[Dict],
                             structure: str = 'artist/album') -> List[Tuple[str, str]]:
        """
        Organize files into directory structure.

        Args:
            metadata_list: List of song metadata
            structure: Directory structure pattern (e.g., 'artist/album', 'genre/artist')

        Returns:
            List of (old_path, new_path) tuples
        """
        results = []

        for metadata in metadata_list:
            old_path = metadata.get('file_path')
            if not old_path or not os.path.exists(old_path):
                continue

            # Get base directory
            base_dir = os.path.dirname(old_path)
            filename = os.path.basename(old_path)

            # Build new directory structure
            parts = structure.split('/')
            path_parts = [base_dir]

            for part in parts:
                value = metadata.get(part, 'Unknown')
                sanitized = self._sanitize(value)
                path_parts.append(sanitized)

            new_dir = os.path.join(*path_parts)
            new_path = os.path.join(new_dir, filename)

            # Perform move
            if not self.dry_run and old_path != new_path:
                try:
                    os.makedirs(new_dir, exist_ok=True)
                    os.rename(old_path, new_path)
                    results.append((old_path, new_path))
                except Exception as e:
                    print(f"Error organizing {old_path}: {e}")
            else:
                results.append((old_path, new_path))

        return results

    def fix_common_issues(self, metadata_list: List[Dict]) -> List[Tuple[str, str]]:
        """
        Fix common filename issues (spaces, special characters, etc.).

        Args:
            metadata_list: List of song metadata

        Returns:
            List of (old_path, new_path) tuples
        """
        results = []

        for metadata in metadata_list:
            old_path = metadata.get('file_path')
            if not old_path or not os.path.exists(old_path):
                continue

            old_dir = os.path.dirname(old_path)
            old_filename = os.path.basename(old_path)

            # Fix filename issues
            new_filename = old_filename
            new_filename = re.sub(r'\s+', ' ', new_filename)  # Multiple spaces to single
            new_filename = re.sub(r'[<>:"|?*]', '', new_filename)  # Remove invalid chars
            new_filename = new_filename.strip()

            if new_filename != old_filename:
                new_path = os.path.join(old_dir, new_filename)

                if not self.dry_run:
                    try:
                        os.rename(old_path, new_path)
                        results.append((old_path, new_path))
                    except Exception as e:
                        print(f"Error fixing {old_path}: {e}")
                else:
                    results.append((old_path, new_path))

        return results

    @staticmethod
    def _sanitize(value: str) -> str:
        """
        Sanitize a string to be filesystem-safe.

        Args:
            value: String to sanitize

        Returns:
            Sanitized string
        """
        if not value or value == 'Unknown':
            return 'Unknown'

        # Remove or replace invalid filesystem characters
        sanitized = re.sub(r'[<>:"|?*\\]', '', value)
        sanitized = re.sub(r'/', '-', sanitized)  # Replace / with -
        sanitized = re.sub(r'\s+', ' ', sanitized)  # Multiple spaces to single
        sanitized = sanitized.strip('. ')  # Remove leading/trailing dots and spaces

        # Ensure not empty
        return sanitized if sanitized else 'Unknown'

    def get_rename_summary(self) -> Dict:
        """Get summary of rename operations."""
        total = len(self.rename_log)
        success = len([r for r in self.rename_log if r['status'] == 'success'])
        failed = len([r for r in self.rename_log if r['status'] == 'failed'])
        dry_run = len([r for r in self.rename_log if r['status'] == 'dry_run'])

        return {
            'total': total,
            'success': success,
            'failed': failed,
            'dry_run': dry_run,
            'log': self.rename_log
        }
