"""
FastAPI router for sample management endpoints.
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload

from src.core.database import get_db
from src.core.auth import get_current_user, get_lab_user, get_vendor_user, get_customer_user
from src.models.sample import Sample, SampleStatus
from src.schemas.sample import (
    SampleCreate, SampleUpdate, SampleStatusUpdate, SampleResponse, 
    SampleListResponse, SampleProcessRequest, SampleProcessResponse,
    SampleStatusEnum
)
from src.services.sample_service import SampleService
from src.services.processing_service import ProcessingService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/samples")


@router.post("/submit", response_model=SampleResponse, status_code=status.HTTP_201_CREATED)
async def submit_sample(
    sample_data: SampleCreate,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit a new sample for processing.
    
    Supports submission from:
    - Vendor portal (vendor users)
    - Customer portal (customer users) 
    - Lab portal (lab users)
    """
    try:
        sample_service = SampleService(db)
        
        # Validate user permissions based on sample data
        if sample_data.vendor_id and current_user.get("user_type") != "vendor":
            if current_user.get("vendor_id") != sample_data.vendor_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Cannot submit sample for another vendor"
                )
        
        if sample_data.customer_id and current_user.get("user_type") not in ["customer", "lab_user"]:
            if current_user.get("customer_id") != sample_data.customer_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, 
                    detail="Cannot submit sample for another customer"
                )
        
        # Create sample
        sample = await sample_service.create_sample(sample_data, current_user["user_id"])
        
        # Send notifications in background
        background_tasks.add_task(
            sample_service.send_sample_received_notifications,
            sample.id
        )
        
        logger.info(f"Sample {sample.sample_id} submitted by user {current_user['user_id']}")
        return sample
        
    except Exception as e:
        logger.error(f"Error submitting sample: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit sample"
        )


@router.get("/{sample_id}", response_model=SampleResponse)
async def get_sample(
    sample_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get sample details by sample ID."""
    try:
        sample_service = SampleService(db)
        sample = await sample_service.get_sample_by_id(sample_id)
        
        if not sample:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample not found"
            )
        
        # Check permissions
        if not sample_service.can_access_sample(sample, current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to sample"
            )
        
        return sample
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting sample {sample_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve sample"
        )


@router.put("/{sample_id}", response_model=SampleResponse)
async def update_sample(
    sample_id: str,
    sample_update: SampleUpdate,
    current_user: Dict[str, Any] = Depends(get_lab_user),
    db: AsyncSession = Depends(get_db)
):
    """Update sample information. Lab users only."""
    try:
        sample_service = SampleService(db)
        sample = await sample_service.update_sample(sample_id, sample_update, current_user["user_id"])
        
        if not sample:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample not found"
            )
        
        logger.info(f"Sample {sample_id} updated by user {current_user['user_id']}")
        return sample
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating sample {sample_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update sample"
        )


@router.patch("/{sample_id}/status", response_model=SampleResponse)
async def update_sample_status(
    sample_id: str,
    status_update: SampleStatusUpdate,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_lab_user),
    db: AsyncSession = Depends(get_db)
):
    """Update sample status. Lab users only."""
    try:
        sample_service = SampleService(db)
        sample = await sample_service.update_sample_status(
            sample_id, 
            status_update.status, 
            status_update.notes,
            current_user["user_id"]
        )
        
        if not sample:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample not found"
            )
        
        # Send status update notifications in background
        background_tasks.add_task(
            sample_service.send_status_update_notifications,
            sample.id,
            status_update.status
        )
        
        logger.info(f"Sample {sample_id} status updated to {status_update.status} by user {current_user['user_id']}")
        return sample
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating sample status {sample_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update sample status"
        )


@router.post("/{sample_id}/process", response_model=SampleProcessResponse)
async def process_sample(
    sample_id: str,
    process_request: SampleProcessRequest,
    current_user: Dict[str, Any] = Depends(get_lab_user),
    db: AsyncSession = Depends(get_db)
):
    """Trigger sample processing. Lab users only."""
    try:
        sample_service = SampleService(db)
        processing_service = ProcessingService()
        
        # Get sample
        sample = await sample_service.get_sample_by_id(sample_id)
        if not sample:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample not found"
            )
        
        # Validate sample can be processed
        if sample.status not in [SampleStatus.RECEIVED, SampleStatus.IN_PROCESSING]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Sample cannot be processed in status: {sample.status}"
            )
        
        # Start processing
        job_id = await processing_service.start_sample_processing(
            sample_id=sample.id,
            processing_type=process_request.processing_type,
            priority=process_request.priority,
            metadata=process_request.metadata,
            user_id=current_user["user_id"]
        )
        
        # Update sample status
        await sample_service.update_sample_status(
            sample_id,
            SampleStatusEnum.IN_PROCESSING,
            f"Processing started with job ID: {job_id}",
            current_user["user_id"]
        )
        
        logger.info(f"Processing started for sample {sample_id} with job {job_id}")
        
        return SampleProcessResponse(
            sample_id=sample_id,
            processing_job_id=job_id,
            status="queued",
            estimated_completion=datetime.utcnow().replace(hour=datetime.utcnow().hour + 2)  # 2 hours estimate
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing sample {sample_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start sample processing"
        )


@router.get("", response_model=SampleListResponse)
async def list_samples(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[SampleStatusEnum] = Query(None, description="Filter by status"),
    sample_type: Optional[str] = Query(None, description="Filter by sample type"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    vendor_id: Optional[int] = Query(None, description="Filter by vendor ID"),
    search: Optional[str] = Query(None, description="Search in sample ID or participant ID"),
    date_from: Optional[datetime] = Query(None, description="Filter from date"),
    date_to: Optional[datetime] = Query(None, description="Filter to date"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List samples with filtering and pagination."""
    try:
        sample_service = SampleService(db)
        
        # Build filters based on user type and permissions
        filters = []
        
        # User-specific filtering
        if current_user.get("user_type") == "customer":
            filters.append(Sample.customer_id == current_user.get("customer_id"))
        elif current_user.get("user_type") == "vendor":
            filters.append(Sample.vendor_id == current_user.get("vendor_id"))
        # Lab users can see all samples (no additional filter)
        
        # Apply additional filters
        if status:
            filters.append(Sample.status == status.value)
        if sample_type:
            filters.append(Sample.sample_type == sample_type)
        if customer_id and current_user.get("user_type") == "lab_user":
            filters.append(Sample.customer_id == customer_id)
        if vendor_id and current_user.get("user_type") == "lab_user":
            filters.append(Sample.vendor_id == vendor_id)
        if search:
            filters.append(
                or_(
                    Sample.sample_id.ilike(f"%{search}%"),
                    Sample.participant_id.ilike(f"%{search}%")
                )
            )
        if date_from:
            filters.append(Sample.created_at >= date_from)
        if date_to:
            filters.append(Sample.created_at <= date_to)
        
        # Get samples with pagination
        samples, total = await sample_service.list_samples_paginated(
            page=page,
            page_size=page_size,
            filters=filters
        )
        
        total_pages = (total + page_size - 1) // page_size
        
        return SampleListResponse(
            samples=samples,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error(f"Error listing samples: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve samples"
        )


@router.delete("/{sample_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sample(
    sample_id: str,
    current_user: Dict[str, Any] = Depends(get_lab_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a sample. Lab users only. Sets status to cancelled instead of hard delete."""
    try:
        sample_service = SampleService(db)
        
        success = await sample_service.cancel_sample(sample_id, current_user["user_id"])
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample not found"
            )
        
        logger.info(f"Sample {sample_id} cancelled by user {current_user['user_id']}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling sample {sample_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel sample"
        )