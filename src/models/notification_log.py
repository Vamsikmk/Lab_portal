"""
Notification log model for tracking all system notifications.
"""
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Text, 
    ForeignKey, Enum, JSON, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.core.database import Base


class NotificationChannel(PyEnum):
    """Notification delivery channel"""
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    PUSH = "push"
    IN_APP = "in_app"


class NotificationStatus(PyEnum):
    """Notification delivery status"""
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"


class NotificationType(PyEnum):
    """Notification type enumeration"""
    SAMPLE_RECEIVED = "sample_received"
    PROCESSING_STARTED = "processing_started"
    PROCESSING_COMPLETED = "processing_completed"
    REPORT_READY = "report_ready"
    REPORT_DELIVERED = "report_delivered"
    PROCESSING_FAILED = "processing_failed"
    SAMPLE_STATUS_UPDATE = "sample_status_update"
    VENDOR_NOTIFICATION = "vendor_notification"
    CUSTOMER_NOTIFICATION = "customer_notification"
    SYSTEM_ALERT = "system_alert"


class NotificationLog(Base):
    """Notification log model for tracking all system notifications"""
    __tablename__ = "notification_logs"
    
    # Primary identification
    id = Column(Integer, primary_key=True, index=True)
    notification_id = Column(String(50), unique=True, nullable=False, index=True)
    
    # Notification metadata
    type = Column(Enum(NotificationType), nullable=False)
    channel = Column(Enum(NotificationChannel), nullable=False)
    status = Column(Enum(NotificationStatus), default=NotificationStatus.PENDING, nullable=False)
    
    # Recipients
    recipient_email = Column(String(255), nullable=True, index=True)
    recipient_phone = Column(String(20), nullable=True)
    recipient_webhook_url = Column(String(500), nullable=True)
    
    # Relationships to entities
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=True)
    report_id = Column(Integer, ForeignKey("reports.id"), nullable=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=True)
    lab_user_id = Column(Integer, ForeignKey("lab_users.id"), nullable=True)
    
    # Message content
    subject = Column(String(255), nullable=True)
    message_template = Column(String(100), nullable=True)
    message_body = Column(Text, nullable=True)
    message_html = Column(Text, nullable=True)
    
    # Template variables
    template_variables = Column(JSON, nullable=True)  # Variables used in template
    
    # Delivery details
    sent_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    failed_at = Column(DateTime, nullable=True)
    
    # Provider details
    provider = Column(String(50), nullable=True)  # SES, Twilio, etc.
    provider_message_id = Column(String(255), nullable=True)
    provider_response = Column(JSON, nullable=True)
    
    # Retry information
    retry_count = Column(Integer, default=0, nullable=False)
    max_retries = Column(Integer, default=3, nullable=False)
    next_retry_at = Column(DateTime, nullable=True)
    
    # Error handling
    error_message = Column(Text, nullable=True)
    error_code = Column(String(50), nullable=True)
    
    # Priority and scheduling
    priority = Column(Integer, default=5, nullable=False)  # 1=highest, 10=lowest
    scheduled_for = Column(DateTime, nullable=True)
    
    # Tracking
    opened_at = Column(DateTime, nullable=True)  # Email opened
    clicked_at = Column(DateTime, nullable=True)  # Link clicked
    unsubscribed_at = Column(DateTime, nullable=True)
    
    # Additional metadata
    notification_metadata = Column(JSON, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)
    
    # Relationships
    sample = relationship("Sample", back_populates="notification_logs")
    report = relationship("Report", back_populates="notification_logs")
    customer = relationship("Customer", back_populates="notification_logs")
    vendor = relationship("Vendor", back_populates="notification_logs")
    lab_user = relationship("LabUser", back_populates="notification_logs")
    
    # Indexes for performance
    __table_args__ = (
        Index('ix_notifications_status_created', 'status', 'created_at'),
        Index('ix_notifications_type_channel', 'type', 'channel'),
        Index('ix_notifications_recipient_email', 'recipient_email'),
        Index('ix_notifications_sample_type', 'sample_id', 'type'),
        Index('ix_notifications_scheduled', 'scheduled_for'),
        Index('ix_notifications_retry', 'next_retry_at', 'retry_count'),
    )
    
    def __repr__(self):
        return f"<NotificationLog(id={self.id}, type='{self.type}', status='{self.status}')>"
    
    @property
    def is_sent(self) -> bool:
        """Check if notification was sent"""
        return self.status in [NotificationStatus.SENT, NotificationStatus.DELIVERED]
    
    @property
    def is_failed(self) -> bool:
        """Check if notification failed"""
        return self.status == NotificationStatus.FAILED
    
    @property
    def can_retry(self) -> bool:
        """Check if notification can be retried"""
        return (
            self.status == NotificationStatus.FAILED and
            self.retry_count < self.max_retries
        )
    
    @property
    def is_due_for_retry(self) -> bool:
        """Check if notification is due for retry"""
        if not self.can_retry or not self.next_retry_at:
            return False
        return self.next_retry_at <= datetime.utcnow()