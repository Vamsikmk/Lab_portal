from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any
from datetime import datetime, timedelta

from ..core.database import get_db
from ..models.sample import Sample
from ..models.report import Report
from ..models.customer import Customer
from ..services.external_db_service import external_db_service

router = APIRouter()

@router.get("/stats")
async def get_dashboard_stats() -> Dict[str, Any]:
    """Get dashboard statistics from external database"""
    try:
        # Fetch real data from external database
        stats = await external_db_service.get_dashboard_stats()
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/recent-samples")
async def get_recent_samples(limit: int = 5):
    """Get recent samples from external database"""
    try:
        # Fetch real data from external database
        samples = await external_db_service.get_recent_samples(limit=limit)
        return {"samples": samples}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/customer-insights")
async def get_customer_insights():
    """Get customer insights from external database"""
    try:
        insights = await external_db_service.get_customer_insights()
        return insights
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/recent-customers")
async def get_recent_customers(limit: int = 10):
    """Get recent customers from external database"""
    try:
        customers = await external_db_service.get_recent_customers(limit=limit)
        return {"customers": customers}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/products")
async def get_products(limit: int = 100, offset: int = 0):
    """Get products from external database"""
    try:
        products_data = await external_db_service.get_products(limit=limit, offset=offset)
        return products_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")