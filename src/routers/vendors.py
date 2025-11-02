"""
FastAPI router for vendor management endpoints.
"""
import logging
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.auth import get_current_user, get_lab_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/vendors")


@router.get("/me")
async def get_my_vendor_info(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current vendor's information."""
    # TODO: Implement vendor info retrieval
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("")
async def list_vendors(
    current_user: Dict[str, Any] = Depends(get_lab_user),
    db: AsyncSession = Depends(get_db)
):
    """List all vendors. Lab users only."""
    # TODO: Implement vendor listing
    raise HTTPException(status_code=501, detail="Not implemented")