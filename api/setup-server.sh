#!/bin/bash

# ============================================================
# Legal Ops Automation Engine API - Server Setup Script
# ============================================================
# This script sets up a fresh Ubuntu/Debian server with:
#   - Python 3.11+
#   - Tesseract OCR (for document processing)
#   - The API project from Git
#   - Systemd service for auto-start
#   - Nginx reverse proxy (optional)
#   - UFW firewall
# ============================================================

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_NAME="legal-ops-automation-engine_api"
APP_USER="apiuser"
APP_DIR="/opt/${APP_NAME}"
GIT_REPO="https://github.com/Aherobo1/legal-ops-automation-engine-.git"
PYTHON_VERSION="3.11"
PORT=5000

echo -e "${BLUE}"
echo "============================================================"
echo "   Legal Ops Automation Engine API - Server Setup"
echo "============================================================"
echo -e "${NC}"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root (use sudo)${NC}"
   exit 1
fi

# Detect OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    VERSION=$VERSION_ID
else
    echo -e "${RED}Cannot detect OS. This script supports Ubuntu/Debian.${NC}"
    exit 1
fi

echo -e "${GREEN}Detected OS: $OS $VERSION${NC}"

# ============================================================
# Step 1: Update System
# ============================================================
echo -e "\n${YELLOW}[1/9] Updating system packages...${NC}"
apt-get update -y
apt-get upgrade -y

# ============================================================
# Step 2: Install System Dependencies
# ============================================================
echo -e "\n${YELLOW}[2/9] Installing system dependencies...${NC}"
apt-get install -y \
    software-properties-common \
    build-essential \
    git \
    curl \
    wget \
    unzip \
    nginx \
    ufw \
    tesseract-ocr \
    tesseract-ocr-eng \
    libtesseract-dev \
    poppler-utils \
    libpoppler-cpp-dev \
    pkg-config

# ============================================================
# Step 3: Install Python 3.11+
# ============================================================
echo -e "\n${YELLOW}[3/9] Installing Python ${PYTHON_VERSION}...${NC}"

if [[ "$OS" == "ubuntu" ]]; then
    add-apt-repository ppa:deadsnakes/ppa -y
    apt-get update -y
fi

apt-get install -y \
    python${PYTHON_VERSION} \
    python${PYTHON_VERSION}-venv \
    python${PYTHON_VERSION}-dev \
    python3-pip

# Set Python 3.11 as default python3 if not already
update-alternatives --install /usr/bin/python3 python3 /usr/bin/python${PYTHON_VERSION} 1 || true

echo -e "${GREEN}Python version: $(python${PYTHON_VERSION} --version)${NC}"

# ============================================================
# Step 4: Create Application User
# ============================================================
echo -e "\n${YELLOW}[4/9] Creating application user...${NC}"

if id "${APP_USER}" &>/dev/null; then
    echo -e "${GREEN}User ${APP_USER} already exists${NC}"
else
    useradd -r -m -s /bin/bash ${APP_USER}
    echo -e "${GREEN}Created user: ${APP_USER}${NC}"
fi

# ============================================================
# Step 5: Clone Repository
# ============================================================
echo -e "\n${YELLOW}[5/9] Cloning repository...${NC}"

if [ -d "${APP_DIR}" ]; then
    echo -e "${YELLOW}Directory ${APP_DIR} exists. Pulling latest changes...${NC}"
    cd ${APP_DIR}
    sudo -u ${APP_USER} git pull origin main || true
else
    mkdir -p /opt
    git clone ${GIT_REPO} ${APP_DIR}
    chown -R ${APP_USER}:${APP_USER} ${APP_DIR}
fi

cd ${APP_DIR}
echo -e "${GREEN}Repository cloned to ${APP_DIR}${NC}"

# ============================================================
# Step 6: Setup Python Virtual Environment
# ============================================================
echo -e "\n${YELLOW}[6/9] Setting up Python virtual environment...${NC}"

sudo -u ${APP_USER} python${PYTHON_VERSION} -m venv ${APP_DIR}/venv
source ${APP_DIR}/venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r ${APP_DIR}/requirements.txt

echo -e "${GREEN}Python dependencies installed${NC}"

# ============================================================
# Step 7: Setup Environment Variables
# ============================================================
echo -e "\n${YELLOW}[7/9] Setting up environment file...${NC}"

if [ ! -f "${APP_DIR}/.env" ]; then
    cat > ${APP_DIR}/.env << 'EOF'
# ============================================================
# Guilmette Henderson API - Environment Configuration
# ============================================================
# IMPORTANT: Update these values with your actual API keys!
# ============================================================

FLASK_APP=api.py
FLASK_ENV=production
PORT=5000

# Gemini API Key (for document analysis)
# Get your key at: https://makersuite.google.com/app/apikey
GEMINI_API_KEY=your-gemini-api-key-here

# WiseTime API Configuration
WISETIME_API_KEY=your-wisetime-api-key-here
WISETIME_API_URL=https://wisetime.com/connect/api/tag
EOF

    chown ${APP_USER}:${APP_USER} ${APP_DIR}/.env
    chmod 600 ${APP_DIR}/.env
    echo -e "${GREEN}Created .env file at ${APP_DIR}/.env${NC}"
    echo -e "${RED}⚠️  IMPORTANT: Edit ${APP_DIR}/.env and add your API keys!${NC}"
else
    echo -e "${GREEN}.env file already exists${NC}"
fi

# Create uploads directory
mkdir -p ${APP_DIR}/uploads
chown ${APP_USER}:${APP_USER} ${APP_DIR}/uploads
chmod 755 ${APP_DIR}/uploads

# ============================================================
# Step 8: Setup Systemd Service
# ============================================================
echo -e "\n${YELLOW}[8/9] Setting up systemd service...${NC}"

cat > /etc/systemd/system/${APP_NAME}.service << EOF
[Unit]
Description=Guilmette Henderson Legal Tag Intelligence API
After=network.target

[Service]
Type=simple
User=${APP_USER}
Group=${APP_USER}
WorkingDirectory=${APP_DIR}
Environment="PATH=${APP_DIR}/venv/bin"
EnvironmentFile=${APP_DIR}/.env
ExecStart=${APP_DIR}/venv/bin/gunicorn api:app \\
    --bind 127.0.0.1:${PORT} \\
    --workers 2 \\
    --timeout 120 \\
    --access-logfile /var/log/${APP_NAME}/access.log \\
    --error-logfile /var/log/${APP_NAME}/error.log
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Create log directory
mkdir -p /var/log/${APP_NAME}
chown ${APP_USER}:${APP_USER} /var/log/${APP_NAME}

# Reload systemd and enable service
systemctl daemon-reload
systemctl enable ${APP_NAME}

echo -e "${GREEN}Systemd service created: ${APP_NAME}.service${NC}"

# ============================================================
# Step 9: Setup Nginx Reverse Proxy
# ============================================================
echo -e "\n${YELLOW}[9/9] Setting up Nginx reverse proxy...${NC}"

cat > /etc/nginx/sites-available/${APP_NAME} << EOF
server {
    listen 80;
    server_name _;  # Replace with your domain name if you have one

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

    # Swagger UI
    location /apidocs {
        proxy_pass http://127.0.0.1:${PORT}/apidocs;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
EOF

# Enable the site
ln -sf /etc/nginx/sites-available/${APP_NAME} /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
nginx -t

# Restart nginx
systemctl restart nginx
systemctl enable nginx

echo -e "${GREEN}Nginx configured as reverse proxy${NC}"

# ============================================================
# Setup UFW Firewall
# ============================================================
echo -e "\n${YELLOW}Setting up UFW firewall...${NC}"

ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw --force enable

echo -e "${GREEN}Firewall configured${NC}"

# ============================================================
# Start the Service
# ============================================================
echo -e "\n${YELLOW}Starting the API service...${NC}"
systemctl start ${APP_NAME} || echo -e "${RED}Service failed to start - check API keys in .env${NC}"

# ============================================================
# Summary
# ============================================================
echo -e "\n${BLUE}============================================================${NC}"
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""
echo -e "${YELLOW}IMPORTANT - Complete these steps:${NC}"
echo ""
echo -e "1. ${RED}Edit the .env file with your API keys:${NC}"
echo -e "   ${BLUE}sudo nano ${APP_DIR}/.env${NC}"
echo ""
echo -e "2. ${YELLOW}Restart the service after editing .env:${NC}"
echo -e "   ${BLUE}sudo systemctl restart ${APP_NAME}${NC}"
echo ""
echo -e "3. ${YELLOW}Check service status:${NC}"
echo -e "   ${BLUE}sudo systemctl status ${APP_NAME}${NC}"
echo ""
echo -e "4. ${YELLOW}View logs:${NC}"
echo -e "   ${BLUE}sudo tail -f /var/log/${APP_NAME}/error.log${NC}"
echo ""
echo -e "${BLUE}============================================================${NC}"
echo -e "${GREEN}API Endpoints:${NC}"
echo -e "  Health Check:     http://YOUR_SERVER_IP/"
echo -e "  Swagger Docs:     http://YOUR_SERVER_IP/apidocs/"
echo -e "  Process Matter:   POST http://YOUR_SERVER_IP/process-matter"
echo -e "  Process Document: POST http://YOUR_SERVER_IP/process-document"
echo -e "${BLUE}============================================================${NC}"
echo ""

# Quick test
echo -e "${YELLOW}Testing API...${NC}"
sleep 2
curl -s http://127.0.0.1:${PORT}/ && echo -e "\n${GREEN}✅ API is responding!${NC}" || echo -e "\n${RED}⚠️  API not responding yet - check .env and restart service${NC}"
