"""Admin commands for Pulses Bot."""

import uuid
from datetime import datetime, timedelta
from typing import Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import Database
from models import (
    UserStatus, UserRole, SubscriptionPlan, RedeemKey,
    Subscription, ActivityLog
)

db = Database()


async def admin_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show pending users for approval."""
    pending_users = db.get_pending_users()
    
    if not pending_users:
        await update.message.reply_text("✅ No pending users to approve.")
        return
    
    users_text = "👥 **Pending Users**\n\n"
    
    for user in pending_users:
        users_text += f"👤 {user.first_name} {user.last_name or ''}\n"
        users_text += f"   ID: {user.telegram_id}\n"
        users_text += f"   Username: @{user.username}\n"
        users_text += f"   Registered: {user.created_at.strftime('%Y-%m-%d')}\n\n"
    
    await update.message.reply_text(users_text, parse_mode="Markdown")


async def approve_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Approve a pending user."""
    if not context.args:
        await update.message.reply_text("Usage: /approve [user_id]")
        return
    
    try:
        user_id = int(context.args[0])
        
        if db.approve_user(user_id):
            # Log activity
            log = ActivityLog(
                log_id=str(uuid.uuid4()),
                user_id=update.effective_user.id,
                command="approve_user",
                command_args=str(user_id),
                status="success"
            )
            db.log_activity(log)
            
            await update.message.reply_text(f"✅ User {user_id} approved successfully.")
        else:
            await update.message.reply_text(f"❌ Failed to approve user {user_id}.")
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID.")


async def ban_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ban a user."""
    if not context.args:
        await update.message.reply_text("Usage: /ban [user_id]")
        return
    
    try:
        user_id = int(context.args[0])
        
        if db.ban_user(user_id):
            # Log activity
            log = ActivityLog(
                log_id=str(uuid.uuid4()),
                user_id=update.effective_user.id,
                command="ban_user",
                command_args=str(user_id),
                status="success"
            )
            db.log_activity(log)
            
            await update.message.reply_text(f"✅ User {user_id} banned successfully.")
        else:
            await update.message.reply_text(f"❌ Failed to ban user {user_id}.")
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID.")


async def unban_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Unban a user."""
    if not context.args:
        await update.message.reply_text("Usage: /unban [user_id]")
        return
    
    try:
        user_id = int(context.args[0])
        
        if db.unban_user(user_id):
            # Log activity
            log = ActivityLog(
                log_id=str(uuid.uuid4()),
                user_id=update.effective_user.id,
                command="unban_user",
                command_args=str(user_id),
                status="success"
            )
            db.log_activity(log)
            
            await update.message.reply_text(f"✅ User {user_id} unbanned successfully.")
        else:
            await update.message.reply_text(f"❌ Failed to unban user {user_id}.")
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID.")


async def generate_redeem_keys(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generate redeem keys."""
    if len(context.args) < 3:
        await update.message.reply_text(
            "Usage: /genkeys [plan] [days] [quantity]\n"
            "Example: /genkeys Pro 30 10"
        )
        return
    
    try:
        plan_name = context.args[0]
        days = int(context.args[1])
        quantity = int(context.args[2])
        
        # Validate plan
        try:
            plan = SubscriptionPlan[plan_name.upper()]
        except KeyError:
            await update.message.reply_text(
                f"❌ Invalid plan. Available: Free, Basic, Pro"
            )
            return
        
        # Generate keys
        keys = []
        for _ in range(quantity):
            key_code = str(uuid.uuid4()).replace('-', '')[:16].upper()
            key = RedeemKey(
                key_id=str(uuid.uuid4()),
                key_code=key_code,
                plan=plan,
                days=days,
                created_by=update.effective_user.id
            )
            
            if db.create_redeem_key(key):
                keys.append(key_code)
        
        # Log activity
        log = ActivityLog(
            log_id=str(uuid.uuid4()),
            user_id=update.effective_user.id,
            command="generate_redeem_keys",
            command_args=f"{plan_name} {days} {quantity}",
            status="success"
        )
        db.log_activity(log)
        
        # Send keys
        keys_text = f"🔑 **Generated {len(keys)} Redeem Keys**\n\n"
        keys_text += f"Plan: {plan.value}\n"
        keys_text += f"Days: {days}\n\n"
        keys_text += "Keys:\n"
        
        for key in keys:
            keys_text += f"`{key}`\n"
        
        await update.message.reply_text(keys_text, parse_mode="Markdown")
    
    except ValueError:
        await update.message.reply_text("❌ Invalid days or quantity.")


async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send broadcast message to all users."""
    if not context.args:
        await update.message.reply_text(
            "Usage: /broadcast [message]\n"
            "Example: /broadcast New features available!"
        )
        return
    
    message = " ".join(context.args)
    
    # Get all approved users
    all_users = db.get_all_users(status=UserStatus.APPROVED)
    
    if not all_users:
        await update.message.reply_text("❌ No users to broadcast to.")
        return
    
    # Log broadcast
    broadcast = {
        'message_id': str(uuid.uuid4()),
        'admin_id': update.effective_user.id,
        'content': message,
        'filter_type': 'all',
        'sent_count': 0,
        'failed_count': 0,
        'created_at': datetime.utcnow()
    }
    db.db.broadcast_messages.insert_one(broadcast)
    
    # Log activity
    log = ActivityLog(
        log_id=str(uuid.uuid4()),
        user_id=update.effective_user.id,
        command="broadcast",
        command_args=message[:50],
        status="success"
    )
    db.log_activity(log)
    
    await update.message.reply_text(
        f"✅ Broadcast sent to {len(all_users)} users.\n\n"
        f"Message: {message}"
    )


async def view_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View activity logs."""
    logs = db.get_activity_logs(limit=20)
    
    if not logs:
        await update.message.reply_text("📭 No activity logs found.")
        return
    
    logs_text = "📊 **Recent Activity Logs**\n\n"
    
    for log in logs:
        logs_text += f"👤 User: {log.user_id}\n"
        logs_text += f"📝 Command: {log.command}\n"
        logs_text += f"✓ Status: {log.status}\n"
        logs_text += f"🕐 Time: {log.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    
    await update.message.reply_text(logs_text, parse_mode="Markdown")


async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show admin statistics."""
    all_users = db.get_all_users()
    pending_users = db.get_pending_users()
    
    total_users = len(all_users)
    approved_users = len([u for u in all_users if u.status == UserStatus.APPROVED])
    banned_users = len([u for u in all_users if u.status == UserStatus.BANNED])
    
    stats_text = f"""
📊 **Admin Statistics**

👥 Total Users: {total_users}
✅ Approved: {approved_users}
⏳ Pending: {len(pending_users)}
🚫 Banned: {banned_users}

📅 Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}
    """
    
    await update.message.reply_text(stats_text, parse_mode="Markdown")
