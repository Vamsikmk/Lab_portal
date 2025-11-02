"""
Pydantic schemas for sample-related API requests and responses.
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum

from pydantic import BaseModel, Field, validator, ConfigDict

from src.models.sample import SampleStatus, SampleType


# Enums for API
class SampleStatusEnum(str, Enum):
    PENDING_COLLECTION = "pending_collection"
    RECEIVED = "received" 
    IN_PROCESSING = "in_processing"
    PROCESSING_COMPLETE = "processing_complete"
    REPORT_GENERATED = "report_generated"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SampleTypeEnum(str, Enum):
    STOOL = "stool"
    SALIVA = "saliva"
    SKIN = "skin"
    VAGINAL = "vaginal"
    ORAL = "oral"
    OTHER = "other"


# Base schemas
class SampleBase(BaseModel):
    """Base schema for sample data"""
    sample_id: str = Field(..., description="Unique sample identifier")
    sample_type: SampleTypeEnum = Field(..., description="Type of biological sample")
    participant_id: Optional[str] = Field(None, description="Participant ID for vendor samples")
    collection_date: Optional[datetime] = Field(None, description="Date sample was collected")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional sample metadata")
    notes: Optional[str] = Field(None, description="Sample notes")

    @validator('sample_id')
    def validate_sample_id(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Sample ID cannot be empty')
        if len(v) > 50:
            raise ValueError('Sample ID must be 50 characters or less')
        return v.strip().upper()


class SampleCreate(SampleBase):
    """Schema for creating a new sample"""
    customer_id: Optional[int] = Field(None, description="Customer ID (for direct customer samples)")
    vendor_id: Optional[int] = Field(None, description="Vendor ID (for vendor samples)")
    barcode: Optional[str] = Field(None, description="Sample barcode")

    @validator('barcode')
    def validate_barcode(cls, v):
        if v and len(v) > 100:
            raise ValueError('Barcode must be 100 characters or less')
        return v.strip().upper() if v else None

    class Config:
        json_schema_extra = {
            "example": {
                "sample_id": "SMPL001",
                "sample_type": "stool",
                "customer_id": 123,
                "vendor_id": None,
                "participant_id": "PART456",
                "collection_date": "2024-01-15T10:00:00Z",
                "barcode": "BC123456789",
                "metadata": {
                    "collection_method": "home_kit",
                    "preservative": "none"
                },
                "notes": "Sample collected using home kit"
            }
        }


class LabSampleCreate(BaseModel):
    """Schema for lab sample registration - minimal fields, others auto-generated"""
    customer_id: int = Field(..., description="Customer ID (required)")
    sample_type: SampleTypeEnum = Field(..., description="Type of biological sample")
    notes: Optional[str] = Field(None, description="Sample notes")

    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": 264,
                "sample_type": "stool",
                "notes": "Sample brought to lab by customer"
            }
        }


class SampleUpdate(BaseModel):
    """Schema for updating sample information"""
    sample_type: Optional[SampleTypeEnum] = None
    status: Optional[SampleStatusEnum] = None
    received_date: Optional[datetime] = None
    processing_started_at: Optional[datetime] = None
    processing_completed_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    quality_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    sequence_count: Optional[int] = Field(None, ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "status": "in_processing",
                "processing_started_at": "2024-01-16T08:30:00Z",
                "notes": "Processing started - preliminary analysis complete"
            }
        }


class SampleStatusUpdate(BaseModel):
    """Schema for updating sample status only"""
    status: SampleStatusEnum = Field(..., description="New sample status")
    notes: Optional[str] = Field(None, description="Status update notes")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "processing_complete",
                "notes": "FastQ processing completed successfully"
            }
        }


class SampleResponse(SampleBase):
    """Schema for sample response data"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="Internal sample ID")
    status: SampleStatusEnum = Field(..., description="Current sample status")
    barcode: Optional[str] = Field(None, description="Sample barcode")
    
    # Relationships
    customer_id: Optional[int] = None
    vendor_id: Optional[int] = None
    lab_user_id: Optional[int] = None
    
    # Processing timestamps
    received_date: Optional[datetime] = None
    processing_started_at: Optional[datetime] = None
    processing_completed_at: Optional[datetime] = None
    
    # File storage
    raw_data_s3_key: Optional[str] = None
    processed_data_s3_key: Optional[str] = None
    
    # Quality metrics
    quality_score: Optional[float] = None
    sequence_count: Optional[int] = None
    
    # Processing info
    processing_pipeline_version: Optional[str] = None
    processing_duration_seconds: Optional[float] = None
    processing_error_message: Optional[str] = None
    
    # Audit fields
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None

    @property
    def is_processing_complete(self) -> bool:
        """Check if sample processing is complete"""
        return self.status in ["processing_complete", "report_generated", "delivered"]


class SampleListResponse(BaseModel):
    """Schema for paginated sample list response"""
    samples: List[SampleResponse] = Field(..., description="List of samples")
    total: int = Field(..., description="Total number of samples")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")

    class Config:
        json_schema_extra = {
            "example": {
                "samples": [],
                "total": 150,
                "page": 1,
                "page_size": 20,
                "total_pages": 8
            }
        }


class SampleProcessRequest(BaseModel):
    """Schema for requesting sample processing"""
    processing_type: str = Field(default="standard", description="Type of processing to perform")
    priority: int = Field(default=5, ge=1, le=10, description="Processing priority (1=highest)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Processing metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "processing_type": "comprehensive",
                "priority": 3,
                "metadata": {
                    "analysis_depth": "full",
                    "include_llm_interpretation": True
                }
            }
        }


class SampleProcessResponse(BaseModel):
    """Schema for sample processing response"""
    sample_id: str = Field(..., description="Sample identifier")
    processing_job_id: str = Field(..., description="Processing job identifier")
    status: str = Field(..., description="Processing status")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")

    class Config:
        json_schema_extra = {
            "example": {
                "sample_id": "SMPl001",
                "processing_job_id": "job_abc123",
                "status": "queued",
                "estimated_completion": "2024-01-16T16:30:00Z"
            }
        }