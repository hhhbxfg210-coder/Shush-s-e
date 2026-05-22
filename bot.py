"""Pulses Telegram Bot - Remote PC Control & Management Platform."""

import os
import logging
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, filters, ConversationHandler
)
import uuid

from database import Database
from models import User, UserStatus, UserRole, SubscriptionPlan, ActivityLog

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize database
db = Database()

# Conversation states
REGISTER_NAME, REGISTER_EMAIL, REGISTER_PHONE = range(3)


class PulsesBot:
    """Main Telegram Bot class."""
    
    def __init__(self):
        """Initialize the bot."""
        self.bot_token = os.getenv("BOT_TOKEN")
        self.admin_id = int(os.getenv("ADMIN_ID", 0))
        self.application = None
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user = update.effective_user
        telegram_id = user.id
        
        # Check if user exists
        existing_user = db.get_user(telegram_id)
        
        if existing_user:
            # User already registered
            keyboard = [
                [InlineKeyboardButton("📱 My PCs", callback_data="my_pcs")],
                [InlineKeyboardButton("💳 Subscription", callback_data="subscription")],
                [InlineKeyboardButton("🎁 Points", callback_data="points")],
                [InlineKeyboardButton("⚙️ Settings", callback_data="settings")],
                [InlineKeyboardButton("📖 Help", callback_data="help")],
            ]
            
            if existing_user.role in [UserRole.ADMIN, UserRole.OWNER]:
                keyboard.append([InlineKeyboardButton("👨‍💼 Admin Panel", callback_data="admin_panel")])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(
                f"Welcome back, {user.first_name}! 👋\n\n"
                f"What would you like to do?",
                reply_markup=reply_markup
            )
        else:
            # New user - start registration
            keyboard = [
                [InlineKeyboardButton("✅ Register", callback_data="register")],
                [InlineKeyboardButton("📖 Help", callback_data="help")],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"Welcome to Pulses Bot! 🚀\n\n"
                f"Pulses is a powerful remote PC control platform accessible right from Telegram.\n\n"
                f"Features:\n"
                f"• 🖥️ Control your PC remotely\n"
                f"• 📁 Manage files and folders\n"
                f"• 🎮 Launch applications\n"
                f"• 🎵 Audio & clipboard control\n"
                f"• 📊 System monitoring\n"
                f"• 💳 Flexible subscription plans\n\n"
                f"Let's get started!",
                reply_markup=reply_markup
            )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        help_text = """
🤖 **Pulses Bot Commands**

**Basic Commands:**
/start - Start the bot
/help - Show this help message
/profile - View your profile
/subscription - Check subscription status
/points - View your points

**PC Control Commands:**
/pcs - List your registered PCs
/desktop [pc_id] - Take desktop screenshot
/files [pc_id] [path] - Browse files
/apps [pc_id] - List running applications
/mouse [pc_id] [x] [y] - Move mouse
/keyboard [pc_id] [text] - Type text
/screenshot [pc_id] - Capture screen
/audio [pc_id] - Get system audio
/clipboard [pc_id] - Get clipboard content
/sysinfo [pc_id] - Get system information
/power [pc_id] [action] - Power control (shutdown/restart/sleep)

**Admin Commands:**
/admin - Admin panel
/users - Manage users
/approve [user_id] - Approve pending user
/ban [user_id] - Ban user
/unban [user_id] - Unban user
/broadcast [message] - Send broadcast message
/logs - View activity logs

**Subscription Commands:**
/plans - View available plans
/redeem [key] - Redeem subscription key
/upgrade [plan] - Upgrade subscription

**Settings:**
/settings - Manage preferences
/language [lang] - Change language
/notifications - Toggle notifications

For more help, visit our website or contact support.
        """
        await update.message.reply_text(help_text, parse_mode="Markdown")
    
    async def profile_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /profile command."""
        user = update.effective_user
        db_user = db.get_user(user.id)
        
        if not db_user:
            await update.message.reply_text("❌ You are not registered. Use /start to register.")
            return
        
        profile_text = f"""
👤 **Your Profile**

**Account Information:**
Name: {db_user.first_name} {db_user.last_name or ''}
Username: @{db_user.username}
Status: {db_user.status.value.upper()}
Role: {db_user.role.value.upper()}

**Subscription:**
Plan: {db_user.subscription_plan.value}
Expiry: {db_user.subscription_expiry.strftime('%Y-%m-%d') if db_user.subscription_expiry else 'N/A'}

**Points:**
Total Points: {db_user.points}

**Account Created:**
{db_user.created_at.strftime('%Y-%m-%d %H:%M:%S')}
        """
        await update.message.reply_text(profile_text, parse_mode="Markdown")
    
    async def subscription_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /subscription command."""
        user = update.effective_user
        db_user = db.get_user(user.id)
        
        if not db_user:
            await update.message.reply_text("❌ You are not registered.")
            return
        
        subscription = db.get_user_subscription(user.id)
        
        if subscription:
            sub_text = f"""
💳 **Your Subscription**

Plan: {subscription.plan.value}
Status: {subscription.status.upper()}
Start Date: {subscription.start_date.strftime('%Y-%m-%d')}
Expiry Date: {subscription.expiry_date.strftime('%Y-%m-%d')}

Days Remaining: {(subscription.expiry_date - datetime.utcnow()).days}
            """
        else:
            sub_text = "📭 You don't have an active subscription.\n\nUse /plans to view available plans."
        
        keyboard = [
            [InlineKeyboardButton("📋 View Plans", callback_data="view_plans")],
            [InlineKeyboardButton("🔑 Redeem Key", callback_data="redeem_key")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(sub_text, reply_markup=reply_markup, parse_mode="Markdown")
    
    async def points_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /points command."""
        user = update.effective_user
        points = db.get_user_points(user.id)
        leaderboard = db.get_leaderboard(limit=10)
        
        points_text = f"""
🎁 **Your Points**

Current Points: {points}

**Top 10 Leaderboard:**
        """
        
        for idx, entry in enumerate(leaderboard, 1):
            points_text += f"\n{idx}. @{entry['username']} - {entry['points']} pts"
        
        await update.message.reply_text(points_text, parse_mode="Markdown")
    
    async def pcs_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /pcs command."""
        user = update.effective_user
        pcs = db.get_user_pcs(user.id)
        
        if not pcs:
            await update.message.reply_text(
                "📭 You don't have any registered PCs.\n\n"
                "Download the Pulse.py client to register your PC."
            )
            return
        
        pcs_text = "🖥️ **Your PCs**\n\n"
        
        for pc in pcs:
            status_emoji = "🟢" if pc.status.value == "online" else "🔴"
            pcs_text += f"{status_emoji} {pc.pc_name} ({pc.os_type})\n"
            pcs_text += f"   ID: {pc.pc_id}\n"
            pcs_text += f"   Status: {pc.status.value}\n"
            pcs_text += f"   Last Seen: {pc.last_seen.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        await update.message.reply_text(pcs_text, parse_mode="Markdown")
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks."""
        query = update.callback_query
        await query.answer()
        
        if query.data == "register":
            await self.register_user(query, context)
        elif query.data == "help":
            await self.help_command(query, context)
        elif query.data == "my_pcs":
            await self.pcs_command(query, context)
        elif query.data == "subscription":
            await self.subscription_command(query, context)
        elif query.data == "points":
            await self.points_command(query, context)
        elif query.data == "settings":
            await self.settings_menu(query, context)
        elif query.data == "admin_panel":
            await self.admin_panel(query, context)
        elif query.data == "view_plans":
            await self.view_plans(query, context)
        elif query.data == "redeem_key":
            await self.redeem_key_prompt(query, context)
    
    async def register_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Register a new user."""
        user = update.effective_user
        
        # Create new user
        new_user = User(
            telegram_id=user.id,
            username=user.username or f"user_{user.id}",
            first_name=user.first_name,
            last_name=user.last_name,
            status=UserStatus.PENDING,
            role=UserRole.USER,
            subscription_plan=SubscriptionPlan.FREE
        )
        
        if db.create_user(new_user):
            # Log activity
            log = ActivityLog(
                log_id=str(uuid.uuid4()),
                user_id=user.id,
                command="register",
                command_args="",
                status="success"
            )
            db.log_activity(log)
            
            await update.message.reply_text(
                "✅ Registration successful!\n\n"
                "Your account is pending approval by an admin.\n"
                "You'll be notified once approved."
            )
        else:
            await update.message.reply_text("❌ Registration failed. Please try again.")
    
    async def view_plans(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Display available subscription plans."""
        plans_text = """
💳 **Available Plans**

**Free Plan**
• Basic PC control
• 1 PC maximum
• Limited commands
• Free forever

**Basic Plan**
• Full PC control
• 5 PCs maximum
• All commands
• $4.99/month

**Pro Plan**
• Unlimited PCs
• Priority support
• Advanced features
• $9.99/month
        """
        await update.message.reply_text(plans_text, parse_mode="Markdown")
    
    async def redeem_key_prompt(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Prompt user to enter redeem key."""
        await update.message.reply_text(
            "🔑 Enter your redeem key:\n\n"
            "(Send the key code to redeem your subscription)"
        )
        context.user_data['waiting_for_key'] = True
    
    async def settings_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show settings menu."""
        keyboard = [
            [InlineKeyboardButton("🔔 Notifications", callback_data="toggle_notifications")],
            [InlineKeyboardButton("🌐 Language", callback_data="change_language")],
            [InlineKeyboardButton("🔐 Security", callback_data="security_settings")],
            [InlineKeyboardButton("← Back", callback_data="back_to_main")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text("⚙️ **Settings**", reply_markup=reply_markup, parse_mode="Markdown")
    
    async def admin_panel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show admin panel."""
        user = update.effective_user
        db_user = db.get_user(user.id)
        
        if not db_user or db_user.role not in [UserRole.ADMIN, UserRole.OWNER]:
            await update.message.reply_text("❌ You don't have admin access.")
            return
        
        keyboard = [
            [InlineKeyboardButton("👥 Manage Users", callback_data="admin_users")],
            [InlineKeyboardButton("💳 Subscriptions", callback_data="admin_subscriptions")],
            [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
            [InlineKeyboardButton("📊 Logs", callback_data="admin_logs")],
            [InlineKeyboardButton("⚙️ Settings", callback_data="admin_settings")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text("👨‍💼 **Admin Panel**", reply_markup=reply_markup, parse_mode="Markdown")
    
    async def handle_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages."""
        if context.user_data.get('waiting_for_key'):
            key_code = update.message.text.strip().upper()
            
            # Try to redeem key
            key = db.get_redeem_key(key_code)
            
            if not key:
                await update.message.reply_text("❌ Invalid redeem key.")
                return
            
            if key.used_by:
                await update.message.reply_text("❌ This key has already been used.")
                return
            
            # Use the key
            if db.use_redeem_key(key_code, update.effective_user.id):
                await update.message.reply_text(
                    f"✅ Key redeemed successfully!\n\n"
                    f"Plan: {key.plan.value}\n"
                    f"Duration: {key.days} days"
                )
            else:
                await update.message.reply_text("❌ Failed to redeem key.")
            
            context.user_data['waiting_for_key'] = False
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors."""
        logger.error(f"Update {update} caused error {context.error}")
    
    def setup_handlers(self):
        """Setup all command and message handlers."""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("profile", self.profile_command))
        self.application.add_handler(CommandHandler("subscription", self.subscription_command))
        self.application.add_handler(CommandHandler("points", self.points_command))
        self.application.add_handler(CommandHandler("pcs", self.pcs_command))
        
        # Callback handlers
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
        # Message handlers
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text))
        
        # Error handler
        self.application.add_error_handler(self.error_handler)
    
    async def run(self):
        """Run the bot."""
        self.application = Application.builder().token(self.bot_token).build()
        
        self.setup_handlers()
        
        logger.info("Starting Pulses Bot...")
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("Bot is running. Press Ctrl+C to stop.")
        
        try:
            await self.application.updater.idle()
        finally:
            await self.application.stop()
            db.close()


async def main():
    """Main entry point."""
    bot = PulsesBot()
    await bot.run()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
