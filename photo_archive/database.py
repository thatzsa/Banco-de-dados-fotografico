import sqlite3
from pathlib import Path
from typing import Optional

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    relative_path TEXT NOT NULL UNIQUE,
    filename TEXT NOT NULL,
    extension TEXT,
    file_size INTEGER,
    modified_at TEXT,
    photo_date TEXT,
    color_mode TEXT,
    photo_type TEXT,
    portfolio INTEGER NOT NULL DEFAULT 0 CHECK (portfolio IN (0, 1)),
    blurry INTEGER NOT NULL DEFAULT 0 CHECK (blurry IN (0, 1)),
    notes TEXT,
    indexed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    category TEXT
);

CREATE TABLE IF NOT EXISTS photo_tags (
    photo_id INTEGER NOT NULL REFERENCES photos(id) ON DELETE CASCADE,
    tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (photo_id, tag_id)
);

CREATE INDEX IF NOT EXISTS idx_photos_color_mode ON photos(color_mode);
CREATE INDEX IF NOT EXISTS idx_photos_photo_type ON photos(photo_type);
CREATE INDEX IF NOT EXISTS idx_photos_portfolio ON photos(portfolio);
CREATE INDEX IF NOT EXISTS idx_photos_blurry ON photos(blurry);
CREATE INDEX IF NOT EXISTS idx_photos_photo_date ON photos(photo_date);
"""

class PhotoDatabase:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialize(self):
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def upsert_scanned_photo(self, relative_path: str, filename: str,
                             extension: str, file_size: int, modified_at: str):
        with self.connect() as conn:
            conn.execute("""
                INSERT INTO photos
                    (relative_path, filename, extension, file_size, modified_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(relative_path) DO UPDATE SET
                    filename=excluded.filename,
                    extension=excluded.extension,
                    file_size=excluded.file_size,
                    modified_at=excluded.modified_at
            """, (relative_path, filename, extension, file_size, modified_at))

    def update_photo(self, photo_id: int, photo_date: Optional[str],
                     color_mode: str, photo_type: str,
                     portfolio: bool, blurry: bool, notes: str):
        with self.connect() as conn:
            conn.execute("""
                UPDATE photos
                SET photo_date=?, color_mode=?, photo_type=?,
                    portfolio=?, blurry=?, notes=?
                WHERE id=?
            """, (photo_date or None, color_mode, photo_type,
                  int(portfolio), int(blurry), notes, photo_id))

    def get_photo(self, photo_id: int):
        with self.connect() as conn:
            return conn.execute("SELECT * FROM photos WHERE id=?", (photo_id,)).fetchone()

    def next_unclassified(self):
        with self.connect() as conn:
            return conn.execute("""
                SELECT * FROM photos
                WHERE color_mode IS NULL OR photo_type IS NULL
                ORDER BY relative_path
                LIMIT 1
            """).fetchone()

    def search(self, color_mode="", photo_type="", portfolio=None,
               blurry=None, text=""):
        sql = "SELECT * FROM photos WHERE 1=1"
        params = []
        if color_mode and color_mode != "Todos":
            sql += " AND color_mode=?"
            params.append(color_mode)
        if photo_type and photo_type != "Todos":
            sql += " AND photo_type=?"
            params.append(photo_type)
        if portfolio is not None:
            sql += " AND portfolio=?"
            params.append(int(portfolio))
        if blurry is not None:
            sql += " AND blurry=?"
            params.append(int(blurry))
        if text.strip():
            sql += " AND (filename LIKE ? OR relative_path LIKE ? OR notes LIKE ?)"
            term = f"%{text.strip()}%"
            params.extend([term, term, term])
        sql += " ORDER BY relative_path LIMIT 500"
        with self.connect() as conn:
            return conn.execute(sql, params).fetchall()

    def count_photos(self):
        with self.connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM photos").fetchone()[0]

    def count_unclassified(self):
        with self.connect() as conn:
            return conn.execute("""
                SELECT COUNT(*) FROM photos
                WHERE color_mode IS NULL OR photo_type IS NULL
            """).fetchone()[0]
