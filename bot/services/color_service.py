"""Color parsing service for valentine embeds."""

from bot.core.exceptions import InvalidColorError


# Color palette with Russian and English names
COLOR_PALETTE = {
    # English names
    "red": 0xE74C3C,
    "blue": 0x3498DB,
    "green": 0x2ECC71,
    "pink": 0xFF6B9A,
    "purple": 0x9B59B6,
    "cyan": 0x1ABC9C,
    "orange": 0xE67E22,
    "yellow": 0xF1C40F,
    "white": 0xECF0F1,
    "black": 0x2C3E50,
    
    # Russian names (mapped to same colors)
    "красный": 0xE74C3C,
    "синий": 0x3498DB,
    "голубой": 0x3498DB,
    "зеленый": 0x2ECC71,
    "зелёный": 0x2ECC71,
    "розовый": 0xFF6B9A,
    "фиолетовый": 0x9B59B6,
    "бирюзовый": 0x1ABC9C,
    "оранжевый": 0xE67E22,
    "желтый": 0xF1C40F,
    "жёлтый": 0xF1C40F,
    "белый": 0xECF0F1,
    "черный": 0x2C3E50,
    "чёрный": 0x2C3E50,
}


class ColorService:
    """Service for parsing color strings to integer values."""
    
    @staticmethod
    def parse(color_str: str) -> int:
        """
        Parse color string to integer.
        
        Supports:
        - Named colors (English and Russian)
        - Hex format: #RRGGBB or RRGGBB
        - Short hex: #RGB or RGB (expanded to RRGGBB)
        
        Args:
            color_str: Color string to parse
        
        Returns:
            Integer representation of the color
        
        Raises:
            InvalidColorError: If color format is invalid
        """
        # Normalize input
        color_input = color_str.strip().lower()
        
        # Try palette lookup
        if color_input in COLOR_PALETTE:
            return COLOR_PALETTE[color_input]
        
        # Try hex parsing
        # Remove # if present
        if color_input.startswith("#"):
            color_input = color_input[1:]
        
        # Expand 3-char hex to 6-char
        if len(color_input) == 3:
            color_input = "".join(c * 2 for c in color_input)
        
        # Validate hex format (6 characters)
        if len(color_input) == 6:
            try:
                return int(color_input, 16)
            except ValueError:
                pass
        
        # If we reach here, color format is invalid
        raise InvalidColorError(color_str)
    
    @staticmethod
    def get_palette() -> dict[str, int]:
        """
        Get the full color palette.
        
        Returns:
            Dictionary of color names to integer values
        """
        return COLOR_PALETTE.copy()
    
    @staticmethod
    def format_hex(color: int) -> str:
        """
        Format color integer as hex string.
        
        Args:
            color: Color as integer
        
        Returns:
            Hex string format (#RRGGBB)
        """
        return f"#{color:06X}"
