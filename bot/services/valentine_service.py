"""Service for sending valentines."""

from pathlib import Path
from uuid import uuid4

import disnake

from bot.config.config import ConfigService
from bot.core.exceptions import (
    BotDisabledError,
    BotTargetError,
    ConfigurationError,
    FileTooLargeError,
    SelfSendError,
)
from bot.core.logger import logger
from bot.repositories.user_repo import UserLimitRepository
from bot.repositories.valentine_repo import ValentineRepository
from bot.services.color_service import ColorService
from bot.services.limit_service import LimitService


class ValentineService:
    """Service for handling valentine sending logic."""
    
    def __init__(
        self,
        config: ConfigService,
        valentine_repo: ValentineRepository,
        user_repo: UserLimitRepository,
        limit_service: LimitService,
        color_service: ColorService,
        bot: disnake.Client
    ):
        """
        Initialize the valentine service.
        
        Args:
            config: Configuration service
            valentine_repo: Valentine repository
            user_repo: User limit repository
            limit_service: Limit checking service
            color_service: Color parsing service
            bot: Discord bot instance
        """
        self.config = config
        self.valentine_repo = valentine_repo
        self.user_repo = user_repo
        self.limit_service = limit_service
        self.color_service = color_service
        self.bot = bot
    
    async def send_valentine(
        self,
        sender: disnake.User,
        receiver: disnake.User,
        message: str,
        image: disnake.Attachment | None = None,
        color_str: str | None = None
    ) -> None:
        """
        Send an anonymous valentine.
        
        Args:
            sender: User sending the valentine
            receiver: User receiving the valentine
            message: Valentine message text
            image: Optional image attachment
            color_str: Optional color string
        
        Raises:
            BotDisabledError: If bot is disabled
            SelfSendError: If sender == receiver
            BotTargetError: If receiver is a bot
            ConfigurationError: If target channel not configured
            LimitExceededError: If sender exceeds limit
            CooldownError: If cooldown active
            FileTooLargeError: If image too large
            InvalidColorError: If color format invalid
        """
        # Fail fast checks
        if not self.config.enabled:
            raise BotDisabledError()
        
        if sender.id == receiver.id:
            raise SelfSendError()
        
        if receiver.bot:
            raise BotTargetError()
        
        target_channel_id = self.config.target_channel_id
        if target_channel_id is None:
            raise ConfigurationError("Канал для отправки валентинок не настроен")
        
        # Check limits
        await self.limit_service.check_can_send(sender.id, receiver.id)
        
        # Parse color
        color = None
        if color_str:
            color = self.color_service.parse(color_str)
        
        # Handle image upload
        file_path = None
        attachment_file = None
        
        if image:
            # Check file size (8MB limit)
            max_size = 8 * 1024 * 1024  # 8MB in bytes
            if image.size > max_size:
                size_mb = image.size / (1024 * 1024)
                raise FileTooLargeError(size_mb, 8)
            
            # Generate UUID and save file
            uuid = str(uuid4())
            extension = image.filename.split(".")[-1].lower() if "." in image.filename else "png"
            file_name = f"{uuid}.{extension}"
            file_path = f"uploads/{file_name}"
            
            # Create uploads directory if not exists
            uploads_dir = Path("data/uploads")
            uploads_dir.mkdir(parents=True, exist_ok=True)
            
            # Download and save file
            full_path = uploads_dir / file_name
            await image.save(full_path)
            
            # Prepare attachment for Discord
            attachment_file = disnake.File(full_path, filename=file_name)
            
            logger.info(f"Image saved: {file_path} (UUID: {uuid})")
        else:
            uuid = str(uuid4())
        
        # Send message to target channel
        channel = self.bot.get_channel(target_channel_id)
        if channel is None:
            raise ConfigurationError("Целевой канал не найден")
        
        # Create embed
        embed_color = color if color is not None else self.config.default_color
        embed = disnake.Embed(
            description=message,
            color=embed_color
        )
        
        # Add image to embed if present
        if attachment_file:
            embed.set_image(url=f"attachment://{attachment_file.filename}")
        
        # Send to channel
        await channel.send(
            content=receiver.mention,
            embed=embed,
            file=attachment_file
        )
        
        logger.info(f"Valentine sent: {sender.id} -> {receiver.id} (UUID: {uuid})")
        
        # Record in database
        await self.valentine_repo.create(
            uuid=uuid,
            sender_id=sender.id,
            receiver_id=receiver.id,
            message=message,
            file_path=file_path,
            color=color
        )
        
        # Increment sent count
        await self.user_repo.increment_sent(sender.id)
