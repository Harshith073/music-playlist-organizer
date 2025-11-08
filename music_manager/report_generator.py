"""
Report Generator Module
Generates reports and statistics about music collections.
"""

from typing import List, Dict
from collections import defaultdict
from datetime import datetime
import json


class ReportGenerator:
    """Generates various reports about music collections."""

    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        import os
        os.makedirs(output_dir, exist_ok=True)

    def generate_collection_summary(self, metadata_list: List[Dict]) -> Dict:
        """
        Generate a comprehensive summary of the music collection.

        Args:
            metadata_list: List of song metadata

        Returns:
            Dictionary containing collection statistics
        """
        if not metadata_list:
            return {'error': 'No music files found'}

        total_duration = sum(m.get('duration', 0) for m in metadata_list)
        total_size = sum(m.get('file_size', 0) for m in metadata_list)

        # Collect statistics
        genres = defaultdict(int)
        artists = defaultdict(int)
        albums = defaultdict(int)
        years = defaultdict(int)
        bitrates = []

        for meta in metadata_list:
            genres[meta.get('genre', 'Unknown')] += 1
            artists[meta.get('artist', 'Unknown')] += 1
            albums[meta.get('album', 'Unknown')] += 1

            # Extract year from date
            date = meta.get('date', 'Unknown')
            if date and date != 'Unknown':
                year = date[:4] if len(date) >= 4 else 'Unknown'
                years[year] += 1

            bitrate = meta.get('bitrate', 0)
            if bitrate > 0:
                bitrates.append(bitrate)

        avg_bitrate = sum(bitrates) / len(bitrates) if bitrates else 0

        return {
            'total_files': len(metadata_list),
            'total_duration_seconds': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'total_size_bytes': total_size,
            'total_size_gb': round(total_size / (1024 ** 3), 2),
            'total_size_mb': round(total_size / (1024 ** 2), 2),
            'unique_artists': len(artists),
            'unique_albums': len(albums),
            'unique_genres': len(genres),
            'average_bitrate': round(avg_bitrate),
            'average_file_size_mb': round((total_size / len(metadata_list)) / (1024 ** 2), 2),
            'average_song_duration': self._format_duration(total_duration / len(metadata_list)),
            'top_artists': sorted(artists.items(), key=lambda x: x[1], reverse=True)[:10],
            'top_albums': sorted(albums.items(), key=lambda x: x[1], reverse=True)[:10],
            'top_genres': sorted(genres.items(), key=lambda x: x[1], reverse=True)[:10],
            'years_distribution': sorted(years.items(), key=lambda x: x[0], reverse=True)[:20],
        }

    def generate_genre_report(self, metadata_list: List[Dict]) -> Dict:
        """Generate detailed genre statistics."""
        genre_stats = defaultdict(lambda: {
            'count': 0,
            'total_duration': 0,
            'artists': set(),
            'albums': set()
        })

        for meta in metadata_list:
            genre = meta.get('genre', 'Unknown')
            genre_stats[genre]['count'] += 1
            genre_stats[genre]['total_duration'] += meta.get('duration', 0)
            genre_stats[genre]['artists'].add(meta.get('artist', 'Unknown'))
            genre_stats[genre]['albums'].add(meta.get('album', 'Unknown'))

        # Convert to serializable format
        report = {}
        for genre, stats in genre_stats.items():
            report[genre] = {
                'count': stats['count'],
                'total_duration': self._format_duration(stats['total_duration']),
                'unique_artists': len(stats['artists']),
                'unique_albums': len(stats['albums']),
                'percentage': round((stats['count'] / len(metadata_list)) * 100, 2)
            }

        return dict(sorted(report.items(), key=lambda x: x[1]['count'], reverse=True))

    def generate_artist_report(self, metadata_list: List[Dict]) -> Dict:
        """Generate detailed artist statistics."""
        artist_stats = defaultdict(lambda: {
            'count': 0,
            'total_duration': 0,
            'albums': set(),
            'genres': set()
        })

        for meta in metadata_list:
            artist = meta.get('artist', 'Unknown')
            artist_stats[artist]['count'] += 1
            artist_stats[artist]['total_duration'] += meta.get('duration', 0)
            artist_stats[artist]['albums'].add(meta.get('album', 'Unknown'))
            artist_stats[artist]['genres'].add(meta.get('genre', 'Unknown'))

        # Convert to serializable format
        report = {}
        for artist, stats in artist_stats.items():
            report[artist] = {
                'track_count': stats['count'],
                'total_duration': self._format_duration(stats['total_duration']),
                'album_count': len(stats['albums']),
                'genres': list(stats['genres']),
            }

        return dict(sorted(report.items(), key=lambda x: x[1]['track_count'], reverse=True))

    def generate_timeline_report(self, metadata_list: List[Dict]) -> Dict:
        """Generate timeline report showing music by year."""
        year_stats = defaultdict(lambda: {
            'count': 0,
            'artists': set(),
            'albums': set(),
            'genres': set()
        })

        for meta in metadata_list:
            date = meta.get('date', 'Unknown')
            year = date[:4] if date and len(date) >= 4 else 'Unknown'

            year_stats[year]['count'] += 1
            year_stats[year]['artists'].add(meta.get('artist', 'Unknown'))
            year_stats[year]['albums'].add(meta.get('album', 'Unknown'))
            year_stats[year]['genres'].add(meta.get('genre', 'Unknown'))

        # Convert to serializable format
        report = {}
        for year, stats in year_stats.items():
            report[year] = {
                'track_count': stats['count'],
                'unique_artists': len(stats['artists']),
                'unique_albums': len(stats['albums']),
                'unique_genres': len(stats['genres'])
            }

        return dict(sorted(report.items(), key=lambda x: x[0], reverse=True))

    def generate_quality_report(self, metadata_list: List[Dict]) -> Dict:
        """Generate report about audio quality (bitrates)."""
        quality_ranges = {
            'Low (< 128 kbps)': [],
            'Medium (128-192 kbps)': [],
            'Good (192-256 kbps)': [],
            'High (256-320 kbps)': [],
            'Lossless (> 320 kbps)': []
        }

        for meta in metadata_list:
            bitrate = meta.get('bitrate', 0) / 1000  # Convert to kbps

            if bitrate < 128:
                quality_ranges['Low (< 128 kbps)'].append(meta)
            elif bitrate < 192:
                quality_ranges['Medium (128-192 kbps)'].append(meta)
            elif bitrate < 256:
                quality_ranges['Good (192-256 kbps)'].append(meta)
            elif bitrate <= 320:
                quality_ranges['High (256-320 kbps)'].append(meta)
            else:
                quality_ranges['Lossless (> 320 kbps)'].append(meta)

        report = {}
        for quality, files in quality_ranges.items():
            if files:
                report[quality] = {
                    'count': len(files),
                    'percentage': round((len(files) / len(metadata_list)) * 100, 2),
                    'total_size_mb': round(sum(f.get('file_size', 0) for f in files) / (1024 ** 2), 2)
                }

        return report

    def generate_file_format_report(self, metadata_list: List[Dict]) -> Dict:
        """Generate report about file formats."""
        import os
        format_stats = defaultdict(lambda: {
            'count': 0,
            'total_size': 0
        })

        for meta in metadata_list:
            ext = os.path.splitext(meta.get('file_path', ''))[1].lower()
            format_stats[ext]['count'] += 1
            format_stats[ext]['total_size'] += meta.get('file_size', 0)

        report = {}
        for fmt, stats in format_stats.items():
            report[fmt] = {
                'count': stats['count'],
                'percentage': round((stats['count'] / len(metadata_list)) * 100, 2),
                'total_size_mb': round(stats['total_size'] / (1024 ** 2), 2)
            }

        return dict(sorted(report.items(), key=lambda x: x[1]['count'], reverse=True))

    def export_report_text(self, report: Dict, filename: str) -> str:
        """Export report as formatted text file."""
        import os
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(f"Music Collection Report - Generated: {datetime.now()}\n")
            f.write("=" * 80 + "\n\n")

            self._write_dict_to_file(f, report)

        return filepath

    def export_report_json(self, report: Dict, filename: str) -> str:
        """Export report as JSON file."""
        import os
        filepath = os.path.join(self.output_dir, filename)

        # Convert sets to lists for JSON serialization
        serializable_report = self._make_json_serializable(report)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(serializable_report, f, indent=2, ensure_ascii=False)

        return filepath

    def _write_dict_to_file(self, f, data, indent=0):
        """Recursively write dictionary to text file."""
        prefix = "  " * indent

        for key, value in data.items():
            if isinstance(value, dict):
                f.write(f"{prefix}{key}:\n")
                self._write_dict_to_file(f, value, indent + 1)
            elif isinstance(value, list):
                f.write(f"{prefix}{key}:\n")
                for item in value:
                    if isinstance(item, (tuple, list)) and len(item) == 2:
                        f.write(f"{prefix}  - {item[0]}: {item[1]}\n")
                    else:
                        f.write(f"{prefix}  - {item}\n")
            else:
                f.write(f"{prefix}{key}: {value}\n")

    def _make_json_serializable(self, obj):
        """Convert object to JSON-serializable format."""
        if isinstance(obj, dict):
            return {k: self._make_json_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, set):
            return list(obj)
        else:
            return obj

    @staticmethod
    def _format_duration(seconds: float) -> str:
        """Format duration in seconds to readable format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        elif minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"
