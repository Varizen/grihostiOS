# RFQ System Deployment Guide
**Production Deployment for 173 Ullon STFL RFQ Portal**

**Version:** 1.0  
**Date:** December 19, 2026  
**Status:** Ready for Deployment

---

## 📋 Pre-Deployment Checklist

- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created and configured
- [ ] SMTP credentials verified (test email sent)
- [ ] SSL certificate obtained
- [ ] Domain name configured
- [ ] Backup strategy in place
- [ ] Monitoring tools set up
- [ ] Logs directory created

---

## 🚀 Deployment Steps

### Step 1: Prepare Server

```bash
# SSH into server
ssh user@your-server.com

# Create application directory
mkdir -p /var/www/rfq-system
cd /var/www/rfq-system

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Clone/copy files
# (Copy all .py files and rfq-portal.html)

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy and edit environment file
cp .env.example .env
nano .env

# Key settings to update:
# - SMTP_EMAIL and SMTP_PASSWORD
# - ADMIN_TOKEN (strong random string)
# - CORS_ORIGINS (your domain)
# - DATABASE_URL (if using database)
```

### Step 3: Create Directory Structure

```bash
# Create necessary directories
mkdir -p logs
mkdir -p rfq_packages
mkdir -p rfq_packages/submissions

# Set permissions
chmod 755 logs rfq_packages

# Create symlink for uploads (optional)
ln -s /var/www/rfq-system/rfq_packages /srv/http/rfq/downloads
```

### Step 4: Test Email Configuration

```bash
# Test SMTP connection
python3 -c "
import smtplib
import os
from dotenv import load_dotenv

load_dotenv()

try:
    server = smtplib.SMTP(os.getenv('SMTP_SERVER'), int(os.getenv('SMTP_PORT')))
    server.starttls()
    server.login(os.getenv('SMTP_EMAIL'), os.getenv('SMTP_PASSWORD'))
    print('✅ SMTP Connection Successful')
    server.quit()
except Exception as e:
    print(f'❌ SMTP Error: {e}')
"
```

### Step 5: Run Development Server (Test)

```bash
# Start Flask development server
python rfq_backend.py

# Test endpoints
curl http://localhost:5000/health

# Keep running for 30 seconds to verify no errors
# Then CTRL+C to stop
```

### Step 6: Set Up Production Server (Gunicorn)

```bash
# Install gunicorn (already in requirements.txt)
pip install gunicorn

# Test gunicorn startup
gunicorn -w 4 -b 0.0.0.0:5000 --timeout 300 rfq_backend:app

# Should see: "Listening at: http://0.0.0.0:5000"
# Press CTRL+C to stop
```

### Step 7: Configure Nginx Reverse Proxy

Create `/etc/nginx/sites-available/rfq-system`:

```nginx
# HTTP redirect to HTTPS
server {
    listen 80;
    server_name rfq.grihosti.xyz;
    return 301 https://$server_name$request_uri;
}

# HTTPS server
server {
    listen 443 ssl http2;
    server_name rfq.grihosti.xyz;

    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/rfq.grihosti.xyz/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/rfq.grihosti.xyz/privkey.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;

    # Root for static files
    root /srv/http/rfq;

    # Serve portal HTML
    location / {
        try_files $uri /rfq-portal.html;
    }

    # Proxy API requests to gunicorn
    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Serve RFQ packages
    location /downloads/ {
        alias /var/www/rfq-system/rfq_packages/;
        internal; # Can only be accessed via X-Accel-Redirect
    }

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/rfq-system /etc/nginx/sites-enabled/
sudo nginx -t  # Test config
sudo systemctl restart nginx
```

### Step 8: Obtain SSL Certificate (Let's Encrypt)

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot certonly --nginx -d rfq.grihosti.xyz

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### Step 9: Create Systemd Service

Create `/etc/systemd/system/rfq-system.service`:

```ini
[Unit]
Description=RFQ System Flask Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/rfq-system
Environment="PATH=/var/www/rfq-system/venv/bin"
EnvironmentFile=/var/www/rfq-system/.env
ExecStart=/var/www/rfq-system/venv/bin/gunicorn \
    -w 4 \
    -b 127.0.0.1:5000 \
    --timeout 300 \
    --access-logfile /var/www/rfq-system/logs/access.log \
    --error-logfile /var/www/rfq-system/logs/error.log \
    rfq_backend:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable rfq-system
sudo systemctl start rfq-system
sudo systemctl status rfq-system
```

### Step 10: Set Up Monitoring

```bash
# Install monitoring tools
sudo apt install curl

# Create health check script
cat > /usr/local/bin/check-rfq.sh << 'EOF'
#!/bin/bash
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/health)
if [ "$response" != "200" ]; then
    echo "RFQ system health check failed: $response"
    sudo systemctl restart rfq-system
    mail -s "RFQ System Alert" admin@grihosti.xyz <<< "System restarted due to health check failure"
fi
EOF

chmod +x /usr/local/bin/check-rfq.sh

# Add to crontab
(crontab -l 2>/dev/null; echo "*/5 * * * * /usr/local/bin/check-rfq.sh") | crontab -
```

### Step 11: Set Up Log Rotation

Create `/etc/logrotate.d/rfq-system`:

```
/var/www/rfq-system/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload rfq-system > /dev/null 2>&1 || true
    endscript
}
```

---

## 🔐 Security Hardening

### 1. File Permissions

```bash
# Secure directories
chmod 750 /var/www/rfq-system
chmod 750 /var/www/rfq-system/logs
chmod 750 /var/www/rfq-system/rfq_packages

# Protect .env file
chmod 600 /var/www/rfq-system/.env

# Allow web server to read (but not write)
chown -R www-data:www-data /var/www/rfq-system
```

### 2. Firewall Rules

```bash
# Allow only necessary ports
sudo ufw enable
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw deny incoming   # Block everything else
```

### 3. Rate Limiting (Nginx)

Add to nginx config:
```nginx
# Rate limiting
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
limit_req_zone $http_x_forwarded_for zone=email_limit:10m rate=1r/m;

location /api/rfq/generate {
    limit_req zone=email_limit burst=5 nodelay;
    proxy_pass http://127.0.0.1:5000;
}
```

### 4. Security Headers

Already configured in nginx config above. Verify:
```bash
curl -I https://rfq.grihostiOS.bd
# Should show Strict-Transport-Security, X-Content-Type-Options, etc.
```

---

## 📊 Backup Strategy

### 1. Daily Submissions Backup

```bash
# Create backup script
cat > /usr/local/bin/backup-rfq.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y-%m-%d)
BACKUP_DIR="/backups/rfq-system"
mkdir -p $BACKUP_DIR

# Backup submissions
cp /var/www/rfq-system/rfq_packages/submissions.json $BACKUP_DIR/submissions-$DATE.json

# Backup database (if using)
# mysqldump rfq_db > $BACKUP_DIR/db-$DATE.sql

# Keep only last 30 days
find $BACKUP_DIR -type f -mtime +30 -delete

echo "Backup completed: $DATE"
EOF

chmod +x /usr/local/bin/backup-rfq.sh

# Schedule daily backup
(crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/backup-rfq.sh") | crontab -
```

### 2. Cloud Backup (AWS S3)

```bash
# Install AWS CLI
sudo apt install awscli

# Configure AWS credentials
aws configure

# Create backup script with S3 upload
cat > /usr/local/bin/backup-rfq-s3.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y-%m-%d)
S3_BUCKET="s3://grihosti-rfq-backups"

# Upload to S3
aws s3 cp /var/www/rfq-system/rfq_packages/submissions.json \
    $S3_BUCKET/submissions-$DATE.json

echo "S3 backup completed: $DATE"
EOF

chmod +x /usr/local/bin/backup-rfq-s3.sh
```

---

## 🧪 Testing After Deployment

### 1. Health Check

```bash
curl https://rfq.grihosti.xyz/health
# Expected: 200 OK
```

### 2. Portal Access

```bash
# Visit in browser
https://rfq.grihosti.xyz/

# Should see:
# - Clean white portal
# - Email form
# - Acknowledgment checkboxes
```

### 3. Email Test

```bash
# Submit test request
curl -X POST https://rfq.grihosti.xyz/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Test Company",
    "contact": "Test User",
    "email": "test@example.com",
    "phone": "+8801712345678",
    "role": "director"
  }'

# Check email for download link
```

### 4. Download Test

```bash
# Extract token from email link
# Then download PDF
curl -o test.pdf "https://rfq.grihosti.xyz/api/rfq/download?token=..."

# Verify PDF contains QR codes
# (Use collusion_detector.py to analyze)
```

### 5. Admin Dashboard

```bash
# View submissions
curl -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  https://rfq.grihosti.xyz/api/admin/submissions

# Should return JSON list of submissions
```

---

## 🚨 Monitoring & Alerts

### 1. Application Errors

```bash
# View error log
tail -f /var/www/rfq-system/logs/error.log

# Common issues:
# - SMTP authentication error → check .env
# - Disk full → check disk space
# - Memory issues → check gunicorn workers
```

### 2. System Resources

```bash
# Check disk space
df -h /var/www/rfq-system

# Check memory
free -m

# Check CPU
top -b -n 1 | head -20
```

### 3. Email Delivery

```bash
# Check if emails are being sent
grep "Email sent" /var/www/rfq-system/logs/access.log | wc -l

# Check bounce rate
grep "Failed to send email" /var/www/rfq-system/logs/error.log
```

---

## 🔄 Scaling Up

### 1. Multiple Gunicorn Workers

```bash
# Edit systemd service, increase -w flag
-w 8  # Instead of -w 4
```

### 2. Load Balancer Setup

```nginx
# Add upstream block
upstream rfq_backend {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
    server 127.0.0.1:5003;
}

# Use in proxy_pass
proxy_pass http://rfq_backend;
```

### 3. Database Migration

Replace JSON submissions with PostgreSQL:

```python
# In rfq_backend.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
db.init_app(app)
```

---

## 📞 Troubleshooting

### "Connection refused" on /api/rfq/generate

```bash
# Check if gunicorn is running
sudo systemctl status rfq-system

# If not running, check errors
sudo systemctl start rfq-system
sudo journalctl -u rfq-system -n 50

# Check port 5000 is listening
netstat -tlnp | grep 5000
```

### Emails not sending

```bash
# Check SMTP credentials
python3 << 'EOF'
import smtplib
import os
from dotenv import load_dotenv
load_dotenv()

try:
    server = smtplib.SMTP(os.getenv('SMTP_SERVER'), int(os.getenv('SMTP_PORT')))
    server.starttls()
    server.login(os.getenv('SMTP_EMAIL'), os.getenv('SMTP_PASSWORD'))
    print("✅ SMTP OK")
except Exception as e:
    print(f"❌ Error: {e}")
EOF

# Check error log
tail -50 /var/www/rfq-system/logs/error.log
```

### High Memory Usage

```bash
# Check process memory
ps aux | grep gunicorn

# Reduce workers if needed
# Edit /etc/systemd/system/rfq-system.service
# Change: -w 4 to -w 2
```

---

## ✅ Deployment Checklist

Before going live:

- [ ] All endpoints tested and working
- [ ] Emails sending successfully
- [ ] SSL certificate installed
- [ ] Firewall configured
- [ ] Backups running
- [ ] Monitoring alerts set up
- [ ] Error logging working
- [ ] Admin dashboard accessible
- [ ] Rate limiting working
- [ ] Load testing completed
- [ ] Security audit passed
- [ ] Documentation reviewed
- [ ] Support team trained

---

## 📞 Post-Deployment Support

### Daily Tasks
- Monitor error logs
- Check submission count
- Verify emails sent

### Weekly Tasks
- Review security logs
- Check disk usage
- Analyze submission patterns
- Run collusion detector

### Monthly Tasks
- Security audit
- Performance review
- Backup verification
- Update certificates

---

**Deployment Date:** ___________  
**Deployed By:** ___________  
**Production URL:** https://rfq.grihosti.xyz  
**Admin Contact:** rfq@grihosti.xyz  

---

**Status:** ✅ READY FOR DEPLOYMENT
