# 🎵 Music Collection Manager

A powerful desktop and command-line utility for managing and analyzing local music collections. This tool reads MP3 metadata using Python's mutagen library and provides intelligent features for organizing, analyzing, and maintaining your music library without relying on streaming APIs.

## ✨ Features

- **📊 Metadata Reading**: Extract comprehensive metadata from audio files (MP3, FLAC, M4A, OGG, WAV)
  - Title, Artist, Album, Genre, Duration, Bitrate
  - Automatic hash generation for duplicate detection

- **🎼 Smart Playlist Creation**: Automatically sort songs into playlists based on:
  - Genre
  - Mood (derived from genre)
  - Duration (short, medium, long, very long)
  - Artist
  - Album

- **📝 M3U Playlist Export**: Export playlists in standard .m3u format with extended metadata

- **🔍 Duplicate Detection**: Find duplicate files using multiple methods:
  - Exact file hash matching
  - Metadata comparison
  - File size matching
  - Similar filename detection

- **📈 Comprehensive Reports**: Generate detailed analytics about your collection:
  - Collection summary statistics
  - Genre distribution analysis
  - Artist and album statistics
  - Timeline reports (music by year)
  - Audio quality reports (bitrate analysis)

- **🏷️ File Renaming**: Rename files based on metadata patterns:
  - Customizable naming patterns
  - Automatic organization into folder structures
  - Safe preview mode (dry run)

- **🧹 Storage Cleanup**: Identify and recommend duplicate files for deletion to free up space

## 📦 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/music-playlist-organizer.git
cd music-playlist-organizer
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

The main dependencies are:
- `mutagen` - Audio metadata reading
- `tabulate` - Pretty table formatting
- `colorama` - Colored terminal output

## 🚀 Quick Start

### Basic Usage

1. **Scan your music directory and show summary:**
```bash
python music_manager.py scan /path/to/your/music --summary
```

2. **Create playlists by genre:**
```bash
python music_manager.py playlist --by genre --directory /path/to/your/music
```

3. **Find duplicate files:**
```bash
python music_manager.py duplicates --directory /path/to/your/music
```

4. **Generate comprehensive reports:**
```bash
python music_manager.py report --type all --directory /path/to/your/music
```

## 📖 Detailed Usage

### Scanning Music Files

Scan a directory for audio files and display summary statistics:

```bash
# Basic scan with summary
python music_manager.py scan /path/to/music --summary

# Scan without recursing into subdirectories
python music_manager.py scan /path/to/music --no-recursive
```

### Creating Playlists

Create and export playlists based on various criteria:

```bash
# Create playlists by genre
python music_manager.py playlist --by genre --directory /path/to/music

# Create playlists by mood
python music_manager.py playlist --by mood --directory /path/to/music

# Create playlists by duration
python music_manager.py playlist --by duration --directory /path/to/music

# Create playlists by artist
python music_manager.py playlist --by artist --directory /path/to/music

# Create playlists without exporting to .m3u
python music_manager.py playlist --by genre --no-export --directory /path/to/music
```

Playlists are exported to the `playlists/` directory in .m3u format.

### Finding Duplicates

Detect duplicate files in your collection:

```bash
python music_manager.py duplicates --directory /path/to/music
```

This will show:
- Exact duplicates (same file hash)
- Metadata duplicates (same title/artist/album)
- Wasted storage space
- Recommendations for which files to delete

### Renaming Files

Rename files based on metadata patterns:

```bash
# Preview renaming (dry run - default)
python music_manager.py rename --pattern "{artist} - {title}" --directory /path/to/music

# Actually rename files
python music_manager.py rename --pattern "{artist} - {title}" --execute --directory /path/to/music

# Rename and organize into Artist/Album folders
python music_manager.py rename --pattern "{title}" --organize --execute --directory /path/to/music

# Available pattern variables:
# {artist}, {title}, {album}, {genre}, {track}, {date}
```

**Common naming patterns:**
- `{artist} - {title}` → "The Beatles - Hey Jude.mp3"
- `{track} - {title}` → "01 - Hey Jude.mp3"
- `{artist} - {album} - {title}` → "The Beatles - Abbey Road - Hey Jude.mp3"

### Generating Reports

Generate detailed analytics about your music collection:

```bash
# Generate all reports
python music_manager.py report --type all --directory /path/to/music

# Generate specific report types
python music_manager.py report --type summary --directory /path/to/music
python music_manager.py report --type genre --directory /path/to/music
python music_manager.py report --type artist --directory /path/to/music
python music_manager.py report --type timeline --directory /path/to/music
python music_manager.py report --type quality --directory /path/to/music
```

Reports are saved to the `reports/` directory in JSON format.

**Report Types:**
- **Summary**: Overall collection statistics
- **Genre**: Detailed genre distribution and statistics
- **Artist**: Artist-based analytics
- **Timeline**: Music distribution by year
- **Quality**: Audio quality (bitrate) analysis

## 🎯 Use Cases

### 1. Organize a Messy Music Collection

```bash
# Scan and analyze
python music_manager.py scan ~/Music --summary

# Find and remove duplicates
python music_manager.py duplicates --directory ~/Music

# Rename files with consistent pattern
python music_manager.py rename --pattern "{artist} - {title}" --execute --directory ~/Music

# Create organized playlists
python music_manager.py playlist --by genre --directory ~/Music
```

### 2. Music Library Analytics

```bash
# Generate comprehensive reports
python music_manager.py report --type all --directory ~/Music

# Check which genres you have most
python music_manager.py report --type genre --directory ~/Music

# See your music timeline
python music_manager.py report --type timeline --directory ~/Music
```

### 3. Clean Up Storage Space

```bash
# Find duplicates and wasted space
python music_manager.py duplicates --directory ~/Music

# This will show:
# - How many duplicate files exist
# - How much space is wasted
# - Recommendations for which files to delete
```

### 4. Create Smart Playlists

```bash
# Create mood-based playlists
python music_manager.py playlist --by mood --directory ~/Music

# Outputs playlists like:
# - energetic.m3u (Rock, Metal, Electronic)
# - calm.m3u (Classical, Ambient, Jazz)
# - happy.m3u (Pop, Disco, Funk)
# - melancholic.m3u (Blues, Folk, Indie)
```

## 📂 Project Structure

```
music-playlist-organizer/
├── music_manager/
│   ├── __init__.py
│   ├── metadata_reader.py      # Audio metadata extraction
│   ├── playlist_manager.py     # Playlist creation and management
│   ├── duplicate_detector.py   # Duplicate file detection
│   ├── file_renamer.py         # File renaming utilities
│   └── report_generator.py     # Report generation
├── music_manager.py            # Main CLI application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── .gitignore
```

## 🛠️ Advanced Features

### Custom Smart Playlists

The playlist manager supports custom criteria:

```python
from music_manager.playlist_manager import PlaylistManager
from music_manager.metadata_reader import MetadataReader

reader = MetadataReader()
metadata = reader.scan_directory('/path/to/music')

playlist_manager = PlaylistManager()

# Create custom playlist: Rock songs from 2000s longer than 4 minutes
custom = playlist_manager.create_smart_playlist(
    metadata,
    criteria={
        'genre': 'rock',
        'min_duration': 240,  # 4 minutes in seconds
        'year': 2000  # Can also filter by decade
    }
)
```

### Programmatic Usage

You can also use the modules programmatically in your own Python scripts:

```python
from music_manager.metadata_reader import MetadataReader
from music_manager.duplicate_detector import DuplicateDetector
from music_manager.report_generator import ReportGenerator

# Read metadata
reader = MetadataReader()
songs = reader.scan_directory('/path/to/music')

# Find duplicates
detector = DuplicateDetector()
report = detector.get_duplicate_report(songs)
print(f"Found {report['exact_duplicate_count']} duplicates")

# Generate reports
generator = ReportGenerator()
summary = generator.generate_collection_summary(songs)
generator.export_report_json(summary, 'my_report.json')
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

## 🐛 Troubleshooting

### "mutagen not found" error
```bash
pip install mutagen
```

### "Permission denied" errors when renaming
- Make sure you have write permissions to the music directory
- Try running with dry-run first to preview changes

### Large collections take a long time to scan
- This is normal for collections with thousands of files
- The tool processes files efficiently but reading metadata takes time
- Consider scanning subdirectories separately for very large collections

## 💡 Tips

1. **Always use dry-run first**: When renaming files, always preview changes with `--dry-run` before using `--execute`

2. **Backup your collection**: Before performing batch operations, make a backup of your music collection

3. **Check duplicates regularly**: Run duplicate detection periodically to keep your collection clean

4. **Use consistent naming**: Choose a naming pattern and stick with it for your entire collection

5. **Generate reports regularly**: Track how your collection grows and changes over time

## 🎉 Acknowledgments

Built with:
- [mutagen](https://mutagen.readthedocs.io/) - Audio metadata handling
- [tabulate](https://github.com/astanin/python-tabulate) - Pretty tables
- [colorama](https://github.com/tartley/colorama) - Colored output

## 📞 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section above
2. Open an issue on GitHub
3. Refer to the documentation in the code

---

Made with ❤️ for music enthusiasts who prefer offline music management
