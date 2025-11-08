"""
Metadata Reader Module
Reads and extracts metadata from audio files using mutagen.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from mutagen import File as MutagenFile
from mutagen.id3 import ID3
from mutagen.mp3 import MP3
import hashlib


class MetadataReader:
    """Handles reading and extracting metadata from audio files."""

    SUPPORTED_FORMATS = ['.mp3', '.flac', '.m4a', '.ogg', '.wav']

    def __init__(self):
        self.cache = {}

    def read_file(self, file_path: str) -> Optional[Dict]:
        """
        Read metadata from a single audio file.

        Args:
            file_path: Path to the audio file

        Returns:
            Dictionary containing metadata or None if reading fails
        """
        try:
            audio = MutagenFile(file_path, easy=True)
            if audio is None:
                return None

            # Get basic metadata
            metadata = {
                'file_path': file_path,
                'file_name': os.path.basename(file_path),
                'file_size': os.path.getsize(file_path),
                'title': self._get_tag(audio, 'title'),
                'artist': self._get_tag(audio, 'artist'),
                'album': self._get_tag(audio, 'album'),
                'genre': self._get_tag(audio, 'genre'),
                'date': self._get_tag(audio, 'date'),
                'duration': getattr(audio.info, 'length', 0),
                'bitrate': getattr(audio.info, 'bitrate', 0),
            }

            # Add file hash for duplicate detection
            metadata['file_hash'] = self._calculate_file_hash(file_path)

            return metadata

        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return None

    def scan_directory(self, directory: str, recursive: bool = True) -> List[Dict]:
        """
        Scan a directory for audio files and extract metadata.

        Args:
            directory: Directory path to scan
            recursive: Whether to scan subdirectories

        Returns:
            List of metadata dictionaries
        """
        audio_files = []
        path = Path(directory)

        if not path.exists():
            raise ValueError(f"Directory not found: {directory}")

        # Find all audio files
        pattern = '**/*' if recursive else '*'
        for ext in self.SUPPORTED_FORMATS:
            for file_path in path.glob(f"{pattern}{ext}"):
                if file_path.is_file():
                    metadata = self.read_file(str(file_path))
                    if metadata:
                        audio_files.append(metadata)

        return audio_files

    def _get_tag(self, audio, tag_name: str) -> str:
        """Extract tag value, handling both list and string formats."""
        try:
            value = audio.get(tag_name, ['Unknown'])
            if isinstance(value, list):
                return value[0] if value else 'Unknown'
            return str(value) if value else 'Unknown'
        except:
            return 'Unknown'

    def _calculate_file_hash(self, file_path: str, chunk_size: int = 8192) -> str:
        """Calculate MD5 hash of file for duplicate detection."""
        md5 = hashlib.md5()
        try:
            with open(file_path, 'rb') as f:
                while chunk := f.read(chunk_size):
                    md5.update(chunk)
            return md5.hexdigest()
        except:
            return ""

    def get_metadata_summary(self, metadata_list: List[Dict]) -> Dict:
        """Generate summary statistics from metadata list."""
        if not metadata_list:
            return {}

        total_duration = sum(m.get('duration', 0) for m in metadata_list)
        total_size = sum(m.get('file_size', 0) for m in metadata_list)

        genres = {}
        artists = {}
        albums = {}

        for meta in metadata_list:
            genre = meta.get('genre', 'Unknown')
            artist = meta.get('artist', 'Unknown')
            album = meta.get('album', 'Unknown')

            genres[genre] = genres.get(genre, 0) + 1
            artists[artist] = artists.get(artist, 0) + 1
            albums[album] = albums.get(album, 0) + 1

        return {
            'total_files': len(metadata_list),
            'total_duration_seconds': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'unique_genres': len(genres),
            'unique_artists': len(artists),
            'unique_albums': len(albums),
            'top_genres': sorted(genres.items(), key=lambda x: x[1], reverse=True)[:10],
            'top_artists': sorted(artists.items(), key=lambda x: x[1], reverse=True)[:10],
        }

    @staticmethod
    def _format_duration(seconds: float) -> str:
        """Format duration in seconds to HH:MM:SS format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"
