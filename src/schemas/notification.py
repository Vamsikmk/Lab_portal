"""
Pydantic schemas for notification-related API requests and responses.
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum

from pydantic import BaseModel, Field, validator, EmailStr, ConfigDict

from src.models.notification_log import NotificationChannel, NotificationStatus, NotificationType


# Enums for API
class NotificationChannelEnum(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    PUSH = "push"
    IN_APP = "in_app"


class NotificationStatusEnum(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"


class NotificationTypeEnum(str, Enum):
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


# Base schemas
class NotificationBase(BaseModel):
    """Base schema for notification data"""
    type: NotificationTypeEnum = Field(..., description="Type of notification")
    channel: NotificationChannelEnum = Field(..., description="Delivery channel")
    subject: Optional[str] = Field(None, description="Notification subject")
    message_body: Optional[str] = Field(None, description="Notification message body")
    priority: int = Field(default=5, ge=1, le=10, description="Notification priority")


class NotificationCreate(NotificationBase):
    """Schema for creating a new notification"""
    # Recipients
    recipient_email: Optional[EmailStr] = Field(None, description="Recipient email address")
    recipient_phone: Optional[str] = Field(None, description="Recipient phone number")
    recipient_webhook_url: Optional[str] = Field(None, description="Webhook URL")
    
    # Entity relationships
    sample_id: Optional[int] = Field(None, description="Related sample ID")
    report_id: Optional[int] = Field(None, description="Related report ID")
    customer_id: Optional[int] = Field(None, description="Related customer ID")
    vendor_id: Optional[int] = Field(None, description="Related vendor ID")
    lab_user_id: Optional[int] = Field(None, description="Related lab user ID")
    
    # Template and content
    message_template: Optional[str] = Field(None, description="Message template name")
    template_variables: Optional[Dict[str, Any]] = Field(None, description="Template variables")
    message_html: Optional[str] = Field(None, description="HTML message body")
    
    # Scheduling
    scheduled_for: Optional[datetime] = Field(None, description="Schedule delivery time")

    @validator('recipient_phone')
    def validate_phone(cls, v):
        if v and not v.startswith('+'):
            raise ValueError('Phone number must include country code (start with +)')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "type": "report_ready",
                "channel": "email",
                "recipient_email": "customer@example.com",
                "sample_id": 123,
                "report_id": 456,
                "customer_id": 789,
                "subject": "Your microbiome report is ready",
                "message_template": "report_ready_template",
                "template_variables": {
                    "customer_name": "John Doe",
                    "sample_id": "SMPL123",
                    "report_url": "https://portal.com/reports/456"
                },
                "priority": 3
            }
        }


class NotificationUpdate(BaseModel):
    """Schema for updating notification status"""
    status: NotificationStatusEnum = Field(..., description="New notification status")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    provider_message_id: Optional[str] = Field(None, description="Provider message ID")
    provider_response: Optional[Dict[str, Any]] = Field(None, description="Provider response")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "delivered",
                "provider_message_id": "ses_msg_123",
                "provider_response": {
                    "message_id": "ses_msg_123",
                    "timestamp": "2024-01-16T15:30:00Z"
                }
            }
        }


class NotificationResponse(NotificationBase):
    """Schema for notification response data"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="Internal notification ID")
    notification_id: str = Field(..., description="Unique notification identifier")
    status: NotificationStatusEnum = Field(..., description="Current notification status")
    
    # Recipients
    recipient_email: Optional[str] = None
    recipient_phone: Optional[str] = None
    recipient_webhook_url: Optional[str] = None
    
    # Entity relationships
    sample_id: Optional[int] = None
    report_id: Optional[int] = None
    customer_id: Optional[int] = None
    vendor_id: Optional[int] = None
    lab_user_id: Optional[int] = None
    
    # Template and content
    message_template: Optional[str] = None
    template_variables: Optional[Dict[str, Any]] = None
    message_html: Optional[str] = None
    
    # Delivery details
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    
    # Provider info
    provider: Optional[str] = None
    provider_message_id: Optional[str] = None
    provider_response: Optional[Dict[str, Any]] = None
    
    # Retry information
    retry_count: int = Field(default=0)
    max_retries: int = Field(default=3)
    next_retry_at: Optional[datetime] = None
    
    # Error info
    error_message: Optional[str] = None
    error_code: Optional[str] = None
    
    # Scheduling
    scheduled_for: Optional[datetime] = None
    
    # Tracking
    opened_at: Optional[datetime] = None
    clicked_at: Optional[datetime] = None
    
    # Audit fields
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None


class NotificationListResponse(BaseModel):
    """Schema for paginated notification list response"""
    notifications: List[NotificationResponse] = Field(..., description="List of notifications")
    total: int = Field(..., description="Total number of notifications")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")

    class Config:
        json_schema_extra = {
            "example": {
                "notifications": [],
                "total": 250,
                "page": 1,
                "page_size": 25,
                "total_pages": 10
            }
        }


class BulkNotificationCreate(BaseModel):
    """Schema for creating bulk notifications"""
    type: NotificationTypeEnum = Field(..., description="Type of notification")
    channel: NotificationChannelEnum = Field(..., description="Delivery channel")
    recipients: List[Dict[str, Any]] = Field(..., description="List of recipients with their data")
    message_template: str = Field(..., description="Message template name")
    subject: Optional[str] = Field(None, description="Notification subject")
    priority: int = Field(default=5, ge=1, le=10, description="Notification priority")
    scheduled_for: Optional[datetime] = Field(None, description="Schedule delivery time")

    @validator('recipients')
    def validate_recipients(cls, v):
        if not v or len(v) == 0:
            raise ValueError('Recipients list cannot be empty')
        if len(v) > 1000:
            raise ValueError('Cannot send to more than 1000 recipients at once')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "type": "system_alert",
                "channel": "email",
                "message_template": "system_maintenance_template",
                "subject": "Scheduled System Maintenance",
                "recipients": [
                    {
                        "email": "user1@example.com",
                        "name": "User One",
                        "customer_id": 123
                    },
                    {
                        "email": "user2@example.com", 
                        "name": "User Two",
                        "customer_id": 124
                    }
                ],
                "priority": 2
            }
        }


class NotificationSendResponse(BaseModel):
    """Schema for notification send response"""
    notification_ids: List[str] = Field(..., description="List of created notification IDs")
    total_created: int = Field(..., description="Total notifications created")
    status: str = Field(..., description="Bulk operation status")

    class Config:
        json_schema_extra = {
            "example": {
                "notification_ids": ["notif_001", "notif_002"],
                "total_created": 2,
                "status": "queued"
            }
        }


class NotificationStatsResponse(BaseModel):
    """Schema for notification statistics"""
    total_sent: int = Field(..., description="Total notifications sent")
    total_delivered: int = Field(..., description="Total notifications delivered")
    total_failed: int = Field(..., description="Total notifications failed")
    delivery_rate: float = Field(..., description="Delivery success rate")
    by_channel: Dict[str, int] = Field(..., description="Statistics by channel")
    by_type: Dict[str, int] = Field(..., description="Statistics by type")

    class Config:
        json_schema_extra = {
            "example": {
                "total_sent": 1500,
                "total_delivered": 1425,
                "total_failed": 75,
                "delivery_rate": 0.95,
                "by_channel": {
                    "email": 1200,
                    "sms": 250,
                    "webhook": 50
                },
                "by_type": {
                    "report_ready": 800,
                    "sample_received": 400,
                    "processing_completed": 300
                }
            }
        }