# Pulses Telegram Bot

A comprehensive remote PC control platform accessible through Telegram with 130+ features including user management, subscription system, and advanced PC control capabilities.

## Features

### Core Features
- **User Management** — Registration, approval, banning, role-based access
- **Subscription System** — Free, Basic, Pro plans with flexible billing
- **Points & Rewards** — Leaderboard, referral bonuses, point transactions
- **Activity Logging** — Complete audit trail of all commands and actions
- **Broadcast Messaging** — Send messages to all users or filtered segments

### PC Control Features
- **Desktop Control** — Take screenshots, monitor display
- **File Management** — Browse, upload, download files
- **Application Control** — Launch, close, list running apps
- **Mouse & Keyboard** — Remote mouse movement, clicking, typing
- **System Information** — CPU, memory, disk, uptime monitoring
- **Audio Control** — System audio capture and playback
- **Clipboard Management** — Get/set clipboard content
- **Power Commands** — Shutdown, restart, sleep, lock screen

### Admin Features
- **User Approval** — Approve/deny pending registrations
- **Ban Management** — Ban/unban users
- **Subscription Management** — Assign plans, extend expiry
- **Redeem Keys** — Generate and manage subscription keys
- **Admin Dashboard** — View stats, activity, and system health
- **Broadcast** — Send messages to users
- **Logs** — View and search activity logs

### Security Features
- **Role-Based Access Control** — Owner, Admin, User roles
- **Server-Side Validation** — All commands validated on server
- **Activity Logging** — Complete audit trail
- **User Status Management** — Pending, Approved, Banned, Suspended
- **Session Management** — Secure user sessions

## Installation

### Prerequisites
- Python 3.8+
- MongoDB (local or cloud)
- Telegram Bot Token (from @BotFather)
- pip (Python package manager)

### Setup Steps

1. **Clone or Extract the Project**
   ```bash
   cd pulses_bot
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   ```bash
   cp .env.example .env
   ```

4. **Edit .env File**
   ```bash
   # Add your configuration
   BOT_TOKEN=your_telegram_bot_token
   ADMIN_ID=your_telegram_id
   MONGODB_URI=mongodb://localhost:27017/pulses_bot
   ```

5. **Start MongoDB** (if running locally)
   ```bash
   mongod
   ```

6. **Run the Bot**
   ```bash
   python bot.py
   ```

## Usage

### For Users

1. **Start the Bot**
   - Open Telegram and search for your bot
   - Send `/start` to begin

2. **Register**
   - Click "Register" button
   - Wait for admin approval

3. **Connect Your PC**
   - Download `pulse_client.py`
   - Run: `python pulse_client.py`
   - Enter your credentials when prompted

4. **Use PC Control Commands**
   - `/pcs` — List your registered PCs
   - `/desktop [pc_id]` — Take screenshot
   - `/files [pc_id]` — Browse files
   - `/apps [pc_id]` — List running apps
   - `/sysinfo [pc_id]` — System information

### For Admins

1. **Access Admin Panel**
   - Send `/admin` in Telegram

2. **Manage Users**
   - Approve pending registrations
   - Ban/unban users
   - Assign subscription plans

3. **Manage Subscriptions**
   - Create redeem keys
   - View active subscriptions
   - Extend expiry dates

4. **Send Broadcasts**
   - Compose messages
   - Send to all users or filtered groups

5. **View Logs**
   - Search activity logs
   - Filter by user, command, date

## Command Reference

### User Commands
| Command | Description |
|---------|-------------|
| `/start` | Start the bot |
| `/help` | Show help message |
| `/profile` | View your profile |
| `/subscription` | Check subscription status |
| `/points` | View your points |
| `/pcs` | List your registered PCs |
| `/settings` | Manage preferences |

### PC Control Commands
| Command | Description |
|---------|-------------|
| `/desktop [pc_id]` | Take desktop screenshot |
| `/files [pc_id] [path]` | Browse files |
| `/apps [pc_id]` | List running applications |
| `/mouse [pc_id] [x] [y]` | Move mouse |
| `/keyboard [pc_id] [text]` | Type text |
| `/screenshot [pc_id]` | Capture screen |
| `/sysinfo [pc_id]` | Get system information |
| `/power [pc_id] [action]` | Power control |

### Admin Commands
| Command | Description |
|---------|-------------|
| `/admin` | Admin panel |
| `/users` | Manage users |
| `/approve [user_id]` | Approve pending user |
| `/ban [user_id]` | Ban user |
| `/unban [user_id]` | Unban user |
| `/broadcast [message]` | Send broadcast |
| `/logs` | View activity logs |

## Database Schema

### Collections
- **users** — User accounts and profiles
- **pcs** — Registered PC clients
- **subscriptions** — Active subscriptions
- **redeem_keys** — Subscription redeem keys
- **activity_logs** — Command and action logs
- **points_transactions** — Point transactions
- **broadcast_messages** — Broadcast history
- **notification_settings** — User notification preferences

## Architecture

```
Pulses Bot
├── bot.py              # Main Telegram bot
├── pulse_client.py     # PC client for remote control
├── database.py         # MongoDB handler
├── models.py           # Data models
├── requirements.txt    # Python dependencies
└── .env.example        # Environment template
```

## Configuration

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram bot token | `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11` |
| `ADMIN_ID` | Admin's Telegram ID | `123456789` |
| `MONGODB_URI` | MongoDB connection string | `mongodb://localhost:27017/pulses_bot` |
| `STRIPE_API_KEY` | Stripe API key | `sk_test_...` |
| `BOT_USERNAME` | Bot username | `pulses_bot` |

### Subscription Plans

| Plan | Price | Features |
|------|-------|----------|
| Free | Free | 1 PC, basic commands |
| Basic | $4.99/month | 5 PCs, all commands |
| Pro | $9.99/month | Unlimited PCs, priority support |

## Deployment

### Option 1: Local Server
```bash
python bot.py
```

### Option 2: Cloud Deployment (Heroku)
```bash
heroku create your-app-name
heroku config:set BOT_TOKEN=your_token
git push heroku main
```

### Option 3: Docker
```bash
docker build -t pulses-bot .
docker run -e BOT_TOKEN=your_token pulses-bot
```

## Troubleshooting

### Bot not responding
- Check BOT_TOKEN is correct
- Verify MongoDB connection
- Check bot logs: `tail -f bot.log`

### PC client not connecting
- Verify user ID is correct
- Check network connectivity
- Review client logs: `tail -f pulse_client.log`

### Commands not working
- Verify user is approved
- Check subscription status
- Review activity logs for errors

## Security Considerations

1. **Never share your BOT_TOKEN** — Keep it private
2. **Use HTTPS** — For any web interfaces
3. **Validate input** — All commands are validated
4. **Monitor logs** — Review activity logs regularly
5. **Update dependencies** — Keep packages updated

## Support & Contribution

For issues, feature requests, or contributions, please contact the development team.

## License

This project is proprietary software. All rights reserved.

## Version

**Pulses Bot v1.0.0** — May 2026

---

**Enjoy remote PC control from Telegram! 🚀**
