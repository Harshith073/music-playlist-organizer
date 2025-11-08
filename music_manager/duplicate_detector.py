"""
Duplicate Detector Module
Detects duplicate audio files based on various criteria.
"""

from typing import List, Dict, Tuple
from collections import defaultdict
import os


class DuplicateDetector:
    """Detects and manages duplicate audio files."""

    def __init__(self):
        self.duplicates = []

    def find_by_hash(self, metadata_list: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Find exact duplicates by file hash.

        Args:
            metadata_list: List of song metadata

        Returns:
            Dictionary mapping file hashes to lists of duplicate files
        """
        hash_map = defaultdict(list)

        for song in metadata_list:
            file_hash = song.get('file_hash', '')
            if file_hash:
                hash_map[file_hash].append(song)

        # Return only hashes with duplicates (more than one file)
        duplicates = {h: files for h, files in hash_map.items() if len(files) > 1}

        return duplicates

    def find_by_metadata(self, metadata_list: List[Dict],
                         fields: List[str] = None) -> Dict[str, List[Dict]]:
        """
        Find duplicates by metadata fields (title, artist, album).

        Args:
            metadata_list: List of song metadata
            fields: List of fields to check (default: ['title', 'artist', 'album'])

        Returns:
            Dictionary mapping metadata signatures to lists of duplicate files
        """
        if fields is None:
            fields = ['title', 'artist', 'album']

        metadata_map = defaultdict(list)

        for song in metadata_list:
            # Create a signature from specified fields
            signature_parts = []
            for field in fields:
                value = song.get(field, 'Unknown').lower().strip()
                signature_parts.append(value)

            signature = '|'.join(signature_parts)
            metadata_map[signature].append(song)

        # Return only signatures with duplicates
        duplicates = {sig: files for sig, files in metadata_map.items() if len(files) > 1}

        return duplicates

    def find_similar_names(self, metadata_list: List[Dict],
                          threshold: float = 0.8) -> List[Tuple[Dict, Dict, float]]:
        """
        Find files with similar names using basic string similarity.

        Args:
            metadata_list: List of song metadata
            threshold: Similarity threshold (0.0 to 1.0)

        Returns:
            List of tuples (song1, song2, similarity_score)
        """
        similar_pairs = []

        for i, song1 in enumerate(metadata_list):
            for song2 in metadata_list[i + 1:]:
                similarity = self._calculate_similarity(
                    song1.get('file_name', ''),
                    song2.get('file_name', '')
                )

                if similarity >= threshold:
                    similar_pairs.append((song1, song2, similarity))

        return sorted(similar_pairs, key=lambda x: x[2], reverse=True)

    def find_by_size(self, metadata_list: List[Dict]) -> Dict[int, List[Dict]]:
        """
        Find files with the same size (potential duplicates).

        Args:
            metadata_list: List of song metadata

        Returns:
            Dictionary mapping file sizes to lists of files
        """
        size_map = defaultdict(list)

        for song in metadata_list:
            size = song.get('file_size', 0)
            if size > 0:
                size_map[size].append(song)

        # Return only sizes with multiple files
        duplicates = {size: files for size, files in size_map.items() if len(files) > 1}

        return duplicates

    def get_duplicate_report(self, metadata_list: List[Dict]) -> Dict:
        """
        Generate a comprehensive duplicate detection report.

        Args:
            metadata_list: List of song metadata

        Returns:
            Dictionary containing duplicate detection results
        """
        hash_duplicates = self.find_by_hash(metadata_list)
        metadata_duplicates = self.find_by_metadata(metadata_list)
        size_duplicates = self.find_by_size(metadata_list)

        # Calculate wasted space
        wasted_space = 0
        for files in hash_duplicates.values():
            # Keep one file, count others as wasted
            if files:
                file_size = files[0].get('file_size', 0)
                wasted_space += file_size * (len(files) - 1)

        return {
            'exact_duplicates': hash_duplicates,
            'exact_duplicate_count': sum(len(files) - 1 for files in hash_duplicates.values()),
            'metadata_duplicates': metadata_duplicates,
            'metadata_duplicate_count': sum(len(files) - 1 for files in metadata_duplicates.values()),
            'size_duplicates': size_duplicates,
            'wasted_space_bytes': wasted_space,
            'wasted_space_mb': round(wasted_space / (1024 * 1024), 2)
        }

    def get_deletion_recommendations(self, metadata_list: List[Dict],
                                    keep_highest_quality: bool = True) -> List[str]:
        """
        Get recommendations for which duplicate files to delete.

        Args:
            metadata_list: List of song metadata
            keep_highest_quality: Whether to keep highest bitrate version

        Returns:
            List of file paths recommended for deletion
        """
        hash_duplicates = self.find_by_hash(metadata_list)
        recommendations = []

        for files in hash_duplicates.values():
            if len(files) <= 1:
                continue

            if keep_highest_quality:
                # Sort by bitrate (descending) and keep the first one
                sorted_files = sorted(files, key=lambda x: x.get('bitrate', 0), reverse=True)
                # Recommend deletion of all except the highest quality
                recommendations.extend([f['file_path'] for f in sorted_files[1:]])
            else:
                # Keep the first one, recommend deletion of others
                recommendations.extend([f['file_path'] for f in files[1:]])

        return recommendations

    @staticmethod
    def _calculate_similarity(str1: str, str2: str) -> float:
        """
        Calculate similarity between two strings using Jaccard similarity.

        Args:
            str1: First string
            str2: Second string

        Returns:
            Similarity score between 0.0 and 1.0
        """
        # Convert to lowercase and create sets of characters
        set1 = set(str1.lower())
        set2 = set(str2.lower())

        if not set1 and not set2:
            return 1.0

        if not set1 or not set2:
            return 0.0

        # Jaccard similarity
        intersection = len(set1 & set2)
        union = len(set1 | set2)

        return intersection / union if union > 0 else 0.0

    def group_duplicates_by_directory(self, duplicates: Dict) -> Dict[str, List]:
        """
        Group duplicate files by their parent directory.

        Args:
            duplicates: Dictionary of duplicates from find_by_hash or similar

        Returns:
            Dictionary mapping directories to lists of duplicate groups
        """
        dir_groups = defaultdict(list)

        for files in duplicates.values():
            if len(files) > 1:
                dirs = set(os.path.dirname(f['file_path']) for f in files)
                for dir_path in dirs:
                    dir_groups[dir_path].append(files)

        return dict(dir_groups)
