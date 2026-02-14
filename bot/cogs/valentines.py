"""Valentines cog for sending anonymous valentines."""

import disnake
from disnake.ext import commands

from bot.core.exceptions import ValentinesBotException
from bot.core.logger import logger
from bot.services.valentine_service import ValentineService


class ValentinesCog(commands.Cog):
    """Cog for sending valentines."""
    
    def __init__(self, bot: commands.Bot, valentine_service: ValentineService):
        """
        Initialize the valentines cog.
        
        Args:
            bot: Discord bot instance
            valentine_service: Valentine service
        """
        self.bot = bot
        self.valentine_service = valentine_service
    
    @commands.slash_command(name="send", description="Отправить анонимную валентинку")
    async def send(
        self,
        inter: disnake.ApplicationCommandInteraction,
        user: disnake.User = commands.Param(description="Получатель валентинки"),
        text: str = commands.Param(description="Текст вашего поздравления"),
        image: disnake.Attachment | None = commands.Param(
            default=None,
            description="Изображение (опционально)"
        ),
        color: str | None = commands.Param(
            default=None,
            description="Цвет полоски (название или HEX #RRGGBB)"
        )
    ):
        """
        Send an anonymous valentine.
        
        Args:
            inter: Discord interaction
            user: Recipient user
            text: Valentine message
            image: Optional image attachment
            color: Optional color string
        """
        # Defer response (file upload can take time)
        await inter.response.defer(ephemeral=True)
        
        try:
            # Delegate to service
            await self.valentine_service.send_valentine(
                sender=inter.author,
                receiver=user,
                message=text,
                image=image,
                color_str=color
            )
            
            # Success response
            await inter.edit_original_response(
                content="✅ Валентинка успешно отправлена!"
            )
            
        except ValentinesBotException as e:
            # Handle known bot exceptions
            await inter.edit_original_response(content=e.message)
            logger.info(f"Valentine send failed: {e.message} (user: {inter.author.id})")
        
        except Exception as e:
            # Handle unexpected errors
            await inter.edit_original_response(
                content="❌ Произошла непредвиденная ошибка при отправке валентинки."
            )
            logger.error(f"Unexpected error in send command: {e}", exc_info=True)


def setup(bot: commands.Bot, valentine_service: ValentineService):
    """
    Setup function for loading the cog.
    
    Args:
        bot: Discord bot instance
        valentine_service: Valentine service
    """
    bot.add_cog(ValentinesCog(bot, valentine_service))
