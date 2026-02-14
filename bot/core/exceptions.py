"""Custom exceptions for the Valentines bot."""


class ValentinesBotException(Exception):
    """Base exception for all bot-related errors."""
    
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class BotDisabledError(ValentinesBotException):
    """Raised when attempting to send a valentine while the bot is disabled."""
    
    def __init__(self):
        super().__init__("❌ Бот временно отключен. Отправка валентинок недоступна.")


class SelfSendError(ValentinesBotException):
    """Raised when user tries to send a valentine to themselves."""
    
    def __init__(self):
        super().__init__("❌ Нельзя отправить валентинку самому себе!")


class BotTargetError(ValentinesBotException):
    """Raised when user tries to send a valentine to a bot."""
    
    def __init__(self):
        super().__init__("❌ Нельзя отправлять валентинки ботам!")


class ConfigurationError(ValentinesBotException):
    """Raised when bot configuration is incomplete or invalid."""
    
    def __init__(self, detail: str = "Канал для отправки валентинок не настроен"):
        super().__init__(f"⚙️ Ошибка конфигурации: {detail}")


class LimitExceededError(ValentinesBotException):
    """Raised when user exceeds their valentine sending limit."""
    
    def __init__(self, current: int, maximum: int):
        super().__init__(
            f"📊 Вы достигли лимита отправок валентинок!\n"
            f"Отправлено: {current}/{maximum}"
        )


class CooldownError(ValentinesBotException):
    """Raised when user tries to send another valentine during cooldown period."""
    
    def __init__(self, hours: int = 72):
        super().__init__(
            f"⏰ Вы уже отправляли валентинку этому пользователю!\n"
            f"Повторная отправка возможна через {hours} часов."
        )


class InvalidColorError(ValentinesBotException):
    """Raised when an invalid color value is provided."""
    
    def __init__(self, color_input: str):
        super().__init__(
            f"🎨 Неверный формат цвета: `{color_input}`\n"
            f"Используйте название (например, 'розовый') или HEX (#FF6B9A)"
        )


class FileTooLargeError(ValentinesBotException):
    """Raised when uploaded file exceeds size limit."""
    
    def __init__(self, size_mb: float, max_mb: int = 8):
        super().__init__(
            f"📁 Файл слишком большой: {size_mb:.1f} МБ\n"
            f"Максимальный размер: {max_mb} МБ"
        )


class PermissionDeniedError(ValentinesBotException):
    """Raised when user lacks permission for an action."""
    
    def __init__(self):
        super().__init__("🔒 У вас нет прав для выполнения этой команды.")
