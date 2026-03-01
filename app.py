#!/usr/bin/env python3
"""
TradingView Alerts to Telegram Bot
Receives webhook alerts from TradingView and forwards them to Telegram
"""

import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from telegram_handler import TelegramBot
from config import Config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tradingview_alerts.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
config = Config()

# Initialize Telegram bot
telegram_bot = TelegramBot(config.telegram_token, config.chat_id)


@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'service': 'TradingView Alerts to Telegram',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/webhook', methods=['POST', 'GET'])
def webhook():
    """
    Main webhook endpoint to receive TradingView alerts
    Expects JSON payload from TradingView
    Supports authentication via:
    - Authorization header: "Bearer <token>"
    - URL parameter: ?token=<token>
    """
    try:
        # Verify security token if configured
        if config.webhook_secret:
            # Check Authorization header
            auth_header = request.headers.get('Authorization')
            # Check URL parameter
            url_token = request.args.get('token')
            
            # Verify token from either source
            is_authorized = False
            if auth_header and auth_header == f"Bearer {config.webhook_secret}":
                is_authorized = True
            elif url_token and url_token == config.webhook_secret:
                is_authorized = True
            
            if not is_authorized:
                logger.warning(f"Unauthorized webhook attempt from {request.remote_addr}")
                return jsonify({'error': 'Unauthorized'}), 401
        
        # Get the alert data - handle both JSON and plain text
        data = None
        
        # Try to get JSON data (force=True ignores Content-Type header)
        try:
            data = request.get_json(force=True, silent=True)
        except:
            pass
        
        # If no JSON, try form data or raw data
        if not data:
            if request.form:
                data = request.form.to_dict()
            elif request.data:
                try:
                    import json
                    data = json.loads(request.data.decode('utf-8'))
                except:
                    # Handle plain text messages
                    plain_text = request.data.decode('utf-8').strip()
                    if plain_text:
                        data = {
                            'message': plain_text,
                            'ticker': 'N/A',
                            'action': 'ALERT',
                            'price': 'N/A',
                            'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        }
                        logger.info(f"Received plain text alert: {plain_text}")
        
        if not data:
            logger.error(f"No data received. Content-Type: {request.content_type}, Data: {request.data}")
            return jsonify({'error': 'No data received'}), 400
        
        logger.info(f"Received alert: {data}")

        # Format the alert message
        message, buttons = format_alert_message(data)

        # Send to Telegram (unchanged)
        success = telegram_bot.send_message(message, buttons=buttons)

        # Send alert to Next.js frontend
        try:
            import requests
            nextjs_url = os.environ.get('NEXTJS_ALERT_URL', 'http://localhost:3000/api/alerts')
            alert_payload = {
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'raw_data': data
            }
            resp = requests.post(nextjs_url, json=alert_payload, timeout=5)
            logger.info(f"Sent alert to Next.js frontend: {resp.status_code} {resp.text}")
        except Exception as e:
            logger.error(f"Failed to send alert to Next.js frontend: {str(e)}")

        if success:
            logger.info("Alert successfully sent to Telegram and Next.js frontend")
            return jsonify({'status': 'success', 'message': 'Alert sent to Telegram and Next.js frontend'}), 200
        else:
            logger.error("Failed to send alert to Telegram")
            return jsonify({'status': 'error', 'message': 'Failed to send to Telegram'}), 500
            
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


def format_alert_message(data):
    """
    Format the alert data into a readable Telegram message with hyperlinks and buttons
    
    Args:
        data: Dictionary containing alert data from TradingView
        
    Returns:
        Tuple of (formatted message string, buttons for inline keyboard)
    """
    # Common TradingView alert fields
    symbol = data.get('ticker', data.get('symbol', 'N/A'))
    price = data.get('close', data.get('price', 'N/A'))
    action = data.get('action', data.get('strategy.order.action', 'N/A'))
    time = data.get('time', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    # Extract base symbol for links (remove .P suffix if present)
    base_symbol = symbol.replace('.P', '').replace('USDT', '') if symbol != 'N/A' else 'N/A'
    binance_symbol = f"{base_symbol}USDT" if base_symbol != 'N/A' else 'BTCUSDT'
    
    # Determine alert emoji based on action
    is_buy = action.upper() in ['BUY', 'LONG'] if action != 'N/A' else False
    alert_emoji = "🟢" if is_buy else "🔴" if action.upper() in ['SELL', 'SHORT'] else "🚨"
    
    # Build message
    message_parts = [f"{alert_emoji} <b>TradingView Alert</b> {alert_emoji}\n"]
    
    # Add symbol with hyperlinks if available
    if symbol != 'N/A':
        tradingview_link = f"https://www.tradingview.com/chart/?symbol=BINANCE:{symbol}"
        binance_link = f"https://www.binance.com/en/futures/{binance_symbol}"
        message_parts.append(f"📊 <b>Symbol:</b> <a href='{tradingview_link}'>{symbol}</a> | <a href='{binance_link}'>Binance</a>")
    
    # Add action if available
    if action != 'N/A':
        action_emoji = "🟢" if action.upper() in ['BUY', 'LONG'] else "🔴" if action.upper() in ['SELL', 'SHORT'] else "⚪"
        message_parts.append(f"{action_emoji} <b>Action:</b> {action.upper()}")
    
    # Add price if available
    if price != 'N/A':
        message_parts.append(f"💰 <b>Price:</b> {price}")
    
    # Add time
    message_parts.append(f"⏰ <b>Time:</b> {time}")
    
    # Add any custom message from TradingView
    if 'message' in data:
        message_parts.append(f"\n📝 <b>Message:</b>\n{data['message']}")
    
    # Add any additional fields not yet covered
    excluded_keys = {'ticker', 'symbol', 'close', 'price', 'action', 'strategy.order.action', 'time', 'message'}
    additional_data = {k: v for k, v in data.items() if k not in excluded_keys}
    
    if additional_data:
        message_parts.append("\n📋 <b>Additional Data:</b>")
        for key, value in additional_data.items():
            message_parts.append(f"  • {key}: {value}")
    
    # Create inline keyboard buttons
    buttons = []
    if symbol != 'N/A':
        tradingview_link = f"https://www.tradingview.com/chart/?symbol=BINANCE:{symbol}"
        binance_link = f"https://www.binance.com/en/futures/{binance_symbol}"
        buttons.append([
            {"text": "📊 TradingView", "url": tradingview_link},
            {"text": "💹 Binance", "url": binance_link}
        ])
    
    message_text = "\n\n\n".join(message_parts)
    return message_text, buttons


@app.route('/test', methods=['GET', 'POST'])
def test():
    """Test endpoint to verify the bot is working"""
    try:
        test_message = "✅ Test message from TradingView Alerts Bot\n\nBot is working correctly!"
        success = telegram_bot.send_message(test_message)
        
        if success:
            return jsonify({'status': 'success', 'message': 'Test message sent to Telegram'}), 200
        else:
            return jsonify({'status': 'error', 'message': 'Failed to send test message'}), 500
    except Exception as e:
        logger.error(f"Error in test endpoint: {str(e)}")
        return jsonify({'error': str(e)}), 500


def send_startup_notification():
    """Send notification when bot starts"""
    try:
        startup_message = (
            "✅ <b>Bot Started</b>\n\n"
            f"🤖 TradingView Alerts Bot is now online\n"
            f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"🔌 Port: {config.port}\n\n"
            "Ready to receive TradingView alerts!"
        )
        telegram_bot.send_message(startup_message)
        logger.info("Startup notification sent to Telegram")
    except Exception as e:
        logger.error(f"Failed to send startup notification: {str(e)}")


def send_shutdown_notification():
    """Send notification when bot stops"""
    try:
        shutdown_message = (
            "⛔ <b>Bot Stopped</b>\n\n"
            f"🤖 TradingView Alerts Bot is shutting down\n"
            f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            "Bot is now offline."
        )
        telegram_bot.send_message(shutdown_message)
        logger.info("Shutdown notification sent to Telegram")
    except Exception as e:
        logger.error(f"Failed to send shutdown notification: {str(e)}")


if __name__ == '__main__':
    import signal
    import sys
    
    def signal_handler(sig, frame):
        """Handle shutdown signals"""
        logger.info("Shutdown signal received")
        send_shutdown_notification()
        sys.exit(0)
    
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Run the Flask app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting TradingView Alerts server on port {port}")
    logger.info(f"Telegram chat ID: {config.chat_id}")
    
    # Send startup notification
    send_startup_notification()
    
    try:
        app.run(
            host='0.0.0.0',
            port=port,
            debug=debug
        )
    except Exception as e:
        logger.error(f"Error running server: {str(e)}")
        send_shutdown_notification()
        raise
