"""
FastAPI router for sample management endpoints.
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, and_, or_, func

from src.core.database import get_db
from src.core.auth import get_current_user, get_lab_user, get_vendor_user, get_customer_user
from src.models.sample import Sample, SampleStatus
from src.schemas.sample import (
    SampleCreate, SampleUpdate, SampleStatusUpdate, SampleResponse, 
    SampleListResponse, SampleProcessRequest, SampleProcessResponse,
    SampleStatusEnum, LabSampleCreate
)
from src.services.sample_service import SampleService
from src.services.processing_service import ProcessingService
from src.services.external_db_service import ExternalDatabaseService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/samples")


@router.get("/test-customer/{customer_id}")
async def test_customer_endpoint(customer_id: int):
    """Simple test endpoint for customer validation"""
    return {
        "message": f"Testing customer {customer_id}",
        "customer_id": customer_id
    }


@router.get("/search-customers")
async def search_customers(q: str = "", limit: int = 10):
    """Search customers for autocomplete dropdown"""
    try:
        from sqlalchemy import create_engine, text
        from sqlalchemy.orm import sessionmaker
        
        DATABASE_URL = "postgresql://postgres:db_admin@vendor-portal-db.cszf6hop4o2t.us-east-2.rds.amazonaws.com:5432/mannbiome"
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        session = SessionLocal()
        
        # Search by exact Customer ID only
        query = text("""
            SELECT 
                user_id,
                first_name,
                last_name,
                email,
                phone,
                status
            FROM user_account 
            WHERE role = 'patient' 
            AND CAST(user_id AS TEXT) = :search_term
            ORDER BY user_id
            LIMIT :limit
        """)
        
        results = session.execute(query, {
            "search_term": q,
            "limit": limit
        }).fetchall()
        
        session.close()
        
        customers = []
        for result in results:
            customers.append({
                "customer_id": result[0],
                "first_name": result[1],
                "last_name": result[2],
                "full_name": f"{result[1]} {result[2]}",
                "email": result[3],
                "phone_number": result[4] if result[4] else "",
                "status": result[5],
                "display_text": f"{result[1]} {result[2]} (ID: {result[0]}) - {result[3]}"
            })
        
        return {"customers": customers}
        
    except Exception as e:
        logger.error(f"Error searching customers: {e}")
        return {"customers": []}


@router.post("/register-lab-sample", response_model=SampleResponse, status_code=status.HTTP_201_CREATED)
async def register_lab_sample(
    sample_data: LabSampleCreate,
    background_tasks: BackgroundTasks,
    # current_user: Dict[str, Any] = Depends(get_lab_user),  # Temporarily disabled for testing
    db: AsyncSession = Depends(get_db)
):
    """
    Register a physical sample brought to the lab by a customer.
    
    This endpoint is for lab staff to register samples when customers
    physically bring specimens to the lab facility.
    """
    try:
        sample_service = SampleService(db)
        external_db_service = ExternalDatabaseService()
        
        # Lab registration specific logic
        if not sample_data.customer_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Customer ID is required for lab sample registration"
            )
        
        # Validate customer exists in external database
        customer_exists = external_db_service.validate_customer_exists(sample_data.customer_id)
        if not customer_exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {sample_data.customer_id} not found in system"
            )
        
        # Get customer info for logging
        customer_info = external_db_service.get_customer_info(sample_data.customer_id)
        logger.info(f"Customer info retrieved: {customer_info}")
        
        if customer_info and 'first_name' in customer_info:
            logger.info(f"Registering sample for customer: {customer_info['first_name']} {customer_info['last_name']} (ID: {sample_data.customer_id})")
        else:
            logger.info(f"Registering sample for customer ID: {sample_data.customer_id} (customer info: {customer_info})")
        
        # Create sample with lab user as creator using the new lab-specific method  
        # This will automatically create local customer entry if needed
        sample = sample_service.create_lab_sample(sample_data, "lab_user_temp", customer_info)  # Pass customer info
        
        # Send notifications in background
        background_tasks.add_task(
            sample_service.send_sample_received_notifications,
            sample.id
        )
        
        logger.info(f"Lab sample {sample.sample_id} registered by temp lab user for customer {sample_data.customer_id}")
        return sample
        
    except Exception as e:
        logger.error(f"Error registering lab sample: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register lab sample"
        )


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
def update_sample_status(
    sample_id: str,
    status_update: SampleStatusUpdate,
    background_tasks: BackgroundTasks,
    # current_user: Dict[str, Any] = Depends(get_lab_user),  # Temporarily disabled
    db: Session = Depends(get_db)
):
    """Update sample status. Temporarily authentication disabled for testing."""
    try:
        sample_service = SampleService(db)
        sample = sample_service.update_sample_status_sync(
            sample_id, 
            status_update.status, 
            status_update.notes,
            "lab_user_temp"  # Temporary user for testing
        )
        
        if not sample:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample not found"
            )
        
        # Note: Background tasks disabled for sync version
        
        logger.info(f"Sample {sample_id} status updated to {status_update.status} by temp user")
        
        # Convert Sample object to SampleResponse
        sample_dict = {
            'id': sample.id,
            'sample_id': sample.sample_id,
            'sample_type': sample.sample_type.value if sample.sample_type else None,
            'status': sample.status.value if sample.status else None,
            'barcode': sample.barcode,
            'customer_id': sample.customer_id,
            'vendor_id': sample.vendor_id,
            'lab_user_id': sample.lab_user_id,
            'participant_id': sample.participant_id,
            'collection_date': sample.collection_date,
            'received_date': sample.received_date,
            'processing_started_at': sample.processing_started_at,
            'processing_completed_at': sample.processing_completed_at,
            'raw_data_s3_key': sample.raw_data_s3_key,
            'processed_data_s3_key': sample.processed_data_s3_key,
            'metadata': sample.sample_metadata,
            'notes': sample.notes,
            'processing_pipeline_version': sample.processing_pipeline_version,
            'processing_duration_seconds': sample.processing_duration_seconds,
            'processing_error_message': sample.processing_error_message,
            'quality_score': sample.quality_score,
            'sequence_count': sample.sequence_count,
            'created_at': sample.created_at,
            'updated_at': sample.updated_at,
            'created_by': sample.created_by,
            'updated_by': sample.updated_by
        }
        
        return SampleResponse(**sample_dict)
        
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
        if sample.status not in [SampleStatus.RECEIVED, SampleStatus.PROCESSING]:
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
    # current_user: Dict[str, Any] = Depends(get_current_user),  # Temporarily disabled for testing
    db: Session = Depends(get_db)
):
    """List samples with filtering and pagination."""
    try:
        sample_service = SampleService(db)
        
        # Build filters based on query parameters (authentication temporarily disabled)
        filters = []
        
        # Apply filters based on query parameters
        if status:
            filters.append(Sample.status == status.value)
        if sample_type:
            filters.append(Sample.sample_type == sample_type)
        if customer_id:
            filters.append(Sample.customer_id == customer_id)
        if vendor_id:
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
        samples, total = sample_service.list_samples_paginated(
            page=page,
            page_size=page_size,
            filters=filters
        )
        
        total_pages = (total + page_size - 1) // page_size
        
        # Convert Sample objects to SampleResponse objects and include customer info
        sample_responses = []
        for sample in samples:
            # Get customer name from relationship if available
            customer_name = None
            if sample.customer:
                customer_name = f"{sample.customer.first_name} {sample.customer.last_name}".strip()
                if not customer_name:  # If names are empty, use email as fallback
                    customer_name = sample.customer.email
            
            sample_dict = {
                'id': sample.id,
                'sample_id': sample.sample_id,
                'sample_type': sample.sample_type.value if sample.sample_type else None,
                'status': sample.status.value if sample.status else None,
                'barcode': sample.barcode,
                'customer_id': sample.customer_id,
                'vendor_id': sample.vendor_id,
                'lab_user_id': sample.lab_user_id,
                'participant_id': sample.participant_id,
                'collection_date': sample.collection_date,
                'received_date': sample.received_date,
                'processing_started_at': sample.processing_started_at,
                'processing_completed_at': sample.processing_completed_at,
                'raw_data_s3_key': sample.raw_data_s3_key,
                'processed_data_s3_key': sample.processed_data_s3_key,
                'metadata': sample.sample_metadata,  # Map sample_metadata to metadata
                'notes': sample.notes,
                'processing_pipeline_version': sample.processing_pipeline_version,
                'processing_duration_seconds': sample.processing_duration_seconds,
                'processing_error_message': sample.processing_error_message,
                'quality_score': sample.quality_score,
                'sequence_count': sample.sequence_count,
                'created_at': sample.created_at,
                'updated_at': sample.updated_at,
                'created_by': sample.created_by,
                'updated_by': sample.updated_by
            }
            
            # Add customer name to metadata for frontend access
            if sample_dict['metadata'] is None:
                sample_dict['metadata'] = {}
            sample_dict['metadata']['customer_name'] = customer_name
            
            sample_responses.append(SampleResponse(**sample_dict))
        
        return SampleListResponse(
            samples=sample_responses,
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


@router.post("/{sample_id}/upload-report")
async def upload_lab_report(
    sample_id: str,
    report_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_lab_user),  # Only lab users can upload reports
    db: AsyncSession = Depends(get_db)
):
    """
    Upload lab test results for a sample and trigger LLM processing.
    
    This endpoint allows lab staff to upload test results after analyzing
    a sample, which will then trigger the LLM pipeline to generate a 
    formatted report for customers and vendors.
    """
    try:
        sample_service = SampleService(db)
        
        # Get the sample
        sample = await sample_service.get_sample_by_id(sample_id)
        if not sample:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample not found"
            )
        
        # Update sample status to completed
        update_data = SampleStatusUpdate(
            status=SampleStatusEnum.PROCESSING_COMPLETE,
            processing_completed_at=datetime.utcnow()
        )
        
        updated_sample = await sample_service.update_sample_status(sample_id, update_data)
        
        # Create patient report entry
        from src.services.external_db_service import external_db_service
        session = external_db_service.get_external_db_session()
        
        try:
            from sqlalchemy import text
            insert_report_query = text("""
                INSERT INTO patient_reports (
                    upload_id, participant_id, lab_name, sample_id, 
                    upload_date, report_date, report_type, 
                    bacteria_data, extraction_status, analysis_status,
                    total_bacteria_count
                ) VALUES (
                    gen_random_uuid(), :participant_id, 'Lab Portal', :sample_id,
                    NOW(), CURRENT_DATE, 'Microbiome Analysis',
                    :bacteria_data, 'completed', 'completed', :bacteria_count
                )
            """)
            
            session.execute(insert_report_query, {
                "participant_id": sample.participant_id or str(sample.customer_id),
                "sample_id": sample.sample_id,
                "bacteria_data": report_data.get("bacteria_data", {}),
                "bacteria_count": report_data.get("total_bacteria_count", 0)
            })
            session.commit()
            
        finally:
            session.close()
        
        # Trigger LLM processing in background
        background_tasks.add_task(
            sample_service.trigger_llm_report_generation,
            sample.id,
            report_data
        )
        
        logger.info(f"Lab report uploaded for sample {sample_id} by user {current_user['user_id']}")
        
        return {
            "message": "Lab report uploaded successfully",
            "sample_id": sample_id,
            "status": "processing_complete",
            "llm_processing": "triggered"
        }
        
    except Exception as e:
        logger.error(f"Error uploading lab report: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload lab report"
        )