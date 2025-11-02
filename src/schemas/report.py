"""
Pydantic schemas for report-related API requests and responses.
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum

from pydantic import BaseModel, Field, validator, ConfigDict

from src.models.report import ReportStatus, ReportType


# Enums for API
class ReportStatusEnum(str, Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"
    DELIVERED = "delivered"


class ReportTypeEnum(str, Enum):
    BASIC_ANALYSIS = "basic_analysis"
    COMPREHENSIVE = "comprehensive"
    LLM_ENHANCED = "llm_enhanced"
    CLINICAL = "clinical"
    RESEARCH = "research"


# Base schemas
class ReportBase(BaseModel):
    """Base schema for report data"""
    report_type: ReportTypeEnum = Field(..., description="Type of report to generate")
    version: str = Field(default="1.0", description="Report version")

    @validator('version')
    def validate_version(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Version cannot be empty')
        return v.strip()


class ReportCreate(ReportBase):
    """Schema for creating a new report"""
    sample_id: int = Field(..., description="Sample ID for the report")
    priority: int = Field(default=5, ge=1, le=10, description="Generation priority")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Report generation metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "sample_id": 123,
                "report_type": "llm_enhanced",
                "version": "2.0",
                "priority": 3,
                "metadata": {
                    "include_recommendations": True,
                    "detailed_taxonomy": True,
                    "comparison_baseline": "healthy_adult"
                }
            }
        }


class ReportUpdate(BaseModel):
    """Schema for updating report information"""
    status: Optional[ReportStatusEnum] = None
    summary: Optional[str] = None
    results_json: Optional[Dict[str, Any]] = None
    diversity_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    dominant_phylum: Optional[str] = None
    dominant_genus: Optional[str] = None
    bacterial_count: Optional[int] = Field(None, ge=0)
    llm_interpretation: Optional[str] = None
    llm_recommendations: Optional[str] = None
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    quality_flags: Optional[List[str]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed",
                "diversity_score": 0.75,
                "dominant_phylum": "Firmicutes",
                "dominant_genus": "Bifidobacterium",
                "bacterial_count": 2500000,
                "confidence_score": 0.92,
                "llm_interpretation": "The microbiome shows good diversity..."
            }
        }


class ReportResponse(ReportBase):
    """Schema for report response data"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="Internal report ID")
    report_id: str = Field(..., description="Unique report identifier")
    sample_id: int = Field(..., description="Associated sample ID")
    status: ReportStatusEnum = Field(..., description="Current report status")
    
    # File storage
    pdf_s3_key: Optional[str] = None
    json_s3_key: Optional[str] = None
    raw_results_s3_key: Optional[str] = None
    
    # Report content
    summary: Optional[str] = None
    results_json: Optional[Dict[str, Any]] = None
    
    # Analysis metrics
    diversity_score: Optional[float] = None
    dominant_phylum: Optional[str] = None
    dominant_genus: Optional[str] = None
    bacterial_count: Optional[int] = None
    
    # LLM content
    llm_interpretation: Optional[str] = None
    llm_recommendations: Optional[str] = None
    llm_model_version: Optional[str] = None
    
    # Quality and confidence
    confidence_score: Optional[float] = None
    quality_flags: Optional[List[str]] = None
    
    # Processing timestamps
    generation_started_at: Optional[datetime] = None
    generation_completed_at: Optional[datetime] = None
    generation_duration_seconds: Optional[float] = None
    
    # Delivery info
    delivered_at: Optional[datetime] = None
    delivery_method: Optional[str] = None
    download_count: int = Field(default=0)
    last_accessed_at: Optional[datetime] = None
    
    # Error info
    error_message: Optional[str] = None
    
    # Audit fields
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None


class ReportListResponse(BaseModel):
    """Schema for paginated report list response"""
    reports: List[ReportResponse] = Field(..., description="List of reports")
    total: int = Field(..., description="Total number of reports")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")

    class Config:
        json_schema_extra = {
            "example": {
                "reports": [],
                "total": 75,
                "page": 1,
                "page_size": 10,
                "total_pages": 8
            }
        }


class ReportUploadRequest(BaseModel):
    """Schema for uploading report files"""
    report_id: str = Field(..., description="Report identifier")
    file_type: str = Field(..., description="Type of file (pdf, json, raw)")
    s3_key: str = Field(..., description="S3 key where file is stored")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Upload metadata")

    @validator('file_type')
    def validate_file_type(cls, v):
        allowed_types = ['pdf', 'json', 'raw', 'csv', 'xlsx']
        if v not in allowed_types:
            raise ValueError(f'File type must be one of: {allowed_types}')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "report_id": "RPT001",
                "file_type": "pdf",
                "s3_key": "reports/2024/01/RPT001_final.pdf",
                "metadata": {
                    "file_size": 2048576,
                    "checksum": "abc123def456"
                }
            }
        }


class LLMReportRequest(BaseModel):
    """Schema for requesting LLM-powered report generation"""
    sample_id: int = Field(..., description="Sample ID for LLM analysis")
    analysis_type: str = Field(default="comprehensive", description="Type of LLM analysis")
    include_recommendations: bool = Field(default=True, description="Include health recommendations")
    comparison_baseline: Optional[str] = Field(None, description="Baseline for comparison")
    custom_prompt: Optional[str] = Field(None, description="Custom prompt for LLM")

    class Config:
        json_schema_extra = {
            "example": {
                "sample_id": 123,
                "analysis_type": "comprehensive",
                "include_recommendations": True,
                "comparison_baseline": "healthy_adult_us",
                "custom_prompt": "Focus on digestive health indicators"
            }
        }


class LLMReportResponse(BaseModel):
    """Schema for LLM report generation response"""
    job_id: str = Field(..., description="LLM processing job ID")
    sample_id: int = Field(..., description="Sample ID")
    status: str = Field(..., description="LLM processing status")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")

    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "llm_job_xyz789",
                "sample_id": 123,
                "status": "queued",
                "estimated_completion": "2024-01-16T18:00:00Z"
            }
        }


class ReportDownloadResponse(BaseModel):
    """Schema for report download links"""
    report_id: str = Field(..., description="Report identifier")
    download_urls: Dict[str, str] = Field(..., description="Download URLs by file type")
    expires_at: datetime = Field(..., description="URL expiration time")

    class Config:
        json_schema_extra = {
            "example": {
                "report_id": "RPT001",
                "download_urls": {
                    "pdf": "https://s3.amazonaws.com/...",
                    "json": "https://s3.amazonaws.com/..."
                },
                "expires_at": "2024-01-17T10:00:00Z"
            }
        }