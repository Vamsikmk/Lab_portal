"""
Report model for storing microbiome analysis reports.
"""
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Text, 
    ForeignKey, Enum, Float, JSON, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.core.database import Base


class ReportStatus(PyEnum):
    """Report generation status"""
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"
    DELIVERED = "delivered"


class ReportType(PyEnum):
    """Report type enumeration"""
    BASIC_ANALYSIS = "basic_analysis"
    COMPREHENSIVE = "comprehensive"
    LLM_ENHANCED = "llm_enhanced"
    CLINICAL = "clinical"
    RESEARCH = "research"


class Report(Base):
    """Report model for microbiome analysis results"""
    __tablename__ = "reports"
    
    # Primary identification
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(String(50), unique=True, nullable=False, index=True)
    
    # Sample relationship
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    
    # Report metadata
    report_type = Column(Enum(ReportType), nullable=False)
    status = Column(Enum(ReportStatus), default=ReportStatus.PENDING, nullable=False)
    version = Column(String(20), nullable=False, default="1.0")
    
    # File storage
    pdf_s3_key = Column(String(500), nullable=True)  # S3 path to PDF report
    json_s3_key = Column(String(500), nullable=True)  # S3 path to JSON data
    raw_results_s3_key = Column(String(500), nullable=True)  # S3 path to raw analysis results
    
    # Report content (for quick access without S3)
    summary = Column(Text, nullable=True)  # Executive summary
    results_json = Column(JSON, nullable=True)  # Structured results data
    
    # Analysis metrics
    diversity_score = Column(Float, nullable=True)
    dominant_phylum = Column(String(100), nullable=True)
    dominant_genus = Column(String(100), nullable=True)
    bacterial_count = Column(Integer, nullable=True)
    
    # LLM-generated content
    llm_interpretation = Column(Text, nullable=True)
    llm_recommendations = Column(Text, nullable=True)
    llm_model_version = Column(String(50), nullable=True)
    
    # Quality and confidence
    confidence_score = Column(Float, nullable=True)
    quality_flags = Column(JSON, nullable=True)  # Array of quality issues
    
    # Processing information
    generation_started_at = Column(DateTime, nullable=True)
    generation_completed_at = Column(DateTime, nullable=True)
    generation_duration_seconds = Column(Float, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Delivery tracking
    delivered_at = Column(DateTime, nullable=True)
    delivery_method = Column(String(50), nullable=True)  # email, portal, api
    download_count = Column(Integer, default=0, nullable=False)
    last_accessed_at = Column(DateTime, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)
    
    # Relationships
    sample = relationship("Sample", back_populates="reports")
    notification_logs = relationship("NotificationLog", back_populates="report")
    
    # Indexes
    __table_args__ = (
        Index('ix_reports_sample_status', 'sample_id', 'status'),
        Index('ix_reports_type_created', 'report_type', 'created_at'),
        Index('ix_reports_status_created', 'status', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Report(id={self.id}, report_id='{self.report_id}', status='{self.status}')>"
    
    @property
    def is_complete(self) -> bool:
        """Check if report generation is complete"""
        return self.status == ReportStatus.COMPLETED
    
    @property
    def is_delivered(self) -> bool:
        """Check if report has been delivered"""
        return self.status == ReportStatus.DELIVERED
    
    @property
    def generation_time_seconds(self) -> Optional[float]:
        """Calculate report generation time in seconds"""
        if self.generation_started_at and self.generation_completed_at:
            delta = self.generation_completed_at - self.generation_started_at
            return delta.total_seconds()
        return None