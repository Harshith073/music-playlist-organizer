# 🚀 Quick Start Guide

Get started with Music Collection Manager in 5 minutes!

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/music-playlist-organizer.git
cd music-playlist-organizer

# Install dependencies
pip install -r requirements.txt
```

## Your First Commands

### 1. Scan Your Music Collection

```bash
python music_manager.py scan ~/Music --summary
```

This will:
- ✓ Scan all music files in ~/Music
- ✓ Read metadata from each file
- ✓ Display a summary of your collection

**Output example:**
```
✓ Found 1,234 audio files

================================================================================
MUSIC COLLECTION SUMMARY
================================================================================
Total Files:      1,234
Total Duration:   82h 15m 30s
Total Size:       8,456 MB
Unique Artists:   156
Unique Albums:    245
Unique Genres:    23
```

### 2. Create Playlists

```bash
python music_manager.py playlist --by genre --directory ~/Music
```

This will:
- ✓ Group your songs by genre
- ✓ Create a playlist for each genre
- ✓ Export playlists to `playlists/` folder in .m3u format

**Try other options:**
```bash
# By mood (energetic, calm, happy, etc.)
python music_manager.py playlist --by mood --directory ~/Music

# By duration (short, medium, long, very long)
python music_manager.py playlist --by duration --directory ~/Music

# By artist
python music_manager.py playlist --by artist --directory ~/Music
```

### 3. Find Duplicates

```bash
python music_manager.py duplicates --directory ~/Music
```

This will:
- ✓ Find exact duplicate files
- ✓ Find songs with duplicate metadata
- ✓ Show how much space you can save
- ✓ Recommend which files to delete

**Output example:**
```
================================================================================
DUPLICATE FILES REPORT
================================================================================
Exact Duplicates:     45 files
Metadata Duplicates:  23 files
Wasted Space:         456 MB
```

### 4. Rename Files

**Preview first (safe):**
```bash
python music_manager.py rename --pattern "{artist} - {title}" --directory ~/Music
```

This will show you what would change **without actually renaming** anything.

**Actually rename:**
```bash
python music_manager.py rename --pattern "{artist} - {title}" --execute --directory ~/Music
```

**Common patterns:**
- `{artist} - {title}` → "The Beatles - Hey Jude.mp3"
- `{track} - {title}` → "01 - Hey Jude.mp3"
- `{artist} - {album} - {title}` → "The Beatles - Abbey Road - Hey Jude.mp3"

### 5. Generate Reports

```bash
python music_manager.py report --type all --directory ~/Music
```

This creates detailed JSON reports in the `reports/` folder:
- ✓ collection_summary.json - Overall statistics
- ✓ genre_report.json - Genre breakdown
- ✓ artist_report.json - Artist statistics
- ✓ timeline_report.json - Music by year
- ✓ quality_report.json - Audio quality analysis

## Common Workflows

### Workflow 1: Clean Up Your Collection

```bash
# Step 1: Find and review duplicates
python music_manager.py duplicates --directory ~/Music

# Step 2: Rename files consistently
python music_manager.py rename --pattern "{artist} - {title}" --dry-run --directory ~/Music

# Step 3: If preview looks good, execute
python music_manager.py rename --pattern "{artist} - {title}" --execute --directory ~/Music

# Step 4: Create organized playlists
python music_manager.py playlist --by genre --directory ~/Music
```

### Workflow 2: Analyze Your Collection

```bash
# Step 1: Scan and get overview
python music_manager.py scan ~/Music --summary

# Step 2: Generate detailed reports
python music_manager.py report --type all --directory ~/Music

# Step 3: Check genre distribution
python music_manager.py report --type genre --directory ~/Music

# Step 4: See timeline of your music
python music_manager.py report --type timeline --directory ~/Music
```

### Workflow 3: Organize Music for DJ Sets

```bash
# Create mood-based playlists
python music_manager.py playlist --by mood --directory ~/Music

# Create duration-based playlists (for time slots)
python music_manager.py playlist --by duration --directory ~/Music

# Generate quality report (prefer high-bitrate tracks)
python music_manager.py report --type quality --directory ~/Music
```

## Tips for Beginners

1. **Always start with `--dry-run` or preview mode**
   - Never rename files without previewing first
   - Review what will change before executing

2. **Back up your music collection first**
   - Copy your music to a backup location
   - Or use version control for your music folder

3. **Start with a small subset**
   - Test with one folder before processing your entire collection
   - Learn what each command does with a small sample

4. **Check the generated files**
   - Look at the playlists in `playlists/`
   - Review the reports in `reports/`
   - Make sure they look correct

5. **Use `--help` for more options**
   ```bash
   python music_manager.py --help
   python music_manager.py scan --help
   python music_manager.py playlist --help
   ```

## Troubleshooting

### Issue: "No module named 'mutagen'"
**Solution:**
```bash
pip install mutagen
```

### Issue: "Permission denied"
**Solution:**
- Check file permissions
- Make sure you have write access to the music directory
- Try with a test folder first

### Issue: "Scanning takes too long"
**Solution:**
- This is normal for large collections (10,000+ files)
- Consider scanning subdirectories separately
- The first scan caches metadata for faster subsequent operations

### Issue: "No music files found"
**Solution:**
- Make sure the path is correct
- Check that files have supported extensions (.mp3, .flac, .m4a, .ogg, .wav)
- Try with `--recursive` flag (enabled by default)

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [examples/example_usage.py](examples/example_usage.py) for programmatic usage
- See [CONTRIBUTING.md](CONTRIBUTING.md) to contribute to the project

## Getting Help

- Open an issue on GitHub
- Check existing issues for solutions
- Read the documentation in the code

---

Happy organizing! 🎵
