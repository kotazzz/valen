"""Configuration service for managing settings.yaml."""

import asyncio
import os
from pathlib import Path
from typing import Any

import yaml

from bot.core.logger import logger


# Default configuration
DEFAULT_CONFIG = {
    "enabled": True,
    "target_channel_id": None,
    "default_color": 0x00FF00,
    "max_limit": 5,
    "admins": [],
    "bypass_users": []
}


class ConfigService:
    """Manages YAML configuration with atomic read/write operations."""
    
    def __init__(self, config_path: str = "data/settings.yaml"):
        """
        Initialize the config service.
        
        Args:
            config_path: Path to the YAML configuration file
        """
        self.config_path = Path(config_path)
        self._lock = asyncio.Lock()
        self._config: dict[str, Any] = {}
    
    async def load(self) -> dict[str, Any]:
        """
        Load configuration from YAML file.
        
        Returns:
            Configuration dictionary
        """
        async with self._lock:
            # Create default config if file doesn't exist
            if not self.config_path.exists():
                logger.info(f"Config file not found, creating default: {self.config_path}")
                await self._write_config(DEFAULT_CONFIG)
                self._config = DEFAULT_CONFIG.copy()
                return self._config
            
            # Read YAML file (blocking operation in thread)
            def _read_yaml() -> dict[str, Any]:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f) or {}
            
            self._config = await asyncio.to_thread(_read_yaml)
            logger.info(f"Configuration loaded from {self.config_path}")
            return self._config
    
    async def save(self, config: dict[str, Any]) -> None:
        """
        Save configuration to YAML file atomically.
        
        Args:
            config: Configuration dictionary to save
        """
        async with self._lock:
            await self._write_config(config)
            self._config = config.copy()
            logger.info(f"Configuration saved to {self.config_path}")
    
    async def _write_config(self, config: dict[str, Any]) -> None:
        """
        Write configuration to file atomically using temporary file.
        
        Args:
            config: Configuration to write
        """
        def _write_yaml() -> None:
            # Ensure parent directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write to temporary file
            tmp_path = self.config_path.with_suffix(".yaml.tmp")
            with open(tmp_path, "w", encoding="utf-8") as f:
                yaml.safe_dump(config, f, default_flow_style=False, allow_unicode=True)
            
            # Atomic replace (near-atomic on Windows)
            os.replace(tmp_path, self.config_path)
        
        await asyncio.to_thread(_write_yaml)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
        
        Returns:
            Configuration value or default
        """
        return self._config.get(key, default)
    
    async def set(self, key: str, value: Any) -> None:
        """
        Set configuration value and save.
        
        Args:
            key: Configuration key
            value: Value to set
        """
        async with self._lock:
            self._config[key] = value
            await self._write_config(self._config)
            logger.debug(f"Configuration updated: {key} = {value}")
    
    async def update_multiple(self, updates: dict[str, Any]) -> None:
        """
        Update multiple configuration values at once.
        
        Args:
            updates: Dictionary of key-value pairs to update
        """
        async with self._lock:
            self._config.update(updates)
            await self._write_config(self._config)
            logger.debug(f"Configuration updated: {list(updates.keys())}")
    
    @property
    def enabled(self) -> bool:
        """Check if bot is enabled."""
        return self.get("enabled", True)
    
    @property
    def target_channel_id(self) -> int | None:
        """Get target channel ID."""
        return self.get("target_channel_id")
    
    @property
    def default_color(self) -> int:
        """Get default embed color."""
        return self.get("default_color", 0x00FF00)
    
    @property
    def max_limit(self) -> int:
        """Get maximum send limit."""
        return self.get("max_limit", 5)
    
    @property
    def admins(self) -> list[int]:
        """Get list of admin user IDs."""
        return self.get("admins", [])
    
    @property
    def bypass_users(self) -> list[int]:
        """Get list of bypass user IDs."""
        return self.get("bypass_users", [])
