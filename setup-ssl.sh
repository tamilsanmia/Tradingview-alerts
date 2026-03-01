#!/bin/bash

set -e

DOMAIN="tradingview.freqai.pro"
EMAIL="admin@freqai.pro"  # Change this to your email

echo "=========================================="
echo "SSL Setup for TradingView Alerts"
echo "Domain: $DOMAIN"
echo "=========================================="
echo ""

# Check if domain is provided
if [ -z "$DOMAIN" ]; then
    echo "Error: Domain not specified"
    exit 1
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p certbot/conf
mkdir -p certbot/www
mkdir -p nginx-logs

# Stop existing containers
echo "Stopping existing containers..."
docker-compose down

# Start services for certificate acquisition
echo "Starting services..."
docker-compose up -d tradingview-alerts nginx

echo ""
echo "Waiting for services to be ready..."
sleep 5

# Request SSL certificate
echo ""
echo "=========================================="
echo "Requesting SSL certificate from Let's Encrypt..."
echo "=========================================="
echo ""

docker-compose run --rm certbot certonly \
    --webroot \
    --webroot-path=/var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ SSL Certificate obtained successfully!"
    echo "=========================================="
    echo ""
    
    # Enable SSL configuration
    echo "Enabling SSL configuration..."
    docker exec tradingview-nginx sh -c "cp /etc/nginx/conf.d/default.conf /etc/nginx/conf.d/default.conf.backup"
    docker cp /root/Tradingview-alerts/nginx-ssl.conf tradingview-nginx:/etc/nginx/conf.d/default.conf
    
    # Test nginx configuration
    docker exec tradingview-nginx nginx -t
    
    # Reload nginx
    docker exec tradingview-nginx nginx -s reload
    
    echo ""
    echo "=========================================="
    echo "✅ Setup Complete!"
    echo "=========================================="
    echo ""
    echo "Your TradingView webhook URL:"
    echo "https://$DOMAIN/webhook"
    echo ""
    echo "Authorization Header:"
    echo "Authorization: Bearer lMq5hQf-9DmTeIZ3_3z20SzD62pqe2kVZMSyv1RxDn0"
    echo ""
    echo "Test your setup:"
    echo "curl https://$DOMAIN/test"
    echo ""
    
else
    echo ""
    echo "=========================================="
    echo "❌ Failed to obtain SSL certificate"
    echo "=========================================="
    echo ""
    echo "Please check:"
    echo "1. DNS A record for $DOMAIN points to this server IP"
    echo "2. Port 80 is accessible from the internet"
    echo "3. No firewall blocking port 80"
    echo ""
    echo "You can check DNS with: dig $DOMAIN +short"
    echo "You can check if port is open with: curl http://$DOMAIN"
    echo ""
    exit 1
fi
