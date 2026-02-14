"""Repository for valentine data access."""

from datetime import datetime, timedelta, timezone

import aiosqlite

from bot.core.database import DATABASE_PATH
from bot.core.logger import logger


class ValentineRepository:
    """Repository for managing valentine records."""
    
    async def create(
        self,
        uuid: str,
        sender_id: int,
        receiver_id: int,
        message: str,
        file_path: str | None = None,
        color: int | None = None
    ) -> int:
        """
        Create a new valentine record.
        
        Args:
            uuid: Unique identifier for the valentine
            sender_id: Discord ID of sender
            receiver_id: Discord ID of receiver
            message: Valentine message text
            file_path: Optional file path for attachment
            color: Optional color as integer
        
        Returns:
            ID of created record
        """
        created_at = datetime.now(timezone.utc).isoformat()
        
        async with aiosqlite.connect(DATABASE_PATH) as db:
            cursor = await db.execute(
                """
                INSERT INTO valentines (uuid, created_at, sender_id, receiver_id, message, file_path, color)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (uuid, created_at, sender_id, receiver_id, message, file_path, color)
            )
            await db.commit()
            return cursor.lastrowid
    
    async def check_cooldown(self, sender_id: int, receiver_id: int, hours: int = 72) -> bool:
        """
        Check if sender has sent a valentine to receiver within cooldown period.
        
        Args:
            sender_id: Discord ID of sender
            receiver_id: Discord ID of receiver
            hours: Cooldown period in hours (default: 72)
        
        Returns:
            True if cooldown is active (valentine sent recently), False otherwise
        """
        cutoff_time = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
        
        async with aiosqlite.connect(DATABASE_PATH) as db:
            cursor = await db.execute(
                """
                SELECT COUNT(*) FROM valentines
                WHERE sender_id = ? AND receiver_id = ? AND created_at > ?
                """,
                (sender_id, receiver_id, cutoff_time)
            )
            count = (await cursor.fetchone())[0]
            return count > 0
    
    async def get_stats_sent(self, user_id: int, hours: int | None = None) -> int:
        """
        Get count of valentines sent by user.
        
        Args:
            user_id: Discord ID of user
            hours: Optional time period in hours (None = all time)
        
        Returns:
            Count of sent valentines
        """
        async with aiosqlite.connect(DATABASE_PATH) as db:
            if hours is None:
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM valentines WHERE sender_id = ?",
                    (user_id,)
                )
            else:
                cutoff_time = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM valentines WHERE sender_id = ? AND created_at > ?",
                    (user_id, cutoff_time)
                )
            
            count = (await cursor.fetchone())[0]
            return count
    
    async def get_stats_received(self, user_id: int, hours: int | None = None) -> int:
        """
        Get count of valentines received by user.
        
        Args:
            user_id: Discord ID of user
            hours: Optional time period in hours (None = all time)
        
        Returns:
            Count of received valentines
        """
        async with aiosqlite.connect(DATABASE_PATH) as db:
            if hours is None:
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM valentines WHERE receiver_id = ?",
                    (user_id,)
                )
            else:
                cutoff_time = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM valentines WHERE receiver_id = ? AND created_at > ?",
                    (user_id, cutoff_time)
                )
            
            count = (await cursor.fetchone())[0]
            return count
    
    async def get_global_stats(self, hours: int | None = None) -> int:
        """
        Get global count of valentines.
        
        Args:
            hours: Optional time period in hours (None = all time)
        
        Returns:
            Count of valentines
        """
        logger.debug(f"Getting global stats for hours={hours}")
        try:
            async with aiosqlite.connect(DATABASE_PATH) as db:
                if hours is None:
                    cursor = await db.execute("SELECT COUNT(*) FROM valentines")
                else:
                    cutoff_time = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
                    cursor = await db.execute(
                        "SELECT COUNT(*) FROM valentines WHERE created_at > ?",
                        (cutoff_time,)
                    )
                
                count = (await cursor.fetchone())[0]
                logger.debug(f"Global stats result for hours={hours}: count={count}")
                return count
        except Exception as e:
            logger.error(f"Error in get_global_stats: {e}", exc_info=True)
            raise
