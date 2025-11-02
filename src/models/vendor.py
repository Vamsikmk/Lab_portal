"""
Vendor model for managing vendor/partner information.
Compatible with existing Vendor Portal.
"""
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Text, 
    Enum, JSON, Index, Float
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.core.database import Base


class VendorStatus(PyEnum):
    """Vendor account status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_APPROVAL = "pending_approval"
    DELETED = "deleted"


class VendorType(PyEnum):
    """Vendor business type"""
    WELLNESS_CENTER = "wellness_center"
    HEALTHCARE_PROVIDER = "healthcare_provider"
    RESEARCH_INSTITUTION = "research_institution"
    FITNESS_CENTER = "fitness_center"
    NUTRITION_CLINIC = "nutrition_clinic"
    CORPORATE_WELLNESS = "corporate_wellness"
    OTHER = "other"


class Vendor(Base):
    """Vendor model for storing vendor/partner information"""
    __tablename__ = "vendors"
    
    # Primary identification
    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(String(50), unique=True, nullable=False, index=True)
    
    # Business information
    company_name = Column(String(255), nullable=False)
    business_type = Column(Enum(VendorType), nullable=False)
    tax_id = Column(String(50), nullable=True)  # EIN/Tax ID
    license_number = Column(String(100), nullable=True)
    
    # Status
    status = Column(Enum(VendorStatus), default=VendorStatus.PENDING_APPROVAL, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_date = Column(DateTime, nullable=True)
    approval_date = Column(DateTime, nullable=True)
    
    # Primary contact
    primary_contact_name = Column(String(200), nullable=False)
    primary_contact_email = Column(String(255), nullable=False, index=True)
    primary_contact_phone = Column(String(20), nullable=True)
    primary_contact_title = Column(String(100), nullable=True)
    
    # Business address
    address_line1 = Column(String(255), nullable=True)
    address_line2 = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(50), nullable=True)
    zip_code = Column(String(20), nullable=True)
    country = Column(String(50), nullable=True, default="US")
    
    # Billing information
    billing_email = Column(String(255), nullable=True)
    billing_address_same_as_business = Column(Boolean, default=True, nullable=False)
    payment_terms = Column(String(50), nullable=True)  # NET30, etc.
    
    # Service configuration
    max_monthly_samples = Column(Integer, nullable=True)  # Sample limit
    current_month_sample_count = Column(Integer, default=0, nullable=False)
    pricing_tier = Column(String(50), nullable=True)
    contracted_rate = Column(Float, nullable=True)  # Per sample rate
    
    # Communication preferences
    email_notifications_enabled = Column(Boolean, default=True, nullable=False)
    webhook_url = Column(String(500), nullable=True)  # For automated notifications
    webhook_secret = Column(String(255), nullable=True)
    preferred_notification_method = Column(String(50), default="email", nullable=False)
    
    # Portal integration
    vendor_portal_user_id = Column(String(50), nullable=True, index=True)
    api_key_hash = Column(String(255), nullable=True)  # For API access
    last_api_access = Column(DateTime, nullable=True)
    api_access_count = Column(Integer, default=0, nullable=False)
    
    # Compliance and certifications
    certifications = Column(JSON, nullable=True)  # Array of certifications
    compliance_notes = Column(Text, nullable=True)
    last_audit_date = Column(DateTime, nullable=True)
    next_audit_due = Column(DateTime, nullable=True)
    
    # Contract information
    contract_start_date = Column(DateTime, nullable=True)
    contract_end_date = Column(DateTime, nullable=True)
    contract_auto_renew = Column(Boolean, default=True, nullable=False)
    
    # Additional metadata
    vendor_metadata = Column(JSON, nullable=True)  # Flexible storage
    notes = Column(Text, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)
    updated_by = Column(String(255), nullable=True)
    
    # Relationships
    samples = relationship("Sample", back_populates="vendor")
    notification_logs = relationship("NotificationLog", back_populates="vendor")
    
    # Indexes
    __table_args__ = (
        Index('ix_vendors_status_created', 'status', 'created_at'),
        Index('ix_vendors_company', 'company_name'),
        Index('ix_vendors_type_status', 'business_type', 'status'),
        Index('ix_vendors_portal_user', 'vendor_portal_user_id'),
    )
    
    def __repr__(self):
        return f"<Vendor(id={self.id}, company='{self.company_name}', status='{self.status}')>"
    
    @property
    def is_active(self) -> bool:
        """Check if vendor is active and verified"""
        return self.status == VendorStatus.ACTIVE and self.is_verified
    
    @property
    def can_submit_samples(self) -> bool:
        """Check if vendor can submit new samples"""
        if not self.is_active:
            return False
        
        # Check monthly limit
        if self.max_monthly_samples and self.current_month_sample_count >= self.max_monthly_samples:
            return False
        
        # Check contract validity
        if self.contract_end_date and self.contract_end_date < datetime.utcnow():
            return False
        
        return True
    
    @property
    def remaining_monthly_samples(self) -> int:
        """Get remaining samples for current month"""
        if not self.max_monthly_samples:
            return float('inf')  # Unlimited
        
        return max(0, self.max_monthly_samples - self.current_month_sample_count)