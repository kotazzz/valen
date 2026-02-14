"""Settings cog for bot configuration."""

import disnake
from disnake.ext import commands

from bot.config.config import ConfigService
from bot.core.exceptions import InvalidColorError, PermissionDeniedError
from bot.core.logger import logger
from bot.repositories.user_repo import UserLimitRepository
from bot.services.color_service import ColorService


class ConfirmationView(disnake.ui.View):
    """View for confirmation dialogs."""
    
    def __init__(self, timeout: float = 30.0):
        """
        Initialize confirmation view.
        
        Args:
            timeout: Timeout in seconds
        """
        super().__init__(timeout=timeout)
        self.confirmed = False
    
    @disnake.ui.button(label="Подтвердить", style=disnake.ButtonStyle.danger)
    async def confirm_button(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        """Handle confirmation button."""
        self.confirmed = True
        self.stop()
        await inter.response.defer()
    
    @disnake.ui.button(label="Отмена", style=disnake.ButtonStyle.secondary)
    async def cancel_button(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        """Handle cancel button."""
        self.confirmed = False
        self.stop()
        await inter.response.defer()


class SettingsPaginationView(disnake.ui.View):
    """View for paginated settings display."""
    
    def __init__(self, embeds: list[disnake.Embed], timeout: float = 180.0):
        """
        Initialize pagination view.
        
        Args:
            embeds: List of embeds to paginate
            timeout: Timeout in seconds
        """
        super().__init__(timeout=timeout)
        self.embeds = embeds
        self.current_page = 0
    
    @disnake.ui.button(label="◀ Назад", style=disnake.ButtonStyle.primary)
    async def prev_button(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        """Go to previous page."""
        self.current_page = (self.current_page - 1) % len(self.embeds)
        await inter.response.edit_message(embed=self.embeds[self.current_page])
    
    @disnake.ui.button(label="Вперед ▶", style=disnake.ButtonStyle.primary)
    async def next_button(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        """Go to next page."""
        self.current_page = (self.current_page + 1) % len(self.embeds)
        await inter.response.edit_message(embed=self.embeds[self.current_page])


class SettingsCog(commands.Cog):
    """Cog for bot settings management."""
    
    def __init__(
        self,
        bot: commands.Bot,
        config: ConfigService,
        user_repo: UserLimitRepository,
        color_service: ColorService,
        owner_id: int
    ):
        """
        Initialize the settings cog.
        
        Args:
            bot: Discord bot instance
            config: Configuration service
            user_repo: User limit repository
            color_service: Color parsing service
            owner_id: Bot owner's Discord ID
        """
        self.bot = bot
        self.config = config
        self.user_repo = user_repo
        self.color_service = color_service
        self.owner_id = owner_id
    
    def _check_admin(self, user_id: int) -> bool:
        """
        Check if user has admin permissions.
        
        Args:
            user_id: Discord user ID
        
        Returns:
            True if user is owner or admin
        """
        return user_id == self.owner_id or user_id in self.config.admins
    
    async def _ensure_admin(self, inter: disnake.ApplicationCommandInteraction) -> None:
        """
        Ensure user has admin permissions.
        
        Args:
            inter: Discord interaction
        
        Raises:
            PermissionDeniedError: If user lacks permissions
        """
        if not self._check_admin(inter.author.id):
            raise PermissionDeniedError()
    
    @commands.slash_command(name="settings", description="Управление настройками бота")
    async def settings(self, inter: disnake.ApplicationCommandInteraction):
        """Base settings command."""
        pass
    
    @settings.sub_command(name="view", description="Просмотр всех настроек")
    async def settings_view(self, inter: disnake.ApplicationCommandInteraction):
        """Display all settings with pagination."""
        await self._ensure_admin(inter)
        await inter.response.defer(ephemeral=True)
        
        # Page 1: Basic settings
        embed1 = disnake.Embed(
            title="⚙️ Настройки бота (1/3)",
            color=0x2ECC71
        )
        embed1.add_field(
            name="🔌 Статус",
            value="✅ Включен" if self.config.enabled else "❌ Выключен",
            inline=False
        )
        
        channel = self.bot.get_channel(self.config.target_channel_id) if self.config.target_channel_id else None
        embed1.add_field(
            name="📢 Целевой канал",
            value=channel.mention if channel else "Не установлен",
            inline=False
        )
        
        color_hex = self.color_service.format_hex(self.config.default_color)
        embed1.add_field(
            name="🎨 Цвет по умолчанию",
            value=f"{color_hex}",
            inline=False
        )
        
        embed1.add_field(
            name="📊 Глобальный лимит",
            value=f"{self.config.max_limit} валентинок на пользователя",
            inline=False
        )
        
        # Page 2: Admins
        embed2 = disnake.Embed(
            title="👥 Администраторы (2/3)",
            color=0x3498DB
        )
        
        admin_list = []
        for admin_id in self.config.admins:
            user = await self.bot.fetch_user(admin_id)
            admin_list.append(f"• {user.mention} (`{admin_id}`)")
        
        embed2.description = "\n".join(admin_list) if admin_list else "Нет дополнительных администраторов"
        
        # Page 3: Bypass users
        embed3 = disnake.Embed(
            title="🚀 Пользователи без лимитов (3/3)",
            color=0xE67E22
        )
        
        bypass_list = []
        for user_id in self.config.bypass_users:
            user = await self.bot.fetch_user(user_id)
            bypass_list.append(f"• {user.mention} (`{user_id}`)")
        
        embed3.description = "\n".join(bypass_list) if bypass_list else "Нет пользователей без лимитов"
        
        # Send with pagination
        view = SettingsPaginationView([embed1, embed2, embed3])
        await inter.edit_original_response(embed=embed1, view=view)
    
    @settings.sub_command(name="enable", description="Включить или выключить бота")
    async def settings_enable(
        self,
        inter: disnake.ApplicationCommandInteraction,
        action: str = commands.Param(choices=["enable", "disable"], description="Действие")
    ):
        """Enable or disable the bot."""
        await self._ensure_admin(inter)
        
        enabled = (action == "enable")
        await self.config.set("enabled", enabled)
        
        status = "✅ включен" if enabled else "❌ выключен"
        await inter.response.send_message(
            f"Бот {status}.",
            ephemeral=True
        )
        logger.info(f"Bot {'enabled' if enabled else 'disabled'} by {inter.author.id}")
    
    @settings.sub_command(name="channel", description="Установить канал для валентинок")
    async def settings_channel(
        self,
        inter: disnake.ApplicationCommandInteraction,
        channel: disnake.TextChannel | None = commands.Param(
            default=None,
            description="Канал для отправки валентинок"
        )
    ):
        """Set or view target channel."""
        await self._ensure_admin(inter)
        
        if channel is None:
            # Display current channel
            current_id = self.config.target_channel_id
            if current_id:
                current_channel = self.bot.get_channel(current_id)
                content = f"Текущий канал: {current_channel.mention if current_channel else 'Не найден'}"
            else:
                content = "Канал не установлен."
            
            await inter.response.send_message(content, ephemeral=True)
        else:
            # Set channel
            await self.config.set("target_channel_id", channel.id)
            await inter.response.send_message(
                f"Канал установлен: {channel.mention}",
                ephemeral=True
            )
            logger.info(f"Target channel set to {channel.id} by {inter.author.id}")
    
    @settings.sub_command(name="color", description="Установить цвет по умолчанию")
    async def settings_color(
        self,
        inter: disnake.ApplicationCommandInteraction,
        value: str | None = commands.Param(
            default=None,
            description="Цвет (название или HEX)"
        )
    ):
        """Set or view default color."""
        await self._ensure_admin(inter)
        
        if value is None:
            # Display current color
            color_hex = self.color_service.format_hex(self.config.default_color)
            await inter.response.send_message(
                f"Текущий цвет: {color_hex}",
                ephemeral=True
            )
        else:
            # Set color
            try:
                color = self.color_service.parse(value)
                await self.config.set("default_color", color)
                color_hex = self.color_service.format_hex(color)
                await inter.response.send_message(
                    f"Цвет установлен: {color_hex}",
                    ephemeral=True
                )
                logger.info(f"Default color set to {color_hex} by {inter.author.id}")
            except InvalidColorError as e:
                await inter.response.send_message(e.message, ephemeral=True)
    
    @settings.sub_command(name="admin", description="Добавить/удалить администратора")
    async def settings_admin(
        self,
        inter: disnake.ApplicationCommandInteraction,
        user: disnake.User | None = commands.Param(
            default=None,
            description="Пользователь"
        )
    ):
        """Toggle admin status for user."""
        await self._ensure_admin(inter)
        
        if user is None:
            # Display admin list
            admin_list = []
            for admin_id in self.config.admins:
                admin_user = await self.bot.fetch_user(admin_id)
                admin_list.append(f"• {admin_user.mention}")
            
            content = "**Администраторы:**\n" + "\n".join(admin_list) if admin_list else "Нет дополнительных администраторов."
            await inter.response.send_message(content, ephemeral=True)
        else:
            # Toggle admin
            admins = self.config.admins.copy()
            
            if user.id in admins:
                admins.remove(user.id)
                action = "удален из"
            else:
                admins.append(user.id)
                action = "добавлен в"
            
            await self.config.set("admins", admins)
            await inter.response.send_message(
                f"{user.mention} {action} список администраторов.",
                ephemeral=True
            )
            logger.info(f"Admin toggled: {user.id} by {inter.author.id}")
    
    @settings.sub_command_group(name="limit", description="Управление лимитами")
    async def settings_limit(self, inter: disnake.ApplicationCommandInteraction):
        """Limit management subgroup."""
        pass
    
    @settings_limit.sub_command(name="count", description="Установить глобальный лимит")
    async def settings_limit_count(
        self,
        inter: disnake.ApplicationCommandInteraction,
        value: int | None = commands.Param(
            default=None,
            description="Максимальное количество валентинок",
            ge=1
        )
    ):
        """Set or view global limit."""
        await self._ensure_admin(inter)
        
        if value is None:
            await inter.response.send_message(
                f"Текущий лимит: {self.config.max_limit} валентинок на пользователя.",
                ephemeral=True
            )
        else:
            await self.config.set("max_limit", value)
            await inter.response.send_message(
                f"Глобальный лимит установлен: {value} валентинок на пользователя.",
                ephemeral=True
            )
            logger.info(f"Global limit set to {value} by {inter.author.id}")
    
    @settings_limit.sub_command(name="bypass", description="Добавить/удалить из списка без лимитов")
    async def settings_limit_bypass(
        self,
        inter: disnake.ApplicationCommandInteraction,
        user: disnake.User | None = commands.Param(
            default=None,
            description="Пользователь"
        )
    ):
        """Toggle bypass status for user."""
        await self._ensure_admin(inter)
        
        if user is None:
            # Display bypass list
            bypass_list = []
            for user_id in self.config.bypass_users:
                bypass_user = await self.bot.fetch_user(user_id)
                bypass_list.append(f"• {bypass_user.mention}")
            
            content = "**Пользователи без лимитов:**\n" + "\n".join(bypass_list) if bypass_list else "Нет пользователей без лимитов."
            await inter.response.send_message(content, ephemeral=True)
        else:
            # Toggle bypass
            bypass_users = self.config.bypass_users.copy()
            
            if user.id in bypass_users:
                bypass_users.remove(user.id)
                action = "удален из"
            else:
                bypass_users.append(user.id)
                action = "добавлен в"
            
            await self.config.set("bypass_users", bypass_users)
            await inter.response.send_message(
                f"{user.mention} {action} список пользователей без лимитов.",
                ephemeral=True
            )
            logger.info(f"Bypass toggled: {user.id} by {inter.author.id}")
    
    @settings_limit.sub_command(name="get", description="Узнать количество отправленных валентинок")
    async def settings_limit_get(
        self,
        inter: disnake.ApplicationCommandInteraction,
        user: disnake.User = commands.Param(description="Пользователь")
    ):
        """Get sent count for user."""
        await self._ensure_admin(inter)
        
        sent_count = await self.user_repo.get_sent_count(user.id)
        max_limit = self.config.max_limit
        
        await inter.response.send_message(
            f"**{user.display_name}** отправил валентинок: {sent_count}/{max_limit}",
            ephemeral=True
        )
    
    @settings_limit.sub_command(name="reset", description="Сбросить лимит пользователя")
    async def settings_limit_reset(
        self,
        inter: disnake.ApplicationCommandInteraction,
        user: disnake.User | None = commands.Param(
            default=None,
            description="Пользователь (пусто = сброс для всех)"
        )
    ):
        """Reset limit for user or all users."""
        await self._ensure_admin(inter)
        
        if user is not None:
            # Reset specific user
            await self.user_repo.reset_limit(user.id)
            await inter.response.send_message(
                f"Лимит сброшен для {user.mention}.",
                ephemeral=True
            )
            logger.info(f"Limit reset for {user.id} by {inter.author.id}")
        else:
            # Global reset with confirmation
            embed = disnake.Embed(
                title="⚠️ Подтверждение действия",
                description=(
                    "Вы уверены, что хотите сбросить лимиты **ВСЕМ** пользователям?\n\n"
                    "Это действие нельзя отменить."
                ),
                color=0xE74C3C
            )
            
            view = ConfirmationView(timeout=30.0)
            await inter.response.send_message(embed=embed, view=view, ephemeral=True)
            
            # Wait for response
            await view.wait()
            
            if view.confirmed:
                count = await self.user_repo.reset_all_limits()
                await inter.edit_original_response(
                    content=f"✅ Лимиты сброшены для всех пользователей (затронуто: {count}).",
                    embed=None,
                    view=None
                )
                logger.info(f"Global limit reset by {inter.author.id}")
            else:
                await inter.edit_original_response(
                    content="❌ Действие отменено.",
                    embed=None,
                    view=None
                )
    
    @commands.Cog.listener("on_slash_command_error")
    async def on_command_error(
        self,
        inter: disnake.ApplicationCommandInteraction,
        error: commands.CommandError
    ):
        """Handle command errors."""
        if isinstance(error, commands.CommandInvokeError):
            original = error.original
            
            if isinstance(original, PermissionDeniedError):
                if not inter.response.is_done():
                    await inter.response.send_message(original.message, ephemeral=True)
                else:
                    await inter.edit_original_response(content=original.message)


def setup(
    bot: commands.Bot,
    config: ConfigService,
    user_repo: UserLimitRepository,
    color_service: ColorService,
    owner_id: int
):
    """
    Setup function for loading the cog.
    
    Args:
        bot: Discord bot instance
        config: Configuration service
        user_repo: User limit repository
        color_service: Color parsing service
        owner_id: Bot owner's Discord ID
    """
    bot.add_cog(SettingsCog(bot, config, user_repo, color_service, owner_id))
