"""
Configuration management for TradingView Alerts Bot
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration"""
    
    def __init__(self):
        """Initialize configuration from environment variables"""
        
        # Telegram settings (required)
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        # Webhook security (optional but recommended)
        self.webhook_secret = os.getenv('WEBHOOK_SECRET')
        
        # Server settings
        self.port = int(os.getenv('PORT', 5000))
        self.debug = os.getenv('DEBUG', 'False').lower() == 'true'
        
        # Validate required settings
        self._validate()
    
    def _validate(self):
        """Validate that required configuration is present"""
        errors = []
        
        if not self.telegram_token:
            errors.append("TELEGRAM_BOT_TOKEN is required")
        
        if not self.chat_id:
            errors.append("TELEGRAM_CHAT_ID is required")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
    
    def __repr__(self):
        """String representation of config (hiding sensitive data)"""
        return (
            f"Config(telegram_token={'*' * 8 if self.telegram_token else None}, "
            f"chat_id={self.chat_id}, "
            f"webhook_secret={'*' * 8 if self.webhook_secret else None}, "
            f"port={self.port}, debug={self.debug})"
        )
