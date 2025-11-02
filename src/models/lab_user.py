"""
Lab user model for managing lab staff accounts.
"""
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Text, 
    Enum, JSON, Index, ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.core.database import Base


class LabUserRole(PyEnum):
    """Lab user role enumeration"""
    ADMIN = "admin"
    LAB_TECHNICIAN = "lab_technician"
    LAB_MANAGER = "lab_manager"
    QUALITY_CONTROL = "quality_control"
    DATA_ANALYST = "data_analyst"
    CUSTOMER_SERVICE = "customer_service"
    VIEWER = "viewer"


class LabUserStatus(PyEnum):
    """Lab user status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_ACTIVATION = "pending_activation"


class LabUser(Base):
    """Lab user model for staff authentication and authorization"""
    __tablename__ = "lab_users"
    
    # Primary identification
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), unique=True, nullable=False, index=True)
    
    # Authentication
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Personal information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    employee_id = Column(String(50), nullable=True)
    phone_number = Column(String(20), nullable=True)
    
    # Role and permissions
    role = Column(Enum(LabUserRole), nullable=False)
    status = Column(Enum(LabUserStatus), default=LabUserStatus.PENDING_ACTIVATION, nullable=False)
    permissions = Column(JSON, nullable=True)  # Custom permissions array
    
    # Department and reporting
    department = Column(String(100), nullable=True)
    manager_id = Column(Integer, ForeignKey("lab_users.id"), nullable=True)
    hire_date = Column(DateTime, nullable=True)
    
    # Security settings
    must_change_password = Column(Boolean, default=True, nullable=False)
    password_last_changed = Column(DateTime, nullable=True)
    failed_login_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)
    
    # Session management
    last_login_at = Column(DateTime, nullable=True)
    last_activity_at = Column(DateTime, nullable=True)
    login_count = Column(Integer, default=0, nullable=False)
    
    # Two-factor authentication
    tfa_enabled = Column(Boolean, default=False, nullable=False)
    tfa_secret = Column(String(255), nullable=True)
    backup_codes = Column(JSON, nullable=True)
    
    # Preferences
    timezone = Column(String(50), default="UTC", nullable=False)
    date_format = Column(String(20), default="YYYY-MM-DD", nullable=False)
    notifications_enabled = Column(Boolean, default=True, nullable=False)
    
    # Additional metadata
    lab_user_metadata = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)
    updated_by = Column(String(255), nullable=True)
    
    # Relationships
    manager = relationship("LabUser", remote_side=[id], back_populates="direct_reports")
    direct_reports = relationship("LabUser", back_populates="manager")
    samples = relationship("Sample", back_populates="lab_user")
    notification_logs = relationship("NotificationLog", back_populates="lab_user")
    
    # Indexes
    __table_args__ = (
        Index('ix_lab_users_role_status', 'role', 'status'),
        Index('ix_lab_users_department', 'department'),
        Index('ix_lab_users_employee_id', 'employee_id'),
        Index('ix_lab_users_last_activity', 'last_activity_at'),
    )
    
    def __repr__(self):
        return f"<LabUser(id={self.id}, email='{self.email}', role='{self.role}')>"
    
    @property
    def full_name(self) -> str:
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def is_active(self) -> bool:
        """Check if user is active"""
        return self.status == LabUserStatus.ACTIVE
    
    @property
    def is_locked(self) -> bool:
        """Check if user account is locked"""
        if self.locked_until and self.locked_until > datetime.utcnow():
            return True
        return False
    
    @property
    def is_admin(self) -> bool:
        """Check if user has admin role"""
        return self.role == LabUserRole.ADMIN
    
    @property
    def can_manage_samples(self) -> bool:
        """Check if user can manage samples"""
        return self.role in [
            LabUserRole.ADMIN,
            LabUserRole.LAB_MANAGER,
            LabUserRole.LAB_TECHNICIAN
        ]
    
    @property
    def can_view_reports(self) -> bool:
        """Check if user can view reports"""
        return self.role in [
            LabUserRole.ADMIN,
            LabUserRole.LAB_MANAGER,
            LabUserRole.DATA_ANALYST,
            LabUserRole.QUALITY_CONTROL,
            LabUserRole.VIEWER
        ]
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        if self.is_admin:
            return True
        
        if not self.permissions:
            return False
        
        return permission in self.permissions