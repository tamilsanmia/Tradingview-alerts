# TradingView Alerts to Telegram Bot

A lightweight webhook server that receives alerts from TradingView and forwards them to your Telegram chat. Perfect for staying updated on your trading signals without constantly checking TradingView.

## Features

- ✅ Receive TradingView webhook alerts
- 📱 Forward alerts to Telegram with rich formatting
- 🔒 Optional webhook security with bearer token authentication
- 🐳 Docker support for easy deployment
- 📝 Comprehensive logging
- 🧪 Built-in test endpoint

## Prerequisites

- Python 3.8+ (or Docker)
- A Telegram bot token (from [@BotFather](https://t.me/BotFather))
- Your Telegram chat ID
- A publicly accessible server or use [ngrok](https://ngrok.com/) for testing

## Quick Start

### 1. Get Your Telegram Bot Token

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot` and follow the instructions
3. Save the bot token you receive

### 2. Get Your Telegram Chat ID

1. Message your bot on Telegram
2. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
3. Look for the `"chat":{"id":` field in the response
4. Save this chat ID (it will be a number like `123456789`)

### 3. Setup the Application

#### Option A: Using Docker (Recommended)

```bash
# Clone or navigate to the project directory
cd Tradingview-alerts

# Copy the environment file
cp .env.example .env

# Edit .env with your credentials
nano .env

# Build and run with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f
```

#### Option B: Using Python Directly

```bash
# Clone or navigate to the project directory
cd Tradingview-alerts

# Create a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy the environment file
cp .env.example .env

# Edit .env with your credentials
nano .env

# Run the application
python app.py
```

### 4. Configure Your .env File

Edit the `.env` file with your credentials:

```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
WEBHOOK_SECRET=your_secret_token_here
PORT=5000
DEBUG=False
```

### 5. Test Your Bot

Send a test message to verify everything is working:

```bash
curl http://localhost:5000/test
```

You should receive a test message in your Telegram chat!

### 6. Expose Your Server

For TradingView to send webhooks, your server must be publicly accessible.

#### Option A: Using ngrok (for testing)

```bash
# Install ngrok from https://ngrok.com/
ngrok http 5000
```

Note the HTTPS URL provided by ngrok (e.g., `https://abc123.ngrok.io`)

#### Option B: Using a Cloud Server

Deploy to a cloud provider (AWS, DigitalOcean, Heroku, etc.) and note your server's public URL.

## Configure TradingView Alert

1. Open TradingView and create or edit an alert
2. In the alert settings, click on the **Notifications** tab
3. Enable **Webhook URL** and enter your webhook URL:
   ```
   https://your-server.com/webhook
   ```
   
4. Configure the alert message in JSON format:
   ```json
   {
     "ticker": "{{ticker}}",
     "action": "{{strategy.order.action}}",
     "price": "{{close}}",
     "time": "{{timenow}}",
     "message": "{{strategy.order.comment}}"
   }
   ```

5. If you configured a `WEBHOOK_SECRET`, add it as a header in TradingView:
   - Click on **Add header**
   - Name: `Authorization`
   - Value: `Bearer your_secret_token_here`

6. Create the alert and you're done!

## Alert Message Format

The bot will format alerts with emojis and clear labels:

```
🚨 TradingView Alert 🚨

📊 Symbol: BTCUSDT
🟢 Action: BUY
💰 Price: 45000
⏰ Time: 2024-01-15 10:30:00

📝 Message:
Entry signal triggered
```

## API Endpoints

### GET /
Health check endpoint

**Response:**
```json
{
  "status": "online",
  "service": "TradingView Alerts to Telegram",
  "timestamp": "2024-01-15T10:30:00"
}
```

### POST /webhook
Main webhook endpoint for receiving TradingView alerts

**Headers:**
- `Authorization: Bearer <your_secret>` (if WEBHOOK_SECRET is configured)

**Body:** JSON payload from TradingView

**Response:**
```json
{
  "status": "success",
  "message": "Alert sent to Telegram"
}
```

### GET|POST /test
Test endpoint to verify the bot is working

**Response:**
```json
{
  "status": "success",
  "message": "Test message sent to Telegram"
}
```

## Customization

### Custom Alert Formatting

Edit the `format_alert_message()` function in [app.py](app.py) to customize how alerts are displayed in Telegram.

### Adding More Features

You can extend the bot by:
- Adding database logging of alerts
- Implementing different chat IDs for different alert types
- Adding charts or technical indicators
- Implementing alert filters or conditions

## Troubleshooting

### Bot not receiving messages

1. Check your Telegram bot token is correct
2. Verify your chat ID is correct
3. Make sure you've messaged your bot at least once
4. Check the logs: `docker-compose logs -f` or `tail -f tradingview_alerts.log`

### Webhooks not working

1. Verify your server is publicly accessible
2. Check if the webhook URL in TradingView is correct
3. Test with: `curl -X POST -H "Content-Type: application/json" -d '{"test":"data"}' http://your-server.com/webhook`
4. Check if WEBHOOK_SECRET header matches (if configured)

### View Logs

```bash
# Docker
docker-compose logs -f

# Python
tail -f tradingview_alerts.log
```

## Security Best Practices

1. **Always use WEBHOOK_SECRET** in production to prevent unauthorized access
2. **Use HTTPS** for your webhook URL (required by TradingView)
3. **Don't commit .env file** to version control (already in .gitignore)
4. **Limit access** to your server with firewall rules
5. **Monitor logs** regularly for suspicious activity

## Deployment

### Deploy to a VPS (Ubuntu/Debian)

```bash
# Install Docker and Docker Compose
sudo apt update
sudo apt install docker.io docker-compose

# Clone your repository
git clone <your-repo-url>
cd Tradingview-alerts

# Setup environment
cp .env.example .env
nano .env

# Run with Docker
docker-compose up -d
```

### Using with Nginx Reverse Proxy

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Support

If you find this project helpful, consider:
- ⭐ Starring the repository
- 🐛 Reporting bugs
- 💡 Suggesting new features
- 📖 Improving documentation

## Disclaimer

This bot is for educational and informational purposes only. Always do your own research before making any trading decisions. The developers are not responsible for any financial losses incurred while using this software.
