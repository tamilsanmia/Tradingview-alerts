"""
Telegram Bot Handler
Handles sending messages to Telegram
"""

import logging
import requests
from typing import Optional

logger = logging.getLogger(__name__)


class TelegramBot:
    """Handle Telegram bot operations"""
    
    def __init__(self, token: str, chat_id: str):
        """
        Initialize Telegram bot
        
        Args:
            token: Telegram bot token from @BotFather
            chat_id: Telegram chat ID to send messages to
        """
        self.token = token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{token}"
        
        # Test connection
        self._test_connection()
    
    def _test_connection(self):
        """Test if the bot token is valid"""
        try:
            response = requests.get(f"{self.base_url}/getMe", timeout=10)
            if response.status_code == 200:
                bot_info = response.json()
                logger.info(f"Connected to Telegram bot: @{bot_info['result']['username']}")
            else:
                logger.warning(f"Failed to verify bot token: {response.status_code}")
        except Exception as e:
            logger.error(f"Error testing Telegram connection: {str(e)}")
    
    def send_message(self, message: str, parse_mode: str = "HTML", buttons: list = None) -> bool:
        """
        Send a message to the configured Telegram chat
        
        Args:
            message: Message text to send
            parse_mode: Message formatting mode (HTML or Markdown)
            buttons: Optional list of button rows for inline keyboard
                    Format: [[{"text": "Button 1", "url": "https://..."}, ...], ...]
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': parse_mode
            }
            
            # Add inline keyboard if buttons provided
            if buttons:
                payload['reply_markup'] = {
                    'inline_keyboard': buttons
                }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"Message sent successfully to chat {self.chat_id}")
                return True
            else:
                logger.error(f"Failed to send message: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending Telegram message: {str(e)}")
            return False
    
    def send_photo(self, photo_url: str, caption: Optional[str] = None) -> bool:
        """
        Send a photo to the configured Telegram chat
        
        Args:
            photo_url: URL of the photo to send
            caption: Optional caption for the photo
            
        Returns:
            True if photo sent successfully, False otherwise
        """
        try:
            url = f"{self.base_url}/sendPhoto"
            payload = {
                'chat_id': self.chat_id,
                'photo': photo_url
            }
            
            if caption:
                payload['caption'] = caption
                payload['parse_mode'] = 'HTML'
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"Photo sent successfully to chat {self.chat_id}")
                return True
            else:
                logger.error(f"Failed to send photo: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending photo: {str(e)}")
            return False
