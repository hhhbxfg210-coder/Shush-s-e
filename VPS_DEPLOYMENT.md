# VPS Deployment Guide - Pulses Telegram Bot

This guide will help you deploy the Pulses Bot on a VPS (Virtual Private Server).

## Prerequisites

- VPS with Ubuntu 20.04+ or similar Linux distribution
- SSH access to your VPS
- MongoDB instance (local or cloud service like MongoDB Atlas)
- Telegram Bot Token (from @BotFather on Telegram)

## Step 1: Connect to Your VPS

```bash
ssh root@your_vps_ip_address
```

## Step 2: Update System

```bash
apt update && apt upgrade -y
```

## Step 3: Install Python and Dependencies

```bash
apt install -y python3 python3-pip python3-venv git
```

## Step 4: Install MongoDB (Optional - if running locally)

```bash
apt install -y mongodb
systemctl start mongodb
systemctl enable mongodb
```

Or use MongoDB Atlas (cloud): https://www.mongodb.com/cloud/atlas

## Step 5: Download and Extract Bot

```bash
cd /home
wget https://your-download-link/pulses_bot.zip
unzip pulses_bot.zip
cd pulses_bot
```

Or clone from Git:
```bash
git clone https://your-repo/pulses_bot.git
cd pulses_bot
```

## Step 6: Create Python Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

## Step 7: Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Step 8: Configure Environment

```bash
cp .env.example .env
nano .env
```

**Edit these fields:**
```
BOT_TOKEN=YOUR_BOT_TOKEN_HERE
ADMIN_ID=YOUR_TELEGRAM_ID
MONGODB_URI=mongodb://localhost:27017/pulses_bot
```

Save: `Ctrl+X`, then `Y`, then `Enter`

## Step 9: Run the Bot

### Option A: Direct Execution
```bash
python3 bot.py
```

### Option B: Using Screen (Recommended - keeps running after disconnect)
```bash
screen -S pulses_bot
python3 bot.py

# Detach: Ctrl+A, then D
# Reattach: screen -r pulses_bot
```

### Option C: Using Systemd Service (Best for production)

Create service file:
```bash
sudo nano /etc/systemd/system/pulses-bot.service
```

Add this content:
```ini
[Unit]
Description=Pulses Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home/pulses_bot
Environment="PATH=/home/pulses_bot/venv/bin"
ExecStart=/home/pulses_bot/venv/bin/python3 /home/pulses_bot/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable pulses-bot
sudo systemctl start pulses-bot
```

Check status:
```bash
sudo systemctl status pulses-bot
```

View logs:
```bash
sudo journalctl -u pulses-bot -f
```

## Step 10: Deploy PC Client

On each user's PC, they should run:

```bash
python3 pulse_client.py
```

Or set it to run on startup:

**Windows:**
- Create shortcut in `C:\Users\[Username]\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup`

**Linux:**
- Add to crontab: `@reboot python3 /path/to/pulse_client.py`

**macOS:**
- Create LaunchAgent in `~/Library/LaunchAgents/`

## Monitoring

### Check Bot Status
```bash
ps aux | grep python3
```

### View Bot Logs
```bash
tail -f bot.log
```

### Check MongoDB Connection
```bash
mongo
> show databases
> exit()
```

## Troubleshooting

### Bot not responding
```bash
# Check if process is running
ps aux | grep bot.py

# Check logs
tail -f bot.log

# Restart bot
sudo systemctl restart pulses-bot
```

### MongoDB connection error
```bash
# Check MongoDB status
sudo systemctl status mongodb

# Start MongoDB if stopped
sudo systemctl start mongodb

# Or use MongoDB Atlas connection string in .env
```

### Port already in use
```bash
# Find process using port
lsof -i :8000

# Kill process
kill -9 [PID]
```

## Security Best Practices

1. **Never commit .env file** — Keep bot token private
2. **Use firewall** — Only allow SSH and necessary ports
3. **Enable SSL/TLS** — If using web interface
4. **Regular backups** — Backup MongoDB data
5. **Monitor logs** — Check logs regularly for errors
6. **Update dependencies** — Keep packages updated

```bash
# Setup firewall
sudo ufw allow 22/tcp
sudo ufw enable
```

## Maintenance

### Update Bot
```bash
cd /home/pulses_bot
git pull origin main
pip install -r requirements.txt
sudo systemctl restart pulses-bot
```

### Backup Database
```bash
mongodump --out /backup/pulses_bot_backup
```

### Restore Database
```bash
mongorestore /backup/pulses_bot_backup
```

## Performance Optimization

### Increase File Descriptors
```bash
ulimit -n 65536
```

### Enable Swap (if low memory)
```bash
fallocate -l 2G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
```

## Support

For issues or questions, check:
- Bot logs: `tail -f bot.log`
- MongoDB logs: `sudo journalctl -u mongodb -f`
- Systemd logs: `sudo journalctl -u pulses-bot -f`

---

**Deployment Complete! Your Pulses Bot is now live on VPS.** 🚀
