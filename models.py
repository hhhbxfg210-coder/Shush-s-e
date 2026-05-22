"""Database models for Pulses Telegram Bot."""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from dataclasses import dataclass, asdict


class UserRole(str, Enum):
    """User roles in the system."""
    USER = "user"
    ADMIN = "admin"
    OWNER = "owner"


class SubscriptionPlan(str, Enum):
    """Available subscription plans."""
    FREE = "Free"
    BASIC = "Basic"
    PRO = "Pro"


class UserStatus(str, Enum):
    """User account status."""
    PENDING = "pending"
    APPROVED = "approved"
    BANNED = "banned"
    SUSPENDED = "suspended"


class PCStatus(str, Enum):
    """PC connection status."""
    ONLINE = "online"
    OFFLINE = "offline"
    IDLE = "idle"


@dataclass
class User:
    """User model."""
    telegram_id: int
    username: str
    first_name: str
    last_name: Optional[str]
    status: UserStatus = UserStatus.PENDING
    role: UserRole = UserRole.USER
    subscription_plan: SubscriptionPlan = SubscriptionPlan.FREE
    subscription_expiry: Optional[datetime] = None
    points: int = 0
    referral_code: Optional[str] = None
    referred_by: Optional[int] = None
    created_at: datetime = None
    updated_at: datetime = None
    last_active: datetime = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    language: str = "en"
    notifications_enabled: bool = True
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()
        if self.last_active is None:
            self.last_active = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['status'] = self.status.value
        data['role'] = self.role.value
        data['subscription_plan'] = self.subscription_plan.value
        return data


@dataclass
class PC:
    """PC model for remote control."""
    pc_id: str
    user_id: int
    pc_name: str
    os_type: str  # Windows, Linux, macOS
    status: PCStatus = PCStatus.OFFLINE
    ip_address: Optional[str] = None
    last_seen: datetime = None
    created_at: datetime = None
    updated_at: datetime = None
    system_info: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()
        if self.last_seen is None:
            self.last_seen = datetime.utcnow()
        if self.system_info is None:
            self.system_info = {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['status'] = self.status.value
        return data


@dataclass
class Subscription:
    """Subscription model."""
    subscription_id: str
    user_id: int
    plan: SubscriptionPlan
    start_date: datetime
    expiry_date: datetime
    status: str = "active"  # active, expired, cancelled
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['plan'] = self.plan.value
        return data


@dataclass
class RedeemKey:
    """Redeem key model for subscription activation."""
    key_id: str
    key_code: str
    plan: SubscriptionPlan
    days: int
    used_by: Optional[int] = None
    used_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    created_at: datetime = None
    created_by: Optional[int] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['plan'] = self.plan.value
        return data


@dataclass
class ActivityLog:
    """Activity log model."""
    log_id: str
    user_id: int
    command: str
    command_args: str
    status: str  # success, failed, pending
    result: Optional[str] = None
    error: Optional[str] = None
    pc_id: Optional[str] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class PointsTransaction:
    """Points transaction model."""
    transaction_id: str
    user_id: int
    points: int
    reason: str  # invite, purchase, admin_adjustment, etc
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class BroadcastMessage:
    """Broadcast message model."""
    message_id: str
    admin_id: int
    content: str
    filter_type: str  # all, plan, status, etc
    filter_value: Optional[str] = None
    sent_count: int = 0
    failed_count: int = 0
    created_at: datetime = None
    sent_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class NotificationSettings:
    """Notification settings model."""
    settings_id: str
    user_id: int
    subscription_expiry_warning: bool = True
    subscription_expiry_days: int = 7
    pc_online_offline_alerts: bool = True
    new_user_alerts: bool = True
    payment_alerts: bool = True
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
