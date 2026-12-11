from pathlib import Path
from datetime import datetime
from .database import PhotoDatabase

SUPPORTED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"
}

def scan_folder(root: Path, database: PhotoDatabase):
    """Index supported image files without copying or modifying them."""
    root = Path(root).resolve()
    added_or_updated = 0

    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        try:
            stat = path.stat()
            relative = path.relative_to(root).as_posix()
            modified = datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds")
            database.upsert_scanned_photo(
                relative_path=relative,
                filename=path.name,
                extension=path.suffix.lower(),
                file_size=stat.st_size,
                modified_at=modified,
            )
            added_or_updated += 1
        except (OSError, ValueError):
            # Skip files that cannot currently be read.
            continue

    return added_or_updated
