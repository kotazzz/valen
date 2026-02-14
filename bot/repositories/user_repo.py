"""Repository for user limit data access."""

import aiosqlite

from bot.core.database import DATABASE_PATH


class UserLimitRepository:
    """Repository for managing user send limits."""
    
    async def get_sent_count(self, user_id: int) -> int:
        """
        Get the number of valentines sent by user.
        
        Args:
            user_id: Discord ID of user
        
        Returns:
            Count of sent valentines (0 if user not found)
        """
        async with aiosqlite.connect(DATABASE_PATH) as db:
            cursor = await db.execute(
                "SELECT sent_count FROM user_limits WHERE user_id = ?",
                (user_id,)
            )
            row = await cursor.fetchone()
            return row[0] if row else 0
    
    async def increment_sent(self, user_id: int) -> None:
        """
        Increment the sent count for user (UPSERT).
        
        Args:
            user_id: Discord ID of user
        """
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute(
                """
                INSERT INTO user_limits (user_id, sent_count)
                VALUES (?, 1)
                ON CONFLICT(user_id) DO UPDATE SET sent_count = sent_count + 1
                """,
                (user_id,)
            )
            await db.commit()
    
    async def reset_limit(self, user_id: int) -> None:
        """
        Reset the sent count for a specific user.
        
        Args:
            user_id: Discord ID of user
        """
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute(
                "UPDATE user_limits SET sent_count = 0 WHERE user_id = ?",
                (user_id,)
            )
            await db.commit()
    
    async def reset_all_limits(self) -> int:
        """
        Reset sent counts for all users.
        
        Returns:
            Number of users affected
        """
        async with aiosqlite.connect(DATABASE_PATH) as db:
            cursor = await db.execute("UPDATE user_limits SET sent_count = 0")
            await db.commit()
            return cursor.rowcount
