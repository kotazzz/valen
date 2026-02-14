"""Help cog with sections and pagination."""

import disnake
from disnake.ext import commands

from bot.core.logger import logger


class HelpSectionView(disnake.ui.View):
    """View for help sections pagination."""

    def __init__(self, sections: dict[str, str], cog: "HelpCog", timeout: float = 180.0):
        """
        Initialize help view with sections.

        Args:
            sections: Dictionary of section_name -> section_content
            cog: Reference to the HelpCog for calling methods
            timeout: Timeout in seconds
        """
        super().__init__(timeout=timeout)
        self.sections = sections
        self.section_names = list(sections.keys())
        self.cog = cog

        # Add section select menu
        options = [
            disnake.SelectOption(
                label=section_name,
                value=section_name,
                emoji="📖" if i == 0 else None
            )
            for i, section_name in enumerate(self.section_names)
        ]

        self.select_menu = disnake.ui.Select(
            placeholder="Выбери секцию помощи...",
            options=options,
            min_values=1,
            max_values=1
        )
        self.select_menu.callback = self.on_section_select
        self.add_item(self.select_menu)

    @disnake.ui.button(label="Как настроить", style=disnake.ButtonStyle.secondary)
    async def configure_button(self, button: disnake.ui.Button, inter: disnake.MessageInteraction):
        """Handle configure button."""
        await self.cog._show_configure(inter)

    async def on_section_select(self, inter: disnake.MessageInteraction):
        """Handle section selection."""
        section_name = inter.values[0]
        embed = self.create_embed(section_name)
        await inter.response.edit_message(embed=embed)

    def create_embed(self, section_name: str) -> disnake.Embed:
        """Create embed for a section."""
        content = self.sections.get(section_name, "Секция не найдена")

        embed = disnake.Embed(
            title=section_name,
            description=content,
            color=disnake.Color.purple()
        )
        embed.set_footer(text="Выбери другую секцию из меню ниже")
        return embed

    async def interaction_check(self, inter: disnake.MessageInteraction) -> bool:
        """Check if user can interact with this view."""
        return True


class HelpCog(commands.Cog):
    """Cog for help command."""

    def __init__(self, bot: commands.Bot):
        """
        Initialize help cog.

        Args:
            bot: Discord bot instance
        """
        self.bot = bot

    async def _get_command_ping(self, command_name: str) -> str | None:
        """
        Get command mention/ping.

        Args:
            command_name: Name of the command

        Returns:
            Command ping string like '</command:ID>' or None if not found
        """
        try:
            # Try to get from pending_application_commands first
            if hasattr(self.bot, 'pending_application_commands'):
                for cmd in self.bot.pending_application_commands:
                    if hasattr(cmd, 'name') and cmd.name == command_name:
                        return f"</{cmd.name}:{cmd.id}>"
            
            # Try fetching global commands
            commands_list = await self.bot.fetch_global_commands()
            for cmd in commands_list:
                if cmd.name == command_name:
                    return f"</{cmd.name}:{cmd.id}>"
            
            return None
        except Exception as e:
            logger.warning(f"Failed to get command ping for {command_name}: {e}")
            return None

    async def _get_all_commands_info(self) -> str:
        """
        Get all commands with their descriptions.

        Returns:
            Formatted string with all commands and descriptions
        """
        try:
            # Get all slash commands from bot
            commands_list = []
            
            # Try to get commands from pending_application_commands
            if hasattr(self.bot, 'pending_application_commands'):
                commands_list = list(self.bot.pending_application_commands)
            
            # If empty, try fetching global commands
            if not commands_list:
                commands_list = await self.bot.fetch_global_commands()
            
            if not commands_list:
                # Fallback: build from known commands
                return (
                    "\n**Валентинки**\n"
                    "  • </send:1472232611228422227> - Отправить анонимную валентинку\n\n"
                    "**Статистика**\n"
                    "  • </stats:1472232611228422228> - Статистика валентинок\n\n"
                    "**Настройки**\n"
                    "  • </settings:1472232611228422229> - Настройки бота\n\n"
                    "**Помощь**\n"
                    "  • </help:1472232611228422230> - Справка по боту"
                )

            # Group commands by category based on name prefix
            categories = {
                "Валентинки": [],
                "Настройки": [],
                "Статистика": [],
                "Помощь": [],
            }

            category_map = {
                "send": "Валентинки",
                "settings": "Настройки",
                "stats": "Статистика",
                "help": "Помощь",
            }

            for cmd in commands_list:
                cmd_name = cmd.name if hasattr(cmd, 'name') else str(cmd)
                cmd_id = cmd.id if hasattr(cmd, 'id') else "0"
                cmd_desc = cmd.description if hasattr(cmd, 'description') else "Нет описания"
                
                # Find category
                category = "Помощь"
                for prefix, cat in category_map.items():
                    if cmd_name.startswith(prefix):
                        category = cat
                        break

                categories[category].append({
                    'name': cmd_name,
                    'id': cmd_id,
                    'desc': cmd_desc
                })

            # Build description
            result = ""
            for category, cmds in categories.items():
                if cmds:
                    result += f"\n**{category}**\n"
                    for cmd in cmds:
                        if isinstance(cmd, dict):
                            ping = f"</{cmd['name']}:{cmd['id']}>"
                            desc = cmd['desc']
                        else:
                            ping = f"</{cmd.name}:{cmd.id}>"
                            desc = cmd.description or "Нет описания"
                        result += f"  • {ping} - {desc}\n"

            return result if result else self._get_fallback_commands_info()

        except Exception as e:
            logger.warning(f"Failed to get all commands info: {e}")
            return self._get_fallback_commands_info()

    def _get_fallback_commands_info(self) -> str:
        """Get fallback commands info when API fails."""
        return (
            "\n**Валентинки**\n"
            "  • `/send` - Отправить анонимную валентинку\n\n"
            "**Статистика**\n"
            "  • `/stats` - Статистика валентинок на сервере\n\n"
            "**Настройки**\n"
            "  • `/settings` - Настройки бота для администраторов\n\n"
            "**Помощь**\n"
            "  • `/help` - Справка по боту и командам"
        )

    async def _build_sections(self) -> dict[str, str]:
        """
        Build help sections.

        Returns:
            Dictionary mapping section names to their content
        """
        send_ping = await self._get_command_ping("send") or "`/send`"

        sections = {
            "👤 Пользователю": (
                f"Добро пожаловать в бот Anonymous Valentines!\n\n"
                f"Это сервис для отправки анонимных поздравлений в день Святого Валентина.\n\n"
                f"**Как отправить валентинку:**\n"
                f"Используй команду {send_ping} чтобы отправить подарок другому пользователю.\n\n"
                f"-# Подсказка: Отправитель остаётся анонимным, а получатель видит только ваше сообщение!"
            ),
            "🎨 Цвета": (
                f"При отправке валентинки можно выбрать цвет полоски:\n\n"
                f"**Доступные цвета:**\n"
                f"  • `red`, `crimson` - Красный\n"
                f"  • `pink`, `hotpink` - Розовый\n"
                f"  • `purple`, `violet` - Фиолетовый\n"
                f"  • `blue`, `skyblue` - Синий\n"
                f"  • `green`, `lime` - Зелёный\n"
                f"  • `gold`, `yellow` - Золотой\n"
                f"  • `orange` - Оранжевый\n\n"
                f"Или задай цвет напрямую в HEX формате: `#FF0000`\n\n"
                f"-# Если не указать цвет, будет выбран случайный"
            ),
            "📊 Статистика": (
                f"Проверь статистику валентинок на сервере и свою персональную статистику.\n\n"
                f"-# Статистика собирается анонимно и обновляется в реальном времени"
            ),
            "⚙️ Настройки": (
                f"Администраторы могут настроить параметры бота.\n\n"
                f"-# Доступны для владельца сервера"
            ),
        }

        return sections

    @commands.slash_command(name="help", description="Справка по боту и командам")
    async def help(self, inter: disnake.ApplicationCommandInteraction):
        """
        Show help with sections.

        Args:
            inter: Discord interaction
        """
        await inter.response.defer(ephemeral=True)

        try:
            sections = await self._build_sections()

            # Create initial embed for first section
            first_section = "👤 Пользователю"
            embed = disnake.Embed(
                title=first_section,
                description=sections[first_section],
                color=disnake.Color.purple()
            )
            embed.set_footer(text="Выбери другую секцию из меню ниже")

            # Create view
            view = HelpSectionView(sections, self)

            await inter.edit_original_response(embed=embed, view=view)

        except Exception as e:
            logger.error(f"Error in help command: {e}", exc_info=True)
            await inter.edit_original_response(
                content="❌ Ошибка при загрузке справки"
            )

    async def _show_configure(self, inter: disnake.MessageInteraction):
        """Show all commands configuration."""
        await inter.response.defer(ephemeral=True)

        try:
            commands_info = await self._get_all_commands_info()

            embed = disnake.Embed(
                title="Как настроить",
                description=(
                    f"**Все доступные команды:**\n{commands_info}\n\n"
                    f"-# Используй команды выше для управления ботом"
                ),
                color=disnake.Color.gold()
            )

            await inter.edit_original_response(embed=embed)

        except Exception as e:
            logger.error(f"Error in configure view: {e}", exc_info=True)
            await inter.edit_original_response(
                content="❌ Ошибка при загрузке информации о командах"
            )


def setup(bot: commands.Bot):
    """
    Setup function for loading the cog.

    Args:
        bot: Discord bot instance
    """
    bot.add_cog(HelpCog(bot))
