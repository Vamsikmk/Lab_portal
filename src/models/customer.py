"""
Customer model for managing customer information.
Compatible with existing Customer Portal.
"""
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Text, 
    Enum, JSON, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.core.database import Base


class CustomerStatus(PyEnum):
    """Customer account status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    DELETED = "deleted"


class Customer(Base):
    """Customer model for storing customer information"""
    __tablename__ = "customers"
    
    # Primary identification
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(50), unique=True, nullable=False, index=True)
    
    # Personal information
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone_number = Column(String(20), nullable=True)
    date_of_birth = Column(DateTime, nullable=True)
    
    # Account status
    status = Column(Enum(CustomerStatus), default=CustomerStatus.ACTIVE, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_date = Column(DateTime, nullable=True)
    
    # Address information
    address_line1 = Column(String(255), nullable=True)
    address_line2 = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(50), nullable=True)
    zip_code = Column(String(20), nullable=True)
    country = Column(String(50), nullable=True, default="US")
    
    # Communication preferences
    email_notifications_enabled = Column(Boolean, default=True, nullable=False)
    sms_notifications_enabled = Column(Boolean, default=False, nullable=False)
    marketing_emails_enabled = Column(Boolean, default=True, nullable=False)
    preferred_language = Column(String(10), default="en", nullable=False)
    
    # Medical/health information (optional)
    medical_conditions = Column(JSON, nullable=True)  # Array of conditions
    medications = Column(JSON, nullable=True)  # Array of medications
    dietary_restrictions = Column(JSON, nullable=True)  # Array of restrictions
    
    # Portal integration
    customer_portal_user_id = Column(String(50), nullable=True, index=True)
    last_login_at = Column(DateTime, nullable=True)
    login_count = Column(Integer, default=0, nullable=False)
    
    # Billing information
    billing_email = Column(String(255), nullable=True)
    billing_address_same_as_shipping = Column(Boolean, default=True, nullable=False)
    
    # Emergency contact
    emergency_contact_name = Column(String(200), nullable=True)
    emergency_contact_phone = Column(String(20), nullable=True)
    emergency_contact_email = Column(String(255), nullable=True)
    
    # Additional metadata
    customer_metadata = Column(JSON, nullable=True)  # Flexible storage
    notes = Column(Text, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)
    updated_by = Column(String(255), nullable=True)
    
    # Relationships
    samples = relationship("Sample", back_populates="customer")
    notification_logs = relationship("NotificationLog", back_populates="customer")
    
    # Indexes
    __table_args__ = (
        Index('ix_customers_status_created', 'status', 'created_at'),
        Index('ix_customers_name', 'last_name', 'first_name'),
        Index('ix_customers_portal_user', 'customer_portal_user_id'),
    )
    
    def __repr__(self):
        return f"<Customer(id={self.id}, email='{self.email}', name='{self.first_name} {self.last_name}')>"
    
    @property
    def full_name(self) -> str:
        """Get customer's full name"""
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def display_name(self) -> str:
        """Get display name for UI"""
        return f"{self.first_name} {self.last_name[0]}." if self.last_name else self.first_name
    
    @property
    def is_active(self) -> bool:
        """Check if customer is active"""
        return self.status == CustomerStatus.ACTIVE and self.is_verified