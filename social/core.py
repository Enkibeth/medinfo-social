"""Persistent, local-only scheduling and synthetic inbox. No network calls."""
import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

PLATFORMS = ("instagram", "facebook", "linkedin")
SCHEMA = """
CREATE TABLE IF NOT EXISTS assets(id TEXT PRIMARY KEY, title TEXT NOT NULL, filename TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS posts(
 id TEXT PRIMARY KEY, asset_id TEXT NOT NULL REFERENCES assets(id),
 platform TEXT NOT NULL CHECK(platform IN ('instagram','facebook','linkedin')),
 caption TEXT NOT NULL, due_at TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('draft','approved','cancelled','simulated')),
 UNIQUE(asset_id, platform, due_at)
);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
INSERT OR IGNORE INTO settings VALUES ('paused','0');
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, at TEXT NOT NULL, action TEXT NOT NULL, target TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS inbox(id TEXT PRIMARY KEY, platform TEXT NOT NULL,
 category TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('review','dismissed')));
"""

def utc(value=None):
    if value is None:
        dt = datetime.now(timezone.utc)
    else:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            raise ValueError("An explicit UTC offset is required")
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")

def checked(value, maximum):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError("Invalid text")
    return value.strip()

class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.tx() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def tx(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def audit(self, db, action, target):
        db.execute("INSERT INTO audit(at,action,target) VALUES (?,?,?)", (utc(), action, target))

    def asset(self, title, filename):
        title, filename = checked(title, 200), checked(filename, 255)
        if "/" in filename or chr(92) in filename or Path(filename).suffix.lower() not in (".mp4", ".mov"):
            raise ValueError("Use a video filename, not a path or URL")
        ident = uuid4().hex
        with self.tx() as db:
            db.execute("INSERT INTO assets VALUES (?,?,?)", (ident, title, filename))
            self.audit(db, "asset_registered", ident)
        return ident

    def assets(self):
        with self.tx() as db:
            return [dict(r) for r in db.execute("SELECT * FROM assets ORDER BY title LIMIT 500")]

    def draft(self, asset_id, platform, caption, due_at):
        if platform not in PLATFORMS:
            raise ValueError("Unknown platform")
        caption, due_at = checked(caption, 2000), utc(due_at)
        if due_at <= utc():
            raise ValueError("Schedule must be in the future")
        ident = hashlib.sha256(json.dumps([asset_id,platform,due_at]).encode()).hexdigest()[:32]
        with self.tx() as db:
            existing = db.execute("SELECT * FROM posts WHERE id=?", (ident,)).fetchone()
            if existing:
                if existing["caption"] != caption or existing["status"] == "cancelled":
                    raise ValueError("Schedule collision: use a different time")
                return ident
            db.execute("INSERT INTO posts VALUES (?,?,?,?,?, 'draft')", (ident,asset_id,platform,caption,due_at))
            self.audit(db, "draft_created", ident)
        return ident

    def posts(self):
        with self.tx() as db:
            return [dict(r) for r in db.execute("SELECT * FROM posts ORDER BY due_at LIMIT 500")]

    def transition(self, ident, target):
        allowed = {"approved": ("draft",), "cancelled": ("draft","approved")}
        if target not in allowed:
            raise ValueError("Invalid transition")
        with self.tx() as db:
            row = db.execute("SELECT status FROM posts WHERE id=?", (ident,)).fetchone()
            if not row or row["status"] not in allowed[target]:
                raise ValueError("Invalid current status")
            db.execute("UPDATE posts SET status=? WHERE id=?", (target, ident))
            self.audit(db, target, ident)

    def pause(self, value):
        with self.tx() as db:
            db.execute("UPDATE settings SET value=? WHERE key='paused'", ("1" if value else "0",))
            self.audit(db, "paused" if value else "resumed", "scheduler")

    def tick(self, now=None):
        """Atomically mark due posts simulated. Never calls a platform."""
        with self.tx() as db:
            if db.execute("SELECT value FROM settings WHERE key='paused'").fetchone()[0] == "1":
                return []
            rows = db.execute("SELECT id FROM posts WHERE status='approved' AND due_at<=? ORDER BY due_at LIMIT 50", (utc(now),)).fetchall()
            ids = [r["id"] for r in rows]
            for ident in ids:
                db.execute("UPDATE posts SET status='simulated' WHERE id=?", (ident,))
                self.audit(db, "simulated_not_published", ident)
            return ids

    def synthetic_interaction(self, platform, category):
        """Fixture only: no user text, handles, personal or health data."""
        if platform not in PLATFORMS or category not in ("faq","feedback","complaint","medical","spam","unknown"):
            raise ValueError("Unknown platform or category")
        ident = uuid4().hex
        with self.tx() as db:
            db.execute("INSERT INTO inbox VALUES (?,?,?,'review')", (ident,platform,category))
            self.audit(db, "synthetic_interaction", ident)
        return ident

    def inbox(self):
        with self.tx() as db:
            return [dict(r) | {"routing": "human_only" if r["platform"] == "linkedin" or r["category"] != "faq" else "approved_faq_candidate"} for r in db.execute("SELECT * FROM inbox LIMIT 500")]
