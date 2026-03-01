#!/bin/bash

# SSL Certificate Renewal Script for TradingView Alerts
# This script renews the SSL certificate and reloads Nginx

set -e

echo "Renewing SSL certificate..."
docker-compose run --rm certbot renew

echo "Reloading Nginx..."
docker-compose exec nginx nginx -s reload

echo "✅ SSL certificate renewed and Nginx reloaded successfully!"
