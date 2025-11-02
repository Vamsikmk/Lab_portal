"""
Database models for the Lab Portal application.
"""

# Import all models to ensure they are registered with SQLAlchemy
from .sample import Sample, SampleStatus, SampleType
from .report import Report, ReportStatus, ReportType
from .customer import Customer, CustomerStatus
from .vendor import Vendor, VendorStatus, VendorType
from .lab_user import LabUser, LabUserRole, LabUserStatus
from .notification_log import (
    NotificationLog, 
    NotificationChannel, 
    NotificationStatus, 
    NotificationType
)

__all__ = [
    # Models
    "Sample",
    "Report", 
    "Customer",
    "Vendor",
    "LabUser",
    "NotificationLog",
    # Enums
    "SampleStatus",
    "SampleType",
    "ReportStatus", 
    "ReportType",
    "CustomerStatus",
    "VendorStatus",
    "VendorType",
    "LabUserRole",
    "LabUserStatus",
    "NotificationChannel",
    "NotificationStatus",
    "NotificationType",
]