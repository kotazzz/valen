"""Service for managing send limits and cooldowns."""

from bot.config.config import ConfigService
from bot.core.exceptions import CooldownError, LimitExceededError
from bot.repositories.user_repo import UserLimitRepository
from bot.repositories.valentine_repo import ValentineRepository


class LimitService:
    """Service for checking and enforcing valentine send limits."""
    
    def __init__(
        self,
        config: ConfigService,
        user_repo: UserLimitRepository,
        valentine_repo: ValentineRepository
    ):
        """
        Initialize the limit service.
        
        Args:
            config: Configuration service
            user_repo: User limit repository
            valentine_repo: Valentine repository
        """
        self.config = config
        self.user_repo = user_repo
        self.valentine_repo = valentine_repo
    
    async def check_can_send(self, sender_id: int, receiver_id: int) -> None:
        """
        Check if sender can send a valentine to receiver.
        
        This enforces:
        1. Global send limit (bypass_users are exempt from BOTH checks)
        2. Per-recipient 72-hour cooldown (bypass_users are exempt)
        
        Args:
            sender_id: Discord ID of sender
            receiver_id: Discord ID of receiver
        
        Raises:
            LimitExceededError: If global limit exceeded
            CooldownError: If cooldown period active
        """
        # Check if user is in bypass list (skip all checks)
        if sender_id in self.config.bypass_users:
            return
        
        # Check global limit
        sent_count = await self.user_repo.get_sent_count(sender_id)
        max_limit = self.config.max_limit
        
        if sent_count >= max_limit:
            raise LimitExceededError(sent_count, max_limit)
        
        # Check cooldown for this specific recipient
        if await self.valentine_repo.check_cooldown(sender_id, receiver_id, hours=72):
            raise CooldownError(72)
