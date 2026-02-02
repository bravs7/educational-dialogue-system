"""
Chat History Database Schema - Z KOLUMNĄ FULL_CONTENT
Kolumna full_content przechowuje PEŁNE odpowiedzi (nie ucięte przez Chainlit)
"""

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from src.core.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ChatMessage:
    """Individual message in a conversation."""

    role: str
    content: str
    timestamp: str
    step_id: str | None = None
    metadata: dict | None = None
    full_content: str | None = None  # NOWE: Pełna treść (dla długich odpowiedzi)


@dataclass
class ChatSession:
    """Chat session/conversation."""

    session_id: str
    title: str
    created_at: str
    updated_at: str
    teaching_mode: str
    message_count: int
    is_archived: bool = False


class ChatHistoryDB:
    """SQLite database for storing chat history."""

    def __init__(self, db_path: Path | None = None):
        if db_path is None:
            db_path = Path("./data/chat_history.db")
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Create database tables WITH full_content column."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    teaching_mode TEXT NOT NULL,
                    message_count INTEGER DEFAULT 0,
                    is_archived INTEGER DEFAULT 0
                )
            """)

            # Messages table WITH full_content column
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    step_id TEXT UNIQUE,
                    role TEXT NOT NULL,
                    content TEXT,
                    full_content TEXT,
                    timestamp TEXT NOT NULL,
                    metadata TEXT,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                        ON DELETE CASCADE
                )
            """)

            # Check if full_content column exists (migration for existing DBs)
            cursor.execute("PRAGMA table_info(messages)")
            columns = [row[1] for row in cursor.fetchall()]
            if "full_content" not in columns:
                logger.info("Adding full_content column to messages table")
                cursor.execute("ALTER TABLE messages ADD COLUMN full_content TEXT")

            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_sessions_updated ON sessions(updated_at DESC)"
            )
            conn.commit()
            logger.info("Database initialized with full_content support")

    def create_session(self, session_id: str, title: str, teaching_mode: str) -> ChatSession:
        now = datetime.now().isoformat()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT OR IGNORE INTO sessions 
                (session_id, title, created_at, updated_at, teaching_mode, message_count)
                VALUES (?, ?, ?, ?, ?, 0)
                """,
                (session_id, title, now, now, teaching_mode),
            )
            conn.commit()
        return ChatSession(
            session_id=session_id,
            title=title,
            created_at=now,
            updated_at=now,
            teaching_mode=teaching_mode,
            message_count=0,
        )

    def upsert_message(
        self, session_id: str, step_id: str, role: str, content: str, metadata: dict | None = None
    ):
        """
        Insert or Update message (standard Chainlit save - może być ucięty).
        """
        now = datetime.now().isoformat()
        metadata_json = json.dumps(metadata) if metadata else None

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO messages (session_id, step_id, role, content, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(step_id) DO UPDATE SET
                    content = excluded.content,
                    metadata = excluded.metadata
                """,
                (session_id, step_id, role, content, now, metadata_json),
            )
            cursor.execute(
                "UPDATE sessions SET updated_at = ? WHERE session_id = ?",
                (now, session_id),
            )
            conn.commit()

    def save_full_content(self, session_id: str, step_id: str, full_content: str):
        """
        NOWA METODA: Zapisz PEŁNĄ treść do osobnej kolumny.
        Ta treść NIE będzie ucięta przez Chainlit.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE messages 
                SET full_content = ?
                WHERE step_id = ? AND session_id = ?
                """,
                (full_content, step_id, session_id),
            )
            conn.commit()
            logger.info(f"Saved full_content ({len(full_content)} chars) for step {step_id}")

    def get_session(self, session_id: str) -> ChatSession | None:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT session_id, title, created_at, updated_at, teaching_mode, message_count, is_archived FROM sessions WHERE session_id = ?",
                (session_id,),
            )
            row = cursor.fetchone()
            if row:
                return ChatSession(
                    session_id=row[0],
                    title=row[1],
                    created_at=row[2],
                    updated_at=row[3],
                    teaching_mode=row[4],
                    message_count=row[5],
                    is_archived=bool(row[6]),
                )
        return None

    def get_session_messages(self, session_id: str) -> list[ChatMessage]:
        """
        Get messages WITH full_content if available.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT role, content, timestamp, step_id, metadata, full_content FROM messages WHERE session_id = ? ORDER BY timestamp ASC",
                (session_id,),
            )
            messages = []
            for row in cursor.fetchall():
                meta = json.loads(row[4]) if row[4] else None
                content = row[1] if row[1] else ""
                full_content = row[5]  # NOWE: pełna treść

                messages.append(
                    ChatMessage(
                        role=row[0],
                        content=content,
                        timestamp=row[2],
                        step_id=row[3],
                        metadata=meta,
                        full_content=full_content,  # NOWE
                    )
                )
            return messages

    def list_sessions(self, limit: int = 50, offset: int = 0) -> list[ChatSession]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT session_id, title, created_at, updated_at, teaching_mode, message_count, is_archived FROM sessions WHERE is_archived = 0 ORDER BY updated_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            )
            return [
                ChatSession(
                    session_id=r[0],
                    title=r[1],
                    created_at=r[2],
                    updated_at=r[3],
                    teaching_mode=r[4],
                    message_count=r[5],
                    is_archived=bool(r[6]),
                )
                for r in cursor.fetchall()
            ]

    def search_sessions(self, query: str, limit: int = 20) -> list[ChatSession]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT DISTINCT s.session_id, s.title, s.created_at, s.updated_at, s.teaching_mode, s.message_count, s.is_archived
                FROM sessions s
                LEFT JOIN messages m ON s.session_id = m.session_id
                WHERE s.title LIKE ? OR m.content LIKE ? OR m.full_content LIKE ?
                ORDER BY s.updated_at DESC LIMIT ?
                """,
                (f"%{query}%", f"%{query}%", f"%{query}%", limit),
            )
            return [
                ChatSession(
                    session_id=r[0],
                    title=r[1],
                    created_at=r[2],
                    updated_at=r[3],
                    teaching_mode=r[4],
                    message_count=r[5],
                    is_archived=bool(r[6]),
                )
                for r in cursor.fetchall()
            ]

    def update_session_title(self, session_id: str, new_title: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE sessions SET title = ?, updated_at = ? WHERE session_id = ?",
                (new_title, datetime.now().isoformat(), session_id),
            )
            conn.commit()

    def delete_session(self, session_id: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
            conn.commit()

    def clear_all_data(self):
        """Delete all sessions and messages."""
        logger.info("Clearing all chat history from DB...")
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM messages")
            cursor.execute("DELETE FROM sessions")
            conn.commit()
