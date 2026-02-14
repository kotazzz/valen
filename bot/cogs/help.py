"""Help cog with interactive command reference."""

import disnake
from disnake.ext import commands


class HelpSelectView(disnake.ui.View):
    """View for help section selection."""
    
    def __init__(self, bot: commands.Bot, owner_id: int, timeout: float = 180.0):
        """
        Initialize help select view.
        
        Args:
            bot: Discord bot instance
            owner_id: Bot owner's ID
            timeout: Timeout in seconds
        """
        super().__init__(timeout=timeout)
        self.bot = bot
        self.owner_id = owner_id
    
    def _get_user_section(self) -> tuple[str, str]:
        """
        Get user help section with command mentions.
        
        Returns:
            Tuple of (title, content)
        """
        # Get send command mention
        send_mention = "</send:0>"
        for cmd in self.bot.walk_commands():
            if cmd.name == "send":
                if hasattr(cmd, 'mention'):
                    send_mention = cmd.mention
                elif hasattr(cmd, 'id'):
                    send_mention = f"</send:{cmd.id}>"
                break
        
        title = "📬 Как отправить валентинку"
        content = f"""Используй команду {send_mention} для отправки анонимной валентинки!

**Параметры:**
• **user** — получатель валентинки
• **text** — твое поздравление (обязательно)
• **image** — картинка (опционально)
• **color** — цвет полоски (опционально)

**Примеры цветов:**
`red`, `blue`, `green`, `pink`, `purple`, `cyan`, `orange`, `yellow`, `white`, `black`
или HEX: `#FF0000`, `#0FF` (будет расширен до `#00FF00`)

-# Валентинка будет отправлена анонимно, отправитель не раскроется 💌"""
        
        return title, content
    
    def _get_admin_section(self) -> tuple[str, str]:
        """
        Get admin help section with command mentions.
        
        Returns:
            Tuple of (title, content)
        """
        # Find settings and stats commands for mention
        settings_mention = "</settings:0>"
        stats_mention = "</stats:0>"
        
        for cmd in self.bot.walk_commands():
            if cmd.name == "settings":
                if hasattr(cmd, 'mention'):
                    settings_mention = cmd.mention
                elif hasattr(cmd, 'id'):
                    settings_mention = f"</settings:{cmd.id}>"
            elif cmd.name == "stats":
                if hasattr(cmd, 'mention'):
                    stats_mention = cmd.mention
                elif hasattr(cmd, 'id'):
                    stats_mention = f"</stats:{cmd.id}>"
        
        title = "⚙️ Админские команды"
        content = f"""{settings_mention} — управление ботом
• **enable** — включить/отключить отправку валентинок
• **channel** — просмотр или установка канала
• **color** — установка цвета по умолчанию
• **admin** — добавить/удалить администратора
• **limit count** — установить глобальный лимит
• **limit bypass** — исключить пользователя из лимитов
• **limit get** — просмотр счетчика валентинок пользователя
• **limit reset** — сброс счетчика (одного или всех)
• **view** — полный просмотр настроек (с пагинацией)

{stats_mention} — статистика
• **global** — общая статистика отправок (по умолчанию)
• **user** — статистика конкретного пользователя

-# Эти команды доступны только владельцу и администраторам"""
        
        return title, content
    
    def _get_stats_section(self) -> tuple[str, str]:
        """
        Get stats help section.
        
        Returns:
            Tuple of (title, content)
        """
        title = "📊 Статистика"
        content = """**/stats** — просмотр статистики отправок

**Глобальная статистика:**
Используй `/stats global` для просмотра общего количества валентинок за разные периоды:
• За последний час
• За 24 часа
• За 30 дней
• За год

**Статистика пользователя:**
Используй `/stats user @пользователь` для просмотра статистики конкретного пользователя:
• Сколько отправил за разные периоды
• Сколько получил за разные периоды

-# Эта команда доступна всем"""
        
        return title, content
    
    def _create_embed(self, title: str, content: str) -> disnake.Embed:
        """
        Create an embed for help section.
        
        Args:
            title: Section title
            content: Section content
        
        Returns:
            Embed object
        """
        embed = disnake.Embed(
            title=title,
            description=content,
            color=disnake.Color.blurple()
        )
        embed.set_footer(text="Anonymous Valentines Bot")
        return embed
    
    @disnake.ui.string_select(
        placeholder="Выбери раздел помощи...",
        options=[
            disnake.SelectOption(
                label="Пользователь",
                value="user",
                description="Как отправить валентинку",
                emoji="📬"
            ),
            disnake.SelectOption(
                label="Администратор",
                value="admin",
                description="Админские команды",
                emoji="⚙️"
            ),
            disnake.SelectOption(
                label="Статистика",
                value="stats",
                description="Команды статистики",
                emoji="📊"
            ),
        ]
    )
    async def help_select(
        self,
        select: disnake.ui.StringSelect,
        inter: disnake.MessageInteraction
    ):
        """Handle help section selection."""
        selected = select.values[0]
        
        if selected == "user":
            title, content = self._get_user_section()
        elif selected == "admin":
            title, content = self._get_admin_section()
        elif selected == "stats":
            title, content = self._get_stats_section()
        else:
            title, content = self._get_user_section()
        
        embed = self._create_embed(title, content)
        await inter.response.edit_message(embed=embed, view=self)


class HelpCog(commands.Cog):
    """Cog for help command."""
    
    def __init__(self, bot: commands.Bot, owner_id: int):
        """
        Initialize the help cog.
        
        Args:
            bot: Discord bot instance
            owner_id: Bot owner's ID
        """
        self.bot = bot
        self.owner_id = owner_id
    
    @commands.slash_command(name="help", description="Справка по командам бота")
    async def help(self, inter: disnake.ApplicationCommandInteraction):
        """
        Show help with interactive command reference.
        
        Args:
            inter: Discord interaction
        """
        view = HelpSelectView(self.bot, self.owner_id)
        
        # Show user section by default
        title, content = view._get_user_section()
        embed = view._create_embed(title, content)
        
        await inter.response.send_message(embed=embed, view=view, ephemeral=False)


def setup(bot: commands.Bot, owner_id: int):
    """
    Load the help cog.
    
    Args:
        bot: Discord bot instance
        owner_id: Bot owner's ID
    """
    bot.add_cog(HelpCog(bot, owner_id))
