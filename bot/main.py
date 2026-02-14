"""Main entry point for the Anonymous Valentines bot."""

import os
from pathlib import Path

import disnake
from disnake.ext import commands
from dotenv import load_dotenv

from bot.config.config import ConfigService
from bot.core.database import init_database
from bot.core.exceptions import ValentinesBotException
from bot.core.logger import logger, setup_logger
from bot.repositories.user_repo import UserLimitRepository
from bot.repositories.valentine_repo import ValentineRepository
from bot.services.color_service import ColorService
from bot.services.limit_service import LimitService
from bot.services.stats_service import StatsService
from bot.services.valentine_service import ValentineService


def main():
    """Main entry point."""
    # Load environment variables
    load_dotenv()
    
    # Setup logging
    setup_logger("valentines_bot", level=20)  # INFO level
    
    # Get Discord token
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        logger.error("DISCORD_TOKEN not found in environment variables")
        return
    
    # Configure intents
    intents = disnake.Intents.default()
    intents.members = True
    intents.message_content = True
    
    # Create bot instance
    bot = commands.Bot(
        command_prefix="!",
        intents=intents,
        test_guilds=[821811559093108758]  # Set to specific guild IDs for faster slash command sync during development
    )
    
    # Store owner ID (will be set in on_ready)
    bot.owner_id = None
    
    @bot.event
    async def on_ready():
        """Bot ready event handler."""
        logger.info(f"Bot logged in as {bot.user} (ID: {bot.user.id})")
        
        # Create data directories
        Path("data").mkdir(exist_ok=True)
        Path("data/uploads").mkdir(exist_ok=True)
        logger.info("Data directories verified")
        
        # Initialize database
        await init_database()
        
        # Get owner ID from application info
        try:
            app_info = await bot.application_info()
            bot.owner_id = app_info.owner.id
            logger.info(f"Bot owner: {app_info.owner} (ID: {bot.owner_id})")
        except Exception as e:
            logger.error(f"Failed to fetch application info: {e}")
            await bot.close()
            return
        
        # Initialize configuration
        config = ConfigService()
        await config.load()
        
        # Initialize repositories
        valentine_repo = ValentineRepository()
        user_repo = UserLimitRepository()
        
        # Initialize services
        color_service = ColorService()
        limit_service = LimitService(config, user_repo, valentine_repo)
        valentine_service = ValentineService(
            config, valentine_repo, user_repo, limit_service, color_service, bot
        )
        stats_service = StatsService(valentine_repo)
        
        # Store services in bot for access by cogs
        bot.config = config
        bot.valentine_repo = valentine_repo
        bot.user_repo = user_repo
        bot.color_service = color_service
        bot.valentine_service = valentine_service
        bot.stats_service = stats_service
        
        # Load cogs
        from bot.cogs import help, settings, stats, valentines
        
        try:
            help.setup(bot, bot.owner_id)
            logger.info("✓ Help cog loaded")
        except Exception as e:
            logger.error(f"Failed to load help cog: {e}")
        
        try:
            settings.setup(bot, config, user_repo, color_service, bot.owner_id)
            logger.info("✓ Settings cog loaded")
        except Exception as e:
            logger.error(f"Failed to load settings cog: {e}")
        
        try:
            valentines.setup(bot, valentine_service)
            logger.info("✓ Valentines cog loaded")
        except Exception as e:
            logger.error(f"Failed to load valentines cog: {e}")
        
        try:
            stats.setup(bot, stats_service)
            logger.info("✓ Stats cog loaded")
        except Exception as e:
            logger.error(f"Failed to load stats cog: {e}")
        
        logger.info("=" * 50)
        logger.info("Bot is ready and online!")
        logger.info("=" * 50)
    
    @bot.event
    async def on_slash_command_error(
        inter: disnake.ApplicationCommandInteraction,
        error: commands.CommandError
    ):
        """Global error handler for slash commands."""
        # Extract original exception if it's a CommandInvokeError
        original_error = error
        if isinstance(error, commands.CommandInvokeError):
            original_error = error.original
        
        # Check if it's one of our custom exceptions
        if isinstance(original_error, ValentinesBotException):
            # Log the error (without full traceback for expected errors)
            logger.warning(
                f"User error in {inter.data.name}: {original_error.message}\n"
                f"User: {inter.author} (ID: {inter.author.id})\n"
                f"Guild: {inter.guild.name if inter.guild else 'DM'} (ID: {inter.guild_id})"
            )
            error_message = original_error.message
        else:
            # Log unexpected errors with full traceback
            logger.error(
                f"Unexpected error in {inter.data.name}: {original_error}\n"
                f"User: {inter.author} (ID: {inter.author.id})\n"
                f"Guild: {inter.guild.name if inter.guild else 'DM'} (ID: {inter.guild_id})",
                exc_info=True
            )
            error_message = "❌ Произошла непредвиденная ошибка при выполнении команды."
        
        # Send error message to user
        try:
            if not inter.response.is_done():
                await inter.response.send_message(
                    error_message,
                    ephemeral=True
                )
            else:
                await inter.edit_original_response(content=error_message)
        except Exception as e:
            # If we can't send the error message, just log it
            logger.error(f"Failed to send error message to user: {e}")
    
    @bot.event
    async def on_disconnect():
        """Bot disconnect event handler."""
        logger.warning("Bot disconnected from Discord")
    
    @bot.event
    async def on_resumed():
        """Bot resumed event handler."""
        logger.info("Bot connection resumed")
    
    # Run the bot
    try:
        logger.info("Starting bot...")
        bot.run(token)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)


if __name__ == "__main__":
    main()
