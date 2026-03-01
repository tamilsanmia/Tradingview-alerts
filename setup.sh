#!/bin/bash

# TradingView Alerts to Telegram Bot - Setup Script
# This script helps you set up the bot quickly

set -e

echo "=================================="
echo "TradingView Alerts to Telegram Bot"
echo "=================================="
echo ""

# Check if .env exists
if [ -f .env ]; then
    read -p ".env file already exists. Do you want to overwrite it? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled. Using existing .env file."
        exit 0
    fi
fi

# Copy .env.example to .env
cp .env.example .env
echo "✓ Created .env file"

# Guide user through configuration
echo ""
echo "Please provide the following information:"
echo ""

# Telegram Bot Token
read -p "Enter your Telegram Bot Token (from @BotFather): " bot_token
if [ -z "$bot_token" ]; then
    echo "Error: Bot token cannot be empty"
    exit 1
fi
sed -i "s/your_telegram_bot_token_here/$bot_token/" .env
echo "✓ Bot token configured"

# Telegram Chat ID
read -p "Enter your Telegram Chat ID: " chat_id
if [ -z "$chat_id" ]; then
    echo "Error: Chat ID cannot be empty"
    exit 1
fi
sed -i "s/your_telegram_chat_id_here/$chat_id/" .env
echo "✓ Chat ID configured"

# Webhook Secret (optional)
read -p "Enter a webhook secret (optional, press Enter to skip): " webhook_secret
if [ ! -z "$webhook_secret" ]; then
    sed -i "s/your_webhook_secret_here/$webhook_secret/" .env
    echo "✓ Webhook secret configured"
fi

# Port
read -p "Enter the port to run on (default: 5000): " port
if [ ! -z "$port" ]; then
    sed -i "s/PORT=5000/PORT=$port/" .env
    echo "✓ Port configured"
fi

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Your .env file has been configured."
echo ""
echo "Next steps:"
echo ""
echo "1. Start the bot:"
echo "   - With Docker: docker-compose up -d"
echo "   - With Python: python3 app.py"
echo ""
echo "2. Test the bot:"
echo "   curl http://localhost:5000/test"
echo ""
echo "3. Configure TradingView webhook:"
echo "   Use your public URL: https://your-domain.com/webhook"
echo ""
echo "For more information, check the README.md file."
echo ""
