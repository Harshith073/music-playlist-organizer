#!/usr/bin/env python3
"""
Music Collection Manager - Main CLI Application

A comprehensive tool for managing and analyzing local music collections.
"""

import argparse
import sys
import os
from pathlib import Path

# Add the current directory to the path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from music_manager.metadata_reader import MetadataReader
from music_manager.playlist_manager import PlaylistManager
from music_manager.duplicate_detector import DuplicateDetector
from music_manager.file_renamer import FileRenamer
from music_manager.report_generator import ReportGenerator

try:
    from tabulate import tabulate
    TABULATE_AVAILABLE = True
except ImportError:
    TABULATE_AVAILABLE = False

try:
    from colorama import init, Fore, Style
    init()
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False


class MusicManager:
    """Main application class for Music Collection Manager."""

    def __init__(self):
        self.reader = MetadataReader()
        self.playlist_manager = PlaylistManager()
        self.duplicate_detector = DuplicateDetector()
        self.report_generator = ReportGenerator()
        self.metadata = []

    def print_success(self, message):
        """Print success message."""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.GREEN}✓ {message}{Style.RESET_ALL}")
        else:
            print(f"✓ {message}")

    def print_info(self, message):
        """Print info message."""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.CYAN}ℹ {message}{Style.RESET_ALL}")
        else:
            print(f"ℹ {message}")

    def print_warning(self, message):
        """Print warning message."""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.YELLOW}⚠ {message}{Style.RESET_ALL}")
        else:
            print(f"⚠ {message}")

    def print_error(self, message):
        """Print error message."""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.RED}✗ {message}{Style.RESET_ALL}")
        else:
            print(f"✗ {message}")

    def scan_directory(self, directory: str, recursive: bool = True):
        """Scan directory for music files."""
        self.print_info(f"Scanning directory: {directory}")

        try:
            self.metadata = self.reader.scan_directory(directory, recursive)
            self.print_success(f"Found {len(self.metadata)} audio files")
            return True
        except Exception as e:
            self.print_error(f"Error scanning directory: {e}")
            return False

    def show_summary(self):
        """Display collection summary."""
        if not self.metadata:
            self.print_warning("No music files loaded. Run scan first.")
            return

        summary = self.reader.get_metadata_summary(self.metadata)

        print("\n" + "=" * 80)
        print("MUSIC COLLECTION SUMMARY")
        print("=" * 80)
        print(f"Total Files:      {summary['total_files']}")
        print(f"Total Duration:   {summary['total_duration_formatted']}")
        print(f"Total Size:       {summary['total_size_mb']} MB")
        print(f"Unique Artists:   {summary['unique_artists']}")
        print(f"Unique Albums:    {summary['unique_albums']}")
        print(f"Unique Genres:    {summary['unique_genres']}")

        print("\nTop 5 Genres:")
        for genre, count in summary['top_genres'][:5]:
            print(f"  - {genre}: {count} tracks")

        print("\nTop 5 Artists:")
        for artist, count in summary['top_artists'][:5]:
            print(f"  - {artist}: {count} tracks")

        print("=" * 80 + "\n")

    def create_playlists(self, criterion: str, export: bool = True):
        """Create playlists based on criterion."""
        if not self.metadata:
            self.print_warning("No music files loaded. Run scan first.")
            return

        self.print_info(f"Creating playlists by {criterion}...")

        if criterion == 'genre':
            playlists = self.playlist_manager.create_by_genre(self.metadata)
        elif criterion == 'mood':
            playlists = self.playlist_manager.create_by_mood(self.metadata)
        elif criterion == 'duration':
            playlists = self.playlist_manager.create_by_duration(self.metadata)
        elif criterion == 'artist':
            playlists = self.playlist_manager.create_by_artist(self.metadata)
        elif criterion == 'album':
            playlists = self.playlist_manager.create_by_album(self.metadata)
        else:
            self.print_error(f"Unknown criterion: {criterion}")
            return

        print(f"\nCreated {len(playlists)} playlists:")
        for name, songs in sorted(playlists.items()):
            info = self.playlist_manager.get_playlist_info(songs)
            print(f"  - {name}: {info['count']} tracks ({info['total_duration_formatted']})")

        if export:
            self.print_info("Exporting playlists to .m3u format...")
            files = self.playlist_manager.export_all_playlists(playlists, prefix=f"{criterion}_")
            self.print_success(f"Exported {len(files)} playlist files to 'playlists/' directory")

    def find_duplicates(self):
        """Find and display duplicate files."""
        if not self.metadata:
            self.print_warning("No music files loaded. Run scan first.")
            return

        self.print_info("Scanning for duplicate files...")

        report = self.duplicate_detector.get_duplicate_report(self.metadata)

        print("\n" + "=" * 80)
        print("DUPLICATE FILES REPORT")
        print("=" * 80)
        print(f"Exact Duplicates:     {report['exact_duplicate_count']} files")
        print(f"Metadata Duplicates:  {report['metadata_duplicate_count']} files")
        print(f"Wasted Space:         {report['wasted_space_mb']} MB")
        print("=" * 80)

        if report['exact_duplicates']:
            print("\nExact Duplicates (by file hash):")
            for i, (hash_val, files) in enumerate(report['exact_duplicates'].items(), 1):
                if i > 10:  # Show only first 10 groups
                    remaining = len(report['exact_duplicates']) - 10
                    print(f"\n... and {remaining} more duplicate groups")
                    break

                print(f"\nGroup {i} ({len(files)} files):")
                for f in files:
                    print(f"  - {f['file_path']}")

        # Show deletion recommendations
        recommendations = self.duplicate_detector.get_deletion_recommendations(self.metadata)
        if recommendations:
            print(f"\nFiles recommended for deletion ({len(recommendations)}):")
            for i, path in enumerate(recommendations[:10], 1):
                print(f"  {i}. {path}")
            if len(recommendations) > 10:
                print(f"  ... and {len(recommendations) - 10} more")

    def rename_files(self, pattern: str, organize: bool = False, dry_run: bool = True):
        """Rename files based on pattern."""
        if not self.metadata:
            self.print_warning("No music files loaded. Run scan first.")
            return

        renamer = FileRenamer(dry_run=dry_run)

        if dry_run:
            self.print_info("DRY RUN - No files will be actually renamed")

        self.print_info(f"Renaming files with pattern: {pattern}")

        # Show preview
        previews = renamer.preview_rename(self.metadata, pattern, organize)

        changed_count = sum(1 for p in previews if p['changed'])

        print(f"\nWould rename {changed_count} out of {len(previews)} files:")
        for i, preview in enumerate(previews[:10], 1):
            if preview['changed']:
                print(f"\n{i}. OLD: {preview['old_filename']}")
                print(f"   NEW: {preview['new_filename']}")

        if len(previews) > 10:
            print(f"\n... and {len(previews) - 10} more")

        if not dry_run:
            self.print_info("Performing actual rename...")
            renamer.rename_batch(self.metadata, pattern, organize)
            summary = renamer.get_rename_summary()
            self.print_success(f"Renamed {summary['success']} files successfully")
            if summary['failed'] > 0:
                self.print_warning(f"Failed to rename {summary['failed']} files")

    def generate_reports(self, report_type: str = 'all'):
        """Generate collection reports."""
        if not self.metadata:
            self.print_warning("No music files loaded. Run scan first.")
            return

        self.print_info(f"Generating {report_type} report(s)...")

        if report_type in ['all', 'summary']:
            summary = self.report_generator.generate_collection_summary(self.metadata)
            file_path = self.report_generator.export_report_json(summary, 'collection_summary.json')
            self.print_success(f"Collection summary saved to: {file_path}")

        if report_type in ['all', 'genre']:
            genre_report = self.report_generator.generate_genre_report(self.metadata)
            file_path = self.report_generator.export_report_json(genre_report, 'genre_report.json')
            self.print_success(f"Genre report saved to: {file_path}")

        if report_type in ['all', 'artist']:
            artist_report = self.report_generator.generate_artist_report(self.metadata)
            file_path = self.report_generator.export_report_json(artist_report, 'artist_report.json')
            self.print_success(f"Artist report saved to: {file_path}")

        if report_type in ['all', 'timeline']:
            timeline_report = self.report_generator.generate_timeline_report(self.metadata)
            file_path = self.report_generator.export_report_json(timeline_report, 'timeline_report.json')
            self.print_success(f"Timeline report saved to: {file_path}")

        if report_type in ['all', 'quality']:
            quality_report = self.report_generator.generate_quality_report(self.metadata)
            file_path = self.report_generator.export_report_json(quality_report, 'quality_report.json')
            self.print_success(f"Quality report saved to: {file_path}")

        self.print_info("All reports saved to 'reports/' directory")


def main():
    """Main entry point for the CLI application."""
    parser = argparse.ArgumentParser(
        description='Music Collection Manager - Organize and analyze your local music collection',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scan a directory and show summary
  %(prog)s scan /path/to/music --summary

  # Create playlists by genre
  %(prog)s scan /path/to/music
  %(prog)s playlist --by genre

  # Find duplicate files
  %(prog)s scan /path/to/music
  %(prog)s duplicates

  # Rename files (dry run first)
  %(prog)s scan /path/to/music
  %(prog)s rename --pattern "{artist} - {title}" --dry-run

  # Generate reports
  %(prog)s scan /path/to/music
  %(prog)s report --type all
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Scan directory for music files')
    scan_parser.add_argument('directory', help='Directory to scan')
    scan_parser.add_argument('-r', '--recursive', action='store_true', default=True,
                            help='Scan subdirectories recursively (default: True)')
    scan_parser.add_argument('-s', '--summary', action='store_true',
                            help='Show collection summary after scanning')

    # Playlist command
    playlist_parser = subparsers.add_parser('playlist', help='Create playlists')
    playlist_parser.add_argument('--by', choices=['genre', 'mood', 'duration', 'artist', 'album'],
                                default='genre', help='Playlist organization criterion')
    playlist_parser.add_argument('--no-export', action='store_true',
                                help='Do not export to .m3u files')
    playlist_parser.add_argument('--directory', help='Music directory (if not already scanned)')

    # Duplicates command
    dup_parser = subparsers.add_parser('duplicates', help='Find duplicate files')
    dup_parser.add_argument('--directory', help='Music directory (if not already scanned)')

    # Rename command
    rename_parser = subparsers.add_parser('rename', help='Rename files based on metadata')
    rename_parser.add_argument('--pattern', default='{artist} - {title}',
                              help='Naming pattern (default: "{artist} - {title}")')
    rename_parser.add_argument('--organize', action='store_true',
                              help='Organize into Artist/Album folder structure')
    rename_parser.add_argument('--dry-run', action='store_true', default=True,
                              help='Preview changes without renaming (default: True)')
    rename_parser.add_argument('--execute', action='store_true',
                              help='Actually perform the rename operation')
    rename_parser.add_argument('--directory', help='Music directory (if not already scanned)')

    # Report command
    report_parser = subparsers.add_parser('report', help='Generate collection reports')
    report_parser.add_argument('--type', choices=['all', 'summary', 'genre', 'artist', 'timeline', 'quality'],
                              default='all', help='Type of report to generate')
    report_parser.add_argument('--directory', help='Music directory (if not already scanned)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Initialize manager
    manager = MusicManager()

    # Execute command
    if args.command == 'scan':
        if manager.scan_directory(args.directory, args.recursive):
            if args.summary:
                manager.show_summary()

    elif args.command == 'playlist':
        if args.directory:
            manager.scan_directory(args.directory)
        manager.create_playlists(args.by, export=not args.no_export)

    elif args.command == 'duplicates':
        if args.directory:
            manager.scan_directory(args.directory)
        manager.find_duplicates()

    elif args.command == 'rename':
        if args.directory:
            manager.scan_directory(args.directory)
        dry_run = not args.execute
        manager.rename_files(args.pattern, args.organize, dry_run)

    elif args.command == 'report':
        if args.directory:
            manager.scan_directory(args.directory)
        manager.generate_reports(args.type)


if __name__ == '__main__':
    main()
