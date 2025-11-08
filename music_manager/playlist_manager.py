"""
Playlist Manager Module
Creates and manages playlists based on various criteria.
"""

import os
from pathlib import Path
from typing import List, Dict
from datetime import datetime


class PlaylistManager:
    """Manages playlist creation and organization."""

    # Mood mapping based on genre (can be customized)
    MOOD_MAPPING = {
        'energetic': ['rock', 'metal', 'punk', 'electronic', 'dance', 'edm', 'techno'],
        'calm': ['classical', 'ambient', 'jazz', 'acoustic', 'new age', 'meditation'],
        'happy': ['pop', 'disco', 'funk', 'soul', 'reggae'],
        'melancholic': ['blues', 'folk', 'indie', 'alternative'],
        'party': ['hip hop', 'rap', 'dance', 'house', 'latin']
    }

    def __init__(self, output_dir: str = "playlists"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def create_by_genre(self, metadata_list: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Sort songs into playlists by genre.

        Args:
            metadata_list: List of song metadata dictionaries

        Returns:
            Dictionary mapping genre names to song lists
        """
        playlists = {}

        for song in metadata_list:
            genre = song.get('genre', 'Unknown').lower()
            if genre not in playlists:
                playlists[genre] = []
            playlists[genre].append(song)

        return playlists

    def create_by_mood(self, metadata_list: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Sort songs into playlists by mood (derived from genre).

        Args:
            metadata_list: List of song metadata dictionaries

        Returns:
            Dictionary mapping mood names to song lists
        """
        playlists = {mood: [] for mood in self.MOOD_MAPPING.keys()}
        playlists['other'] = []

        for song in metadata_list:
            genre = song.get('genre', 'unknown').lower()
            mood_found = False

            for mood, genres in self.MOOD_MAPPING.items():
                if any(g in genre for g in genres):
                    playlists[mood].append(song)
                    mood_found = True
                    break

            if not mood_found:
                playlists['other'].append(song)

        # Remove empty playlists
        return {k: v for k, v in playlists.items() if v}

    def create_by_duration(self, metadata_list: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Sort songs into playlists by duration.

        Args:
            metadata_list: List of song metadata dictionaries

        Returns:
            Dictionary mapping duration categories to song lists
        """
        playlists = {
            'short (< 3 min)': [],
            'medium (3-5 min)': [],
            'long (5-7 min)': [],
            'very long (> 7 min)': []
        }

        for song in metadata_list:
            duration = song.get('duration', 0)

            if duration < 180:  # Less than 3 minutes
                playlists['short (< 3 min)'].append(song)
            elif duration < 300:  # 3-5 minutes
                playlists['medium (3-5 min)'].append(song)
            elif duration < 420:  # 5-7 minutes
                playlists['long (5-7 min)'].append(song)
            else:  # More than 7 minutes
                playlists['very long (> 7 min)'].append(song)

        return playlists

    def create_by_artist(self, metadata_list: List[Dict]) -> Dict[str, List[Dict]]:
        """Sort songs into playlists by artist."""
        playlists = {}

        for song in metadata_list:
            artist = song.get('artist', 'Unknown')
            if artist not in playlists:
                playlists[artist] = []
            playlists[artist].append(song)

        return playlists

    def create_by_album(self, metadata_list: List[Dict]) -> Dict[str, List[Dict]]:
        """Sort songs into playlists by album."""
        playlists = {}

        for song in metadata_list:
            album = song.get('album', 'Unknown')
            if album not in playlists:
                playlists[album] = []
            playlists[album].append(song)

        return playlists

    def export_to_m3u(self, playlist_name: str, songs: List[Dict],
                      extended: bool = True) -> str:
        """
        Export playlist to .m3u format.

        Args:
            playlist_name: Name of the playlist
            songs: List of song metadata
            extended: Whether to use extended M3U format (with metadata)

        Returns:
            Path to the created .m3u file
        """
        # Sanitize filename
        safe_name = "".join(c for c in playlist_name if c.isalnum() or c in (' ', '-', '_')).strip()
        output_path = self.output_dir / f"{safe_name}.m3u"

        with open(output_path, 'w', encoding='utf-8') as f:
            if extended:
                f.write("#EXTM3U\n")

            for song in songs:
                if extended:
                    duration = int(song.get('duration', 0))
                    artist = song.get('artist', 'Unknown')
                    title = song.get('title', 'Unknown')
                    f.write(f"#EXTINF:{duration},{artist} - {title}\n")

                f.write(f"{song['file_path']}\n")

        return str(output_path)

    def export_all_playlists(self, playlists: Dict[str, List[Dict]],
                            prefix: str = "") -> List[str]:
        """
        Export multiple playlists to .m3u files.

        Args:
            playlists: Dictionary of playlist names to song lists
            prefix: Optional prefix for playlist names

        Returns:
            List of created .m3u file paths
        """
        created_files = []

        for name, songs in playlists.items():
            if songs:  # Only create non-empty playlists
                playlist_name = f"{prefix}{name}" if prefix else name
                file_path = self.export_to_m3u(playlist_name, songs)
                created_files.append(file_path)

        return created_files

    def create_smart_playlist(self, metadata_list: List[Dict],
                             criteria: Dict) -> List[Dict]:
        """
        Create a smart playlist based on custom criteria.

        Args:
            metadata_list: List of song metadata
            criteria: Dictionary of filtering criteria
                     e.g., {'genre': 'rock', 'min_duration': 180, 'max_duration': 300}

        Returns:
            Filtered list of songs
        """
        filtered = metadata_list.copy()

        if 'genre' in criteria:
            genre = criteria['genre'].lower()
            filtered = [s for s in filtered if genre in s.get('genre', '').lower()]

        if 'artist' in criteria:
            artist = criteria['artist'].lower()
            filtered = [s for s in filtered if artist in s.get('artist', '').lower()]

        if 'album' in criteria:
            album = criteria['album'].lower()
            filtered = [s for s in filtered if album in s.get('album', '').lower()]

        if 'min_duration' in criteria:
            filtered = [s for s in filtered if s.get('duration', 0) >= criteria['min_duration']]

        if 'max_duration' in criteria:
            filtered = [s for s in filtered if s.get('duration', 0) <= criteria['max_duration']]

        if 'year' in criteria:
            year = str(criteria['year'])
            filtered = [s for s in filtered if year in s.get('date', '')]

        return filtered

    def get_playlist_info(self, songs: List[Dict]) -> Dict:
        """Get summary information about a playlist."""
        if not songs:
            return {'count': 0, 'duration': 0}

        total_duration = sum(s.get('duration', 0) for s in songs)

        return {
            'count': len(songs),
            'total_duration_seconds': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'avg_duration': total_duration / len(songs) if songs else 0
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
