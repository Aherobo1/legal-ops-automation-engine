#!/bin/bash

# ============================================================
# Legal Ops Automation Engine API - SSL Setup Script
# ============================================================
# This script configures:
#   - Nginx for domain: guil.manaknightdigital.com
#   - SSL certificate via Certbot (Let's Encrypt)
#   - Auto-renewal of SSL certificate
# ============================================================
# Run this AFTER setup-server.sh has completed
# ============================================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
DOMAIN="guil.manaknightdigital.com"
APP_NAME="legal-ops-automation-engine_api"
PORT=5000
EMAIL=""  # Will prompt for this

echo -e "${BLUE}"
echo "============================================================"
echo "   SSL Setup for ${DOMAIN}"
echo "============================================================"
echo -e "${NC}"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root (use sudo)${NC}"
   exit 1
fi

# ============================================================
# Step 1: Verify DNS is pointing to this server
# ============================================================
echo -e "\n${YELLOW}[1/5] Verifying DNS configuration...${NC}"

SERVER_IP=$(curl -s ifconfig.me || curl -s icanhazip.com)
DNS_IP=$(dig +short ${DOMAIN} | head -n1)

echo -e "  Server IP: ${GREEN}${SERVER_IP}${NC}"
echo -e "  DNS A Record: ${GREEN}${DNS_IP}${NC}"

if [ "$SERVER_IP" != "$DNS_IP" ]; then
    echo -e "${YELLOW}⚠️  Warning: DNS may not be fully propagated yet.${NC}"
    echo -e "${YELLOW}   Server IP: ${SERVER_IP}${NC}"
    echo -e "${YELLOW}   DNS resolves to: ${DNS_IP}${NC}"
    read -p "Continue anyway? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${RED}Aborted. Wait for DNS propagation and try again.${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ DNS is correctly pointing to this server${NC}"
fi

# ============================================================
# Step 2: Get email for SSL certificate
# ============================================================
echo -e "\n${YELLOW}[2/5] SSL Certificate Configuration${NC}"

read -p "Enter your email for SSL certificate notifications: " EMAIL

if [[ ! "$EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]]; then
    echo -e "${RED}Invalid email format. Please run the script again.${NC}"
    exit 1
fi

echo -e "${GREEN}Email: ${EMAIL}${NC}"

# ============================================================
# Step 3: Install Certbot
# ============================================================
echo -e "\n${YELLOW}[3/5] Installing Certbot...${NC}"

apt-get update -y
apt-get install -y certbot python3-certbot-nginx

echo -e "${GREEN}✅ Certbot installed${NC}"

# ============================================================
# Step 4: Update Nginx Configuration for Domain
# ============================================================
echo -e "\n${YELLOW}[4/5] Configuring Nginx for ${DOMAIN}...${NC}"

cat > /etc/nginx/sites-available/${APP_NAME} << EOF
server {
    listen 80;
    listen [::]:80;
    server_name ${DOMAIN};

    # Allow large file uploads (up to 25MB)
    client_max_body_size 25M;

    location / {
        proxy_pass http://127.0.0.1:${PORT};
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
        proxy_read_timeout 120s;
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
    }
}
EOF

# Test nginx configuration
nginx -t

# Reload nginx
systemctl reload nginx

echo -e "${GREEN}✅ Nginx configured for ${DOMAIN}${NC}"

# ============================================================
# Step 5: Obtain SSL Certificate
# ============================================================
echo -e "\n${YELLOW}[5/5] Obtaining SSL certificate from Let's Encrypt...${NC}"

certbot --nginx \
    -d ${DOMAIN} \
    --non-interactive \
    --agree-tos \
    --email ${EMAIL} \
    --redirect

echo -e "${GREEN}✅ SSL certificate installed${NC}"

# ============================================================
# Setup Auto-Renewal
# ============================================================
echo -e "\n${YELLOW}Setting up automatic certificate renewal...${NC}"

# Test renewal
certbot renew --dry-run

# Add cron job for renewal (certbot usually adds this automatically, but let's make sure)
if ! crontab -l 2>/dev/null | grep -q "certbot renew"; then
    (crontab -l 2>/dev/null; echo "0 3 * * * /usr/bin/certbot renew --quiet --post-hook 'systemctl reload nginx'") | crontab -
    echo -e "${GREEN}✅ Auto-renewal cron job added${NC}"
else
    echo -e "${GREEN}✅ Auto-renewal already configured${NC}"
fi

# ============================================================
# Verify SSL
# ============================================================
echo -e "\n${YELLOW}Verifying SSL configuration...${NC}"
sleep 2

if curl -s -o /dev/null -w "%{http_code}" https://${DOMAIN}/ | grep -q "200\|301\|302"; then
    echo -e "${GREEN}✅ HTTPS is working!${NC}"
else
    echo -e "${YELLOW}⚠️  Could not verify HTTPS - may need a moment to propagate${NC}"
fi

# ============================================================
# Summary
# ============================================================
echo -e "\n${BLUE}============================================================${NC}"
echo -e "${GREEN}✅ SSL Setup Complete!${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""
echo -e "${GREEN}Your API is now available at:${NC}"
echo ""
echo -e "  ${BLUE}https://${DOMAIN}/${NC}"
echo -e "  ${BLUE}https://${DOMAIN}/apidocs/${NC}  (Swagger UI)"
echo ""
echo -e "${YELLOW}API Endpoints:${NC}"
echo -e "  POST https://${DOMAIN}/process-matter"
echo -e "  POST https://${DOMAIN}/process-document"
echo ""
echo -e "${GREEN}SSL Certificate Info:${NC}"
echo -e "  Certificate auto-renews every 60-90 days"
echo -e "  Renewal check runs daily at 3 AM"
echo ""
echo -e "${YELLOW}Useful Commands:${NC}"
echo -e "  ${BLUE}sudo certbot certificates${NC}     - View certificate details"
echo -e "  ${BLUE}sudo certbot renew --dry-run${NC}  - Test renewal"
echo -e "  ${BLUE}sudo nginx -t${NC}                 - Test nginx config"
echo ""
echo -e "${BLUE}============================================================${NC}"

# Quick test
echo -e "\n${YELLOW}Testing HTTPS endpoint...${NC}"
curl -s https://${DOMAIN}/ && echo -e "\n${GREEN}✅ API is responding over HTTPS!${NC}" || echo -e "\n${YELLOW}⚠️  Test the URL manually in your browser${NC}"
