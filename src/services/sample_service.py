"""
Service layer for sample management business logic.
"""
import logging
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, update
from sqlalchemy.orm import selectinload

from src.models.sample import Sample, SampleStatus, SampleType
from src.schemas.sample import SampleCreate, SampleUpdate, SampleStatusEnum

logger = logging.getLogger(__name__)


class SampleService:
    """Service for sample management operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_sample(self, sample_data: SampleCreate, created_by: str) -> Sample:
        """Create a new sample"""
        try:
            # Generate unique sample ID if not provided or check uniqueness
            sample_id = sample_data.sample_id
            if await self._sample_id_exists(sample_id):
                raise ValueError(f"Sample ID {sample_id} already exists")
            
            # Create sample instance
            sample = Sample(
                sample_id=sample_id,
                sample_type=SampleType(sample_data.sample_type.value),
                status=SampleStatus.PENDING_COLLECTION,
                customer_id=sample_data.customer_id,
                vendor_id=sample_data.vendor_id,
                participant_id=sample_data.participant_id,
                collection_date=sample_data.collection_date,
                barcode=sample_data.barcode,
                metadata=sample_data.metadata,
                notes=sample_data.notes,
                created_by=created_by,
                updated_by=created_by
            )
            
            self.db.add(sample)
            await self.db.commit()
            await self.db.refresh(sample)
            
            logger.info(f"Sample {sample.sample_id} created successfully")
            return sample
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error creating sample: {e}")
            raise
    
    async def get_sample_by_id(self, sample_id: str) -> Optional[Sample]:
        """Get sample by sample_id"""
        try:
            result = await self.db.execute(
                select(Sample)
                .options(
                    selectinload(Sample.customer),
                    selectinload(Sample.vendor),
                    selectinload(Sample.lab_user),
                    selectinload(Sample.reports)
                )
                .where(Sample.sample_id == sample_id)
            )
            return result.scalar_one_or_none()
            
        except Exception as e:
            logger.error(f"Error getting sample {sample_id}: {e}")
            raise
    
    async def update_sample(
        self, 
        sample_id: str, 
        sample_update: SampleUpdate, 
        updated_by: str
    ) -> Optional[Sample]:
        """Update sample information"""
        try:
            # Get existing sample
            sample = await self.get_sample_by_id(sample_id)
            if not sample:
                return None
            
            # Update fields
            update_data = sample_update.model_dump(exclude_unset=True)
            
            for field, value in update_data.items():
                if hasattr(sample, field):
                    setattr(sample, field, value)
            
            sample.updated_by = updated_by
            sample.updated_at = datetime.utcnow()
            
            await self.db.commit()
            await self.db.refresh(sample)
            
            logger.info(f"Sample {sample_id} updated successfully")
            return sample
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error updating sample {sample_id}: {e}")
            raise
    
    async def update_sample_status(
        self, 
        sample_id: str, 
        new_status: SampleStatusEnum, 
        notes: Optional[str] = None,
        updated_by: str = None
    ) -> Optional[Sample]:
        """Update sample status with automatic timestamp handling"""
        try:
            sample = await self.get_sample_by_id(sample_id)
            if not sample:
                return None
            
            old_status = sample.status
            sample.status = SampleStatus(new_status.value)
            
            # Update timestamps based on status
            now = datetime.utcnow()
            if new_status == SampleStatusEnum.RECEIVED:
                sample.received_date = now
            elif new_status == SampleStatusEnum.IN_PROCESSING:
                sample.processing_started_at = now
            elif new_status in [SampleStatusEnum.PROCESSING_COMPLETE, SampleStatusEnum.REPORT_GENERATED]:
                sample.processing_completed_at = now
            
            # Add notes if provided
            if notes:
                existing_notes = sample.notes or ""
                timestamp_note = f"[{now.isoformat()}] Status: {old_status} -> {new_status}"
                if notes:
                    timestamp_note += f" - {notes}"
                sample.notes = f"{existing_notes}\n{timestamp_note}".strip()
            
            sample.updated_by = updated_by
            sample.updated_at = now
            
            await self.db.commit()
            await self.db.refresh(sample)
            
            logger.info(f"Sample {sample_id} status updated from {old_status} to {new_status}")
            return sample
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error updating sample status {sample_id}: {e}")
            raise
    
    async def list_samples_paginated(
        self,
        page: int = 1,
        page_size: int = 20,
        filters: List[Any] = None
    ) -> Tuple[List[Sample], int]:
        """List samples with pagination and filtering"""
        try:
            # Build query
            query = select(Sample).options(
                selectinload(Sample.customer),
                selectinload(Sample.vendor),
                selectinload(Sample.lab_user)
            )
            
            # Apply filters
            if filters:
                query = query.where(and_(*filters))
            
            # Order by created_at desc
            query = query.order_by(Sample.created_at.desc())
            
            # Get total count
            count_query = select(func.count(Sample.id))
            if filters:
                count_query = count_query.where(and_(*filters))
            
            total_result = await self.db.execute(count_query)
            total = total_result.scalar()
            
            # Apply pagination
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)
            
            # Execute query
            result = await self.db.execute(query)
            samples = result.scalars().all()
            
            return list(samples), total
            
        except Exception as e:
            logger.error(f"Error listing samples: {e}")
            raise
    
    async def cancel_sample(self, sample_id: str, updated_by: str) -> bool:
        """Cancel a sample (soft delete by setting status)"""
        try:
            sample = await self.get_sample_by_id(sample_id)
            if not sample:
                return False
            
            sample.status = SampleStatus.CANCELLED
            sample.updated_by = updated_by
            sample.updated_at = datetime.utcnow()
            
            # Add cancellation note
            note = f"[{datetime.utcnow().isoformat()}] Sample cancelled by {updated_by}"
            sample.notes = f"{sample.notes}\n{note}".strip() if sample.notes else note
            
            await self.db.commit()
            
            logger.info(f"Sample {sample_id} cancelled by {updated_by}")
            return True
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error cancelling sample {sample_id}: {e}")
            raise
    
    def can_access_sample(self, sample: Sample, user: Dict[str, Any]) -> bool:
        """Check if user can access the sample"""
        user_type = user.get("user_type")
        
        # Lab users can access all samples
        if user_type == "lab_user":
            return True
        
        # Customers can only access their own samples
        if user_type == "customer":
            return sample.customer_id == user.get("customer_id")
        
        # Vendors can only access their own samples
        if user_type == "vendor":
            return sample.vendor_id == user.get("vendor_id")
        
        return False
    
    async def send_sample_received_notifications(self, sample_id: int):
        """Send notifications when sample is received (background task)"""
        # TODO: Implement notification sending logic
        logger.info(f"TODO: Send sample received notifications for sample {sample_id}")
    
    async def send_status_update_notifications(self, sample_id: int, new_status: SampleStatusEnum):
        """Send notifications when sample status changes (background task)"""
        # TODO: Implement status update notification logic
        logger.info(f"TODO: Send status update notifications for sample {sample_id}, status: {new_status}")
    
    async def _sample_id_exists(self, sample_id: str) -> bool:
        """Check if sample ID already exists"""
        result = await self.db.execute(
            select(func.count(Sample.id)).where(Sample.sample_id == sample_id)
        )
        count = result.scalar()
        return count > 0