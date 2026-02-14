"""Service for aggregating statistics."""

from dataclasses import dataclass

from bot.core.logger import logger
from bot.repositories.valentine_repo import ValentineRepository


@dataclass
class GlobalStats:
    """Global statistics across all users."""
    last_hour: int
    last_24h: int
    last_30d: int
    last_year: int


@dataclass
class UserStats:
    """Statistics for a specific user."""
    sent_1h: int
    received_1h: int
    sent_24h: int
    received_24h: int
    sent_30d: int
    received_30d: int
    sent_year: int
    received_year: int


class StatsService:
    """Service for collecting and formatting statistics."""
    
    def __init__(self, valentine_repo: ValentineRepository):
        """
        Initialize the stats service.
        
        Args:
            valentine_repo: Valentine repository
        """
        self.valentine_repo = valentine_repo
    
    async def get_global_stats(self) -> GlobalStats:
        """
        Get global valentine statistics.
        
        Returns:
            GlobalStats with counts for different time periods
        """
        logger.debug("Fetching global statistics...")
        try:
            stats = GlobalStats(
                last_hour=await self.valentine_repo.get_global_stats(hours=1),
                last_24h=await self.valentine_repo.get_global_stats(hours=24),
                last_30d=await self.valentine_repo.get_global_stats(hours=24 * 30),
                last_year=await self.valentine_repo.get_global_stats(hours=24 * 365),
            )
            logger.debug(f"Global stats fetched: {stats}")
            return stats
        except Exception as e:
            logger.error(f"Error fetching global stats: {e}", exc_info=True)
            raise
    
    async def get_user_stats(self, user_id: int) -> UserStats:
        """
        Get statistics for a specific user.
        
        Args:
            user_id: Discord ID of user
        
        Returns:
            UserStats with sent/received counts for different time periods
        """
        logger.debug(f"Fetching user statistics for user_id={user_id}...")
        try:
            stats = UserStats(
                sent_1h=await self.valentine_repo.get_stats_sent(user_id, hours=1),
                received_1h=await self.valentine_repo.get_stats_received(user_id, hours=1),
                sent_24h=await self.valentine_repo.get_stats_sent(user_id, hours=24),
                received_24h=await self.valentine_repo.get_stats_received(user_id, hours=24),
                sent_30d=await self.valentine_repo.get_stats_sent(user_id, hours=24 * 30),
                received_30d=await self.valentine_repo.get_stats_received(user_id, hours=24 * 30),
                sent_year=await self.valentine_repo.get_stats_sent(user_id, hours=24 * 365),
                received_year=await self.valentine_repo.get_stats_received(user_id, hours=24 * 365),
            )
            logger.debug(f"User stats fetched for {user_id}: {stats}")
            return stats
        except Exception as e:
            logger.error(f"Error fetching user stats for {user_id}: {e}", exc_info=True)
            raise
