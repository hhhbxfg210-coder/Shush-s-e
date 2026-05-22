"""Database handler for MongoDB operations."""

import os
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
import logging

from models import (
    User, PC, Subscription, RedeemKey, ActivityLog,
    PointsTransaction, BroadcastMessage, NotificationSettings,
    UserStatus, SubscriptionPlan, PCStatus
)

logger = logging.getLogger(__name__)


class Database:
    """MongoDB database handler."""
    
    def __init__(self, uri: str = None, db_name: str = "pulses_bot"):
        """Initialize database connection."""
        self.uri = uri or os.getenv("MONGODB_URI", "mongodb://localhost:27017/pulses_bot")
        self.db_name = db_name
        self.client = None
        self.db = None
        self.connect()
    
    def connect(self):
        """Connect to MongoDB."""
        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=2000)
            self.client.admin.command('ping')
            self.db = self.client[self.db_name]
            logger.info("Connected to MongoDB successfully")
            self._create_indexes()
        except (ServerSelectionTimeoutError, Exception) as e:
            logger.warning(f"MongoDB not available during init: {type(e).__name__} - will retry on first use")
            self.client = None
            self.db = None
    
    def _create_indexes(self):
        """Create database indexes."""
        self.db.users.create_index("telegram_id", unique=True)
        self.db.users.create_index("username")
        self.db.users.create_index("referral_code", unique=True, sparse=True)
        
        self.db.pcs.create_index("pc_id", unique=True)
        self.db.pcs.create_index("user_id")
        
        self.db.subscriptions.create_index("user_id")
        self.db.subscriptions.create_index("subscription_id", unique=True)
        
        self.db.redeem_keys.create_index("key_code", unique=True)
        self.db.redeem_keys.create_index("plan")
        
        self.db.activity_logs.create_index("user_id")
        self.db.activity_logs.create_index("created_at")
        
        self.db.points_transactions.create_index("user_id")
        self.db.broadcast_messages.create_index("admin_id")
    
    # User operations
    def create_user(self, user: User) -> bool:
        """Create a new user."""
        try:
            result = self.db.users.insert_one(user.to_dict())
            logger.info(f"Created user {user.telegram_id}")
            return bool(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return False
    
    def get_user(self, telegram_id: int) -> Optional[User]:
        """Get user by telegram ID."""
        try:
            data = self.db.users.find_one({"telegram_id": telegram_id})
            if data:
                data.pop("_id", None)
                return User(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            return None
    
    def update_user(self, telegram_id: int, updates: Dict[str, Any]) -> bool:
        """Update user information."""
        try:
            updates["updated_at"] = datetime.utcnow()
            result = self.db.users.update_one(
                {"telegram_id": telegram_id},
                {"$set": updates}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating user: {e}")
            return False
    
    def get_all_users(self, status: Optional[UserStatus] = None) -> List[User]:
        """Get all users, optionally filtered by status."""
        try:
            query = {}
            if status:
                query["status"] = status.value
            
            users = []
            for data in self.db.users.find(query):
                data.pop("_id", None)
                users.append(User(**data))
            return users
        except Exception as e:
            logger.error(f"Error getting users: {e}")
            return []
    
    def get_pending_users(self) -> List[User]:
        """Get all pending users waiting for approval."""
        return self.get_all_users(status=UserStatus.PENDING)
    
    def approve_user(self, telegram_id: int) -> bool:
        """Approve a pending user."""
        return self.update_user(telegram_id, {"status": UserStatus.APPROVED.value})
    
    def ban_user(self, telegram_id: int) -> bool:
        """Ban a user."""
        return self.update_user(telegram_id, {"status": UserStatus.BANNED.value})
    
    def unban_user(self, telegram_id: int) -> bool:
        """Unban a user."""
        return self.update_user(telegram_id, {"status": UserStatus.APPROVED.value})
    
    # PC operations
    def create_pc(self, pc: PC) -> bool:
        """Register a new PC."""
        try:
            result = self.db.pcs.insert_one(pc.to_dict())
            logger.info(f"Registered PC {pc.pc_id}")
            return bool(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating PC: {e}")
            return False
    
    def get_pc(self, pc_id: str) -> Optional[PC]:
        """Get PC by ID."""
        try:
            data = self.db.pcs.find_one({"pc_id": pc_id})
            if data:
                data.pop("_id", None)
                return PC(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting PC: {e}")
            return None
    
    def get_user_pcs(self, user_id: int) -> List[PC]:
        """Get all PCs for a user."""
        try:
            pcs = []
            for data in self.db.pcs.find({"user_id": user_id}):
                data.pop("_id", None)
                pcs.append(PC(**data))
            return pcs
        except Exception as e:
            logger.error(f"Error getting user PCs: {e}")
            return []
    
    def update_pc_status(self, pc_id: str, status: PCStatus) -> bool:
        """Update PC status."""
        try:
            result = self.db.pcs.update_one(
                {"pc_id": pc_id},
                {"$set": {
                    "status": status.value,
                    "last_seen": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating PC status: {e}")
            return False
    
    # Subscription operations
    def create_subscription(self, subscription: Subscription) -> bool:
        """Create a new subscription."""
        try:
            result = self.db.subscriptions.insert_one(subscription.to_dict())
            return bool(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating subscription: {e}")
            return False
    
    def get_user_subscription(self, user_id: int) -> Optional[Subscription]:
        """Get active subscription for a user."""
        try:
            data = self.db.subscriptions.find_one({
                "user_id": user_id,
                "status": "active"
            })
            if data:
                data.pop("_id", None)
                return Subscription(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting subscription: {e}")
            return None
    
    def update_subscription_expiry(self, user_id: int, days: int) -> bool:
        """Add days to user's subscription."""
        try:
            new_expiry = datetime.utcnow() + timedelta(days=days)
            result = self.db.subscriptions.update_one(
                {"user_id": user_id, "status": "active"},
                {"$set": {
                    "expiry_date": new_expiry,
                    "updated_at": datetime.utcnow()
                }}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating subscription: {e}")
            return False
    
    # Redeem key operations
    def create_redeem_key(self, key: RedeemKey) -> bool:
        """Create a redeem key."""
        try:
            result = self.db.redeem_keys.insert_one(key.to_dict())
            return bool(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating redeem key: {e}")
            return False
    
    def get_redeem_key(self, key_code: str) -> Optional[RedeemKey]:
        """Get redeem key by code."""
        try:
            data = self.db.redeem_keys.find_one({"key_code": key_code})
            if data:
                data.pop("_id", None)
                return RedeemKey(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting redeem key: {e}")
            return None
    
    def use_redeem_key(self, key_code: str, user_id: int) -> bool:
        """Mark a redeem key as used."""
        try:
            result = self.db.redeem_keys.update_one(
                {"key_code": key_code},
                {"$set": {
                    "used_by": user_id,
                    "used_at": datetime.utcnow()
                }}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error using redeem key: {e}")
            return False
    
    # Activity log operations
    def log_activity(self, log: ActivityLog) -> bool:
        """Log a user activity."""
        try:
            result = self.db.activity_logs.insert_one(log.to_dict())
            return bool(result.inserted_id)
        except Exception as e:
            logger.error(f"Error logging activity: {e}")
            return False
    
    def get_activity_logs(self, user_id: int = None, limit: int = 100) -> List[ActivityLog]:
        """Get activity logs."""
        try:
            query = {}
            if user_id:
                query["user_id"] = user_id
            
            logs = []
            for data in self.db.activity_logs.find(query).sort("created_at", -1).limit(limit):
                data.pop("_id", None)
                logs.append(ActivityLog(**data))
            return logs
        except Exception as e:
            logger.error(f"Error getting activity logs: {e}")
            return []
    
    # Points operations
    def add_points(self, user_id: int, points: int, reason: str) -> bool:
        """Add points to a user."""
        try:
            # Log transaction
            transaction = PointsTransaction(
                transaction_id=f"txn_{user_id}_{datetime.utcnow().timestamp()}",
                user_id=user_id,
                points=points,
                reason=reason
            )
            self.db.points_transactions.insert_one(transaction.to_dict())
            
            # Update user points
            self.db.users.update_one(
                {"telegram_id": user_id},
                {"$inc": {"points": points}}
            )
            return True
        except Exception as e:
            logger.error(f"Error adding points: {e}")
            return False
    
    def get_user_points(self, user_id: int) -> int:
        """Get user's total points."""
        try:
            user = self.get_user(user_id)
            return user.points if user else 0
        except Exception as e:
            logger.error(f"Error getting user points: {e}")
            return 0
    
    def get_leaderboard(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get points leaderboard."""
        try:
            leaderboard = []
            for data in self.db.users.find().sort("points", -1).limit(limit):
                leaderboard.append({
                    "telegram_id": data.get("telegram_id"),
                    "username": data.get("username"),
                    "points": data.get("points", 0)
                })
            return leaderboard
        except Exception as e:
            logger.error(f"Error getting leaderboard: {e}")
            return []
    
    def close(self):
        """Close database connection."""
        if self.client:
            self.client.close()
            logger.info("Database connection closed")
