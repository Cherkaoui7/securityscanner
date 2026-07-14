import os
from pathlib import Path

def get_all_files(directory: str):
    """Recursively yields all file paths in a directory."""
    for root, _, files in os.walk(directory):
        for file in files:
            yield os.path.join(root, file)

def is_safe_to_scan(filepath: str, max_size_mb: int = 100) -> bool:
    """Checks if a file exists and is within the size limit."""
    path = Path(filepath)
    if not path.exists() or not path.is_file():
        return False
    size_mb = path.stat().st_size / (1024 * 1024)
    return size_mb <= max_size_mb
