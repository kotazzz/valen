"""Database initialization and connection management."""

from pathlib import Path

import aiosqlite

from bot.core.logger import logger


DATABASE_PATH = "data/valentines.db"


async def init_database() -> None:
    """
    Initialize database: create tables and indexes if they don't exist.
    """
    db_path = Path(DATABASE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Enable WAL mode for better concurrent access
        await db.execute("PRAGMA journal_mode=WAL")
        
        # Check if tables exist
        cursor = await db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('valentines', 'user_limits')"
        )
        existing_tables = {row[0] for row in await cursor.fetchall()}
        
        if "valentines" not in existing_tables:
            logger.info("Creating valentines table...")
            await db.execute("""
                CREATE TABLE valentines (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    uuid TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL,
                    sender_id INTEGER NOT NULL,
                    receiver_id INTEGER NOT NULL,
                    message TEXT NOT NULL,
                    file_path TEXT,
                    color INTEGER
                )
            """)
            
            # Create indexes
            await db.execute("CREATE INDEX idx_val_sender ON valentines(sender_id)")
            await db.execute("CREATE INDEX idx_val_receiver ON valentines(receiver_id)")
            await db.execute("CREATE INDEX idx_val_created_at ON valentines(created_at)")
            await db.execute("CREATE INDEX idx_val_pair ON valentines(sender_id, receiver_id)")
            
            logger.info("✓ Valentines table created with indexes")
        
        if "user_limits" not in existing_tables:
            logger.info("Creating user_limits table...")
            await db.execute("""
                CREATE TABLE user_limits (
                    user_id INTEGER PRIMARY KEY,
                    sent_count INTEGER NOT NULL DEFAULT 0
                )
            """)
            logger.info("✓ User limits table created")
        
        await db.commit()
        
        if existing_tables:
            logger.info("Database tables verified")
        else:
            logger.info("Database initialized successfully")


async def get_connection() -> aiosqlite.Connection:
    """
    Get a database connection.
    
    Returns:
        aiosqlite.Connection instance
    """
    conn = await aiosqlite.connect(DATABASE_PATH)
    # Enable foreign keys
    await conn.execute("PRAGMA foreign_keys = ON")
    return conn
    return conn
