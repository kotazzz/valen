"""Stats cog for displaying valentine statistics."""

import disnake
from disnake.ext import commands

from bot.core.logger import logger
from bot.services.stats_service import StatsService


class StatsCog(commands.Cog):
    """Cog for displaying statistics."""
    
    def __init__(self, bot: commands.Bot, stats_service: StatsService):
        """
        Initialize the stats cog.
        
        Args:
            bot: Discord bot instance
            stats_service: Stats service
        """
        self.bot = bot
        self.stats_service = stats_service
    
    @commands.slash_command(name="stats", description="Показать статистику валентинок")
    async def stats(self, inter: disnake.ApplicationCommandInteraction):
        """Base stats command (shows global stats by default)."""
        pass
    
    @stats.sub_command(name="global", description="Глобальная статистика по всем валентинкам")
    async def stats_global(self, inter: disnake.ApplicationCommandInteraction):
        """
        Display global valentine statistics.
        
        Args:
            inter: Discord interaction
        """
        logger.info(f"Stats global command called by {inter.author} (ID: {inter.author.id})")
        await inter.response.defer()
        
        try:
            stats = await self.stats_service.get_global_stats()
            logger.info(f"Global stats retrieved successfully: {stats}")
        except Exception as e:
            logger.error(f"Failed to get global stats: {e}", exc_info=True)
            await inter.edit_original_response(
                content="❌ Не удалось получить статистику. Попробуйте позже."
            )
            return
        
        embed = disnake.Embed(
            title="📊 Глобальная статистика валентинок",
            color=0x3498DB
        )
        
        embed.add_field(
            name="⏰ За последний час",
            value=f"**{stats.last_hour}** валентинок",
            inline=False
        )
        embed.add_field(
            name="📅 За последние 24 часа",
            value=f"**{stats.last_24h}** валентинок",
            inline=False
        )
        embed.add_field(
            name="📆 За последние 30 дней",
            value=f"**{stats.last_30d}** валентинок",
            inline=False
        )
        embed.add_field(
            name="🗓️ За последний год",
            value=f"**{stats.last_year}** валентинок",
            inline=False
        )
        
        await inter.edit_original_response(embed=embed)
    
    @stats.sub_command(name="user", description="Статистика валентинок для конкретного пользователя")
    async def stats_user(
        self,
        inter: disnake.ApplicationCommandInteraction,
        user: disnake.User = commands.Param(description="Пользователь для статистики")
    ):
        """
        Display statistics for a specific user.
        
        Args:
            inter: Discord interaction
            user: User to get stats for
        """
        await inter.response.defer()
        
        stats = await self.stats_service.get_user_stats(user.id)
        
        embed = disnake.Embed(
            title=f"📊 Статистика для {user.display_name}",
            color=0x9B59B6
        )
        
        embed.add_field(
            name="⏰ За последний час",
            value=f"Отправлено: **{stats.sent_1h}**\nПолучено: **{stats.received_1h}**",
            inline=False
        )
        embed.add_field(
            name="📅 За последние 24 часа",
            value=f"Отправлено: **{stats.sent_24h}**\nПолучено: **{stats.received_24h}**",
            inline=False
        )
        embed.add_field(
            name="📆 За последние 30 дней",
            value=f"Отправлено: **{stats.sent_30d}**\nПолучено: **{stats.received_30d}**",
            inline=False
        )
        embed.add_field(
            name="🗓️ За последний год",
            value=f"Отправлено: **{stats.sent_year}**\nПолучено: **{stats.received_year}**",
            inline=False
        )
        
        embed.set_thumbnail(url=user.display_avatar.url)
        
        await inter.edit_original_response(embed=embed)


def setup(bot: commands.Bot, stats_service: StatsService):
    """
    Setup function for loading the cog.
    
    Args:
        bot: Discord bot instance
        stats_service: Stats service
    """
    bot.add_cog(StatsCog(bot, stats_service))
