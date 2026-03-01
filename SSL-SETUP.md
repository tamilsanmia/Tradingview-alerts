# SSL Setup for TradingView Alerts with Domain

This guide explains how to set up SSL/HTTPS for your TradingView alerts bot using your domain: **tradingview.freqai.pro**

## Prerequisites

Before starting, ensure:

1. ✅ Your domain `tradingview.freqai.pro` DNS A record points to your server IP: `161.97.98.120`
2. ✅ Ports 80 and 443 are open and accessible from the internet
3. ✅ Docker and Docker Compose are installed

## Quick Setup

### Step 1: Verify DNS Configuration

Check if your domain points to this server:

```bash
dig tradingview.freqai.pro +short
```

It should return: `161.97.98.120`

### Step 2: Run the SSL Setup Script

```bash
cd /root/Tradingview-alerts
chmod +x setup-ssl.sh renew-ssl.sh
./setup-ssl.sh
```

The script will:
- Create necessary directories
- Start the services
- Request an SSL certificate from Let's Encrypt
- Configure Nginx with SSL
- Restart everything with HTTPS enabled

### Step 3: Verify Setup

Test your HTTPS endpoint:

```bash
curl https://tradingview.freqai.pro/test
```

You should receive a success response and a test message in Telegram!

## Your Webhook URL

Once SSL is set up, use this in TradingView:

**Webhook URL:**
```
https://tradingview.freqai.pro/webhook
```

**Authorization Header:**
```
Authorization: Bearer lMq5hQf-9DmTeIZ3_3z20SzD62pqe2kVZMSyv1RxDn0
```

**Example Alert Message (JSON):**
```json
{
  "ticker": "{{ticker}}",
  "action": "{{strategy.order.action}}",
  "price": "{{close}}",
  "time": "{{timenow}}",
  "message": "Alert triggered"
}
```

## SSL Certificate Renewal

SSL certificates from Let's Encrypt are valid for 90 days. The certbot container automatically renews them every 12 hours.

To manually renew:

```bash
./renew-ssl.sh
```

## Troubleshooting

### Certificate Request Failed

If SSL certificate request fails:

1. **Check DNS:** Ensure `tradingview.freqai.pro` points to `161.97.98.120`
   ```bash
   dig tradingview.freqai.pro +short
   ```

2. **Check Port 80 is accessible:**
   ```bash
   curl http://tradingview.freqai.pro
   ```

3. **Check firewall:**
   ```bash
   sudo ufw status
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   ```

4. **View logs:**
   ```bash
   docker-compose logs nginx
   docker-compose logs certbot
   ```

### Port Conflicts

If you see "port already in use" errors:

1. Check what's using ports 80/443:
   ```bash
   sudo lsof -i :80
   sudo lsof -i :443
   ```

2. You may need to stop other services or adjust port mappings

### Test Without SSL First

If you want to test without SSL first:

```bash
# Access via HTTP on port 81
curl http://161.97.98.120:81/test
```

## Manual Setup Steps

If the automatic script doesn't work, here are the manual steps:

### 1. Start Initial Services

```bash
docker-compose up -d tradingview-alerts nginx
```

### 2. Request Certificate

```bash
docker-compose run --rm certbot certonly \
    --webroot \
    --webroot-path=/var/www/certbot \
    --email your-email@example.com \
    --agree-tos \
    --no-eff-email \
    -d tradingview.freqai.pro
```

### 3. Enable SSL Configuration

```bash
docker exec tradingview-nginx sh -c "rm -f /etc/nginx/conf.d/default.conf"
docker exec tradingview-nginx sh -c "cp /etc/nginx/conf.d/tradingview-ssl.conf.disabled /etc/nginx/conf.d/default.conf"
```

### 4. Update Ports in docker-compose.yml

Change:
```yaml
ports:
  - "81:81"
  - "8443:443"
```

To:
```yaml
ports:
  - "80:80"
  - "443:443"
```

### 5. Restart Services

```bash
docker-compose down
docker-compose up -d
```

## Managing Services

```bash
# View logs
docker-compose logs -f

# View only Nginx logs
docker-compose logs -f nginx

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

## Architecture

```
Internet
    ↓
Nginx (port 80/443)
    ↓
tradingview-alerts-bot (port 5001)
    ↓
Telegram API
```

## Security Notes

- SSL certificates are automatically renewed by certbot
- All traffic is encrypted with TLS 1.2/1.3
- Security headers are configured in Nginx
- Webhook secret token prevents unauthorized access
- All logs are rotated to prevent disk space issues

## Support

If you encounter issues:

1. Check logs: `docker-compose logs -f`
2. Verify DNS: `dig tradingview.freqai.pro +short`
3. Test connectivity: `curl http://tradingview.freqai.pro`
4. Check firewall: `sudo ufw status`
