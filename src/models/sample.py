"""
SQLAlchemy models for the Lab Portal application.
Defines the database schema for sample tracking and management.
"""
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional, List

from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Text, 
    ForeignKey, Enum, Float, JSON, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.core.database import Base


class SampleStatus(PyEnum):
    """Sample processing status enumeration"""
    PENDING_COLLECTION = "pending_collection"
    RECEIVED = "received"
    IN_PROCESSING = "in_processing" 
    PROCESSING_COMPLETE = "processing_complete"
    REPORT_GENERATED = "report_generated"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SampleType(PyEnum):
    """Sample type enumeration"""
    STOOL = "stool"
    SALIVA = "saliva"
    SKIN = "skin"
    VAGINAL = "vaginal"
    ORAL = "oral"
    OTHER = "other"


class Sample(Base):
    """Sample model for tracking microbiome samples"""
    __tablename__ = "samples"
    
    # Primary identification
    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(String(50), unique=True, nullable=False, index=True)
    barcode = Column(String(100), unique=True, nullable=True, index=True)
    
    # Status and type
    status = Column(Enum(SampleStatus), default=SampleStatus.PENDING_COLLECTION, nullable=False)
    sample_type = Column(Enum(SampleType), nullable=False)
    
    # Ownership and relationships
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=True)
    lab_user_id = Column(Integer, ForeignKey("lab_users.id"), nullable=True)
    
    # Sample metadata
    participant_id = Column(String(100), nullable=True)  # For vendor samples
    collection_date = Column(DateTime, nullable=True)
    received_date = Column(DateTime, nullable=True)
    processing_started_at = Column(DateTime, nullable=True)
    processing_completed_at = Column(DateTime, nullable=True)
    
    # File storage
    raw_data_s3_key = Column(String(500), nullable=True)  # S3 path to raw FASTQ files
    processed_data_s3_key = Column(String(500), nullable=True)  # S3 path to processed data
    
    # Additional metadata
    sample_metadata = Column(JSON, nullable=True)  # Flexible storage for additional sample info
    notes = Column(Text, nullable=True)
    
    # Processing information
    processing_pipeline_version = Column(String(50), nullable=True)
    processing_duration_seconds = Column(Float, nullable=True)
    processing_error_message = Column(Text, nullable=True)
    
    # Quality metrics
    quality_score = Column(Float, nullable=True)
    sequence_count = Column(Integer, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)
    updated_by = Column(String(255), nullable=True)
    
    # Relationships
    customer = relationship("Customer", back_populates="samples")
    vendor = relationship("Vendor", back_populates="samples")
    lab_user = relationship("LabUser", back_populates="samples")
    reports = relationship("Report", back_populates="sample")
    notification_logs = relationship("NotificationLog", back_populates="sample")
    
    # Indexes for performance
    __table_args__ = (
        Index('ix_samples_status_created', 'status', 'created_at'),
        Index('ix_samples_customer_status', 'customer_id', 'status'),
        Index('ix_samples_vendor_status', 'vendor_id', 'status'),
    )
    
    def __repr__(self):
        return f"<Sample(id={self.id}, sample_id='{self.sample_id}', status='{self.status}')>"
    
    @property
    def is_processing_complete(self) -> bool:
        """Check if sample processing is complete"""
        return self.status in [
            SampleStatus.PROCESSING_COMPLETE,
            SampleStatus.REPORT_GENERATED,
            SampleStatus.DELIVERED
        ]
    
    @property
    def processing_time_seconds(self) -> Optional[float]:
        """Calculate processing time in seconds"""
        if self.processing_started_at and self.processing_completed_at:
            delta = self.processing_completed_at - self.processing_started_at
            return delta.total_seconds()
        return None