#!/usr/bin/env python3
"""
Example usage of the Music Collection Manager library.

This script demonstrates how to use the various modules programmatically.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from music_manager.metadata_reader import MetadataReader
from music_manager.playlist_manager import PlaylistManager
from music_manager.duplicate_detector import DuplicateDetector
from music_manager.file_renamer import FileRenamer
from music_manager.report_generator import ReportGenerator


def example_scan_directory():
    """Example: Scan a directory for music files."""
    print("=" * 80)
    print("Example 1: Scanning Directory")
    print("=" * 80)

    reader = MetadataReader()

    # Scan directory (replace with your music directory)
    music_dir = "/path/to/your/music"
    print(f"Scanning: {music_dir}")

    try:
        songs = reader.scan_directory(music_dir, recursive=True)
        print(f"Found {len(songs)} songs")

        # Show first few songs
        print("\nFirst 3 songs:")
        for song in songs[:3]:
            print(f"  - {song['artist']} - {song['title']} ({song['album']})")

        # Get summary
        summary = reader.get_metadata_summary(songs)
        print(f"\nCollection Summary:")
        print(f"  Total Duration: {summary['total_duration_formatted']}")
        print(f"  Total Size: {summary['total_size_mb']} MB")
        print(f"  Unique Artists: {summary['unique_artists']}")

        return songs
    except Exception as e:
        print(f"Error: {e}")
        return []


def example_create_playlists(songs):
    """Example: Create playlists from songs."""
    print("\n" + "=" * 80)
    print("Example 2: Creating Playlists")
    print("=" * 80)

    if not songs:
        print("No songs to process")
        return

    manager = PlaylistManager()

    # Create playlists by genre
    print("\nCreating playlists by genre...")
    genre_playlists = manager.create_by_genre(songs)

    for genre, songs_list in list(genre_playlists.items())[:5]:
        print(f"  - {genre}: {len(songs_list)} songs")

    # Create playlists by mood
    print("\nCreating playlists by mood...")
    mood_playlists = manager.create_by_mood(songs)

    for mood, songs_list in mood_playlists.items():
        info = manager.get_playlist_info(songs_list)
        print(f"  - {mood}: {info['count']} songs ({info['total_duration_formatted']})")

    # Export to M3U
    print("\nExporting playlists to .m3u format...")
    files = manager.export_all_playlists(genre_playlists[:3], prefix="example_")
    print(f"Exported {len(files)} playlists")


def example_find_duplicates(songs):
    """Example: Find duplicate files."""
    print("\n" + "=" * 80)
    print("Example 3: Finding Duplicates")
    print("=" * 80)

    if not songs:
        print("No songs to process")
        return

    detector = DuplicateDetector()

    # Get duplicate report
    report = detector.get_duplicate_report(songs)

    print(f"Exact duplicates: {report['exact_duplicate_count']}")
    print(f"Metadata duplicates: {report['metadata_duplicate_count']}")
    print(f"Wasted space: {report['wasted_space_mb']} MB")

    # Show first duplicate group
    if report['exact_duplicates']:
        first_hash = list(report['exact_duplicates'].keys())[0]
        duplicates = report['exact_duplicates'][first_hash]

        print(f"\nExample duplicate group ({len(duplicates)} files):")
        for dup in duplicates:
            print(f"  - {dup['file_path']}")

    # Get deletion recommendations
    recommendations = detector.get_deletion_recommendations(songs)
    print(f"\nFiles recommended for deletion: {len(recommendations)}")


def example_smart_playlist(songs):
    """Example: Create a smart playlist with custom criteria."""
    print("\n" + "=" * 80)
    print("Example 4: Smart Playlist")
    print("=" * 80)

    if not songs:
        print("No songs to process")
        return

    manager = PlaylistManager()

    # Create a smart playlist: Rock songs longer than 4 minutes
    print("Creating smart playlist: Rock songs > 4 minutes")

    rock_long = manager.create_smart_playlist(
        songs,
        criteria={
            'genre': 'rock',
            'min_duration': 240  # 4 minutes
        }
    )

    print(f"Found {len(rock_long)} matching songs")

    if rock_long:
        # Export this playlist
        playlist_path = manager.export_to_m3u("Rock - Long Songs", rock_long)
        print(f"Exported to: {playlist_path}")


def example_rename_preview(songs):
    """Example: Preview file renaming."""
    print("\n" + "=" * 80)
    print("Example 5: File Renaming Preview")
    print("=" * 80)

    if not songs:
        print("No songs to process")
        return

    # Always use dry_run=True for safety
    renamer = FileRenamer(dry_run=True)

    # Preview renaming with pattern
    pattern = "{artist} - {title}"
    print(f"Preview renaming with pattern: {pattern}")

    previews = renamer.preview_rename(songs[:10], pattern)

    print(f"\nShowing first 5 rename operations:")
    for i, preview in enumerate(previews[:5], 1):
        if preview['changed']:
            print(f"\n{i}. Would rename:")
            print(f"   FROM: {preview['old_filename']}")
            print(f"   TO:   {preview['new_filename']}")


def example_generate_reports(songs):
    """Example: Generate collection reports."""
    print("\n" + "=" * 80)
    print("Example 6: Generating Reports")
    print("=" * 80)

    if not songs:
        print("No songs to process")
        return

    generator = ReportGenerator()

    # Generate collection summary
    print("Generating collection summary...")
    summary = generator.generate_collection_summary(songs)
    print(f"  Total files: {summary['total_files']}")
    print(f"  Total duration: {summary['total_duration_formatted']}")
    print(f"  Average bitrate: {summary['average_bitrate']} kbps")

    # Generate genre report
    print("\nGenerating genre report...")
    genre_report = generator.generate_genre_report(songs)

    print("Top 5 genres:")
    for i, (genre, stats) in enumerate(list(genre_report.items())[:5], 1):
        print(f"  {i}. {genre}: {stats['count']} tracks ({stats['percentage']}%)")

    # Export reports
    print("\nExporting reports...")
    summary_path = generator.export_report_json(summary, "example_summary.json")
    genre_path = generator.export_report_json(genre_report, "example_genre.json")

    print(f"  Summary: {summary_path}")
    print(f"  Genre: {genre_path}")


def main():
    """Run all examples."""
    print("Music Collection Manager - Example Usage")
    print("=" * 80)

    # Note: Replace '/path/to/your/music' with actual path
    # For this example, we'll use dummy data
    print("\nNOTE: Update the music_dir variable with your actual music path")
    print("=" * 80)

    # Example 1: Scan directory
    songs = example_scan_directory()

    # If scanning failed, use empty list
    if not songs:
        print("\nCannot run further examples without music files.")
        print("Please update the music_dir variable in example_scan_directory()")
        return

    # Example 2: Create playlists
    example_create_playlists(songs)

    # Example 3: Find duplicates
    example_find_duplicates(songs)

    # Example 4: Smart playlist
    example_smart_playlist(songs)

    # Example 5: Rename preview
    example_rename_preview(songs)

    # Example 6: Generate reports
    example_generate_reports(songs)

    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)


if __name__ == '__main__':
    main()
