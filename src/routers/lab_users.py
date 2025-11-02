"""
FastAPI router for lab user management endpoints.
"""
import logging
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.auth import get_current_user, get_lab_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/lab-users")


@router.get("/me")
async def get_my_profile(
    current_user: Dict[str, Any] = Depends(get_lab_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current lab user's profile."""
    # TODO: Implement lab user profile retrieval
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("")
async def list_lab_users(
    current_user: Dict[str, Any] = Depends(get_lab_user),
    db: AsyncSession = Depends(get_db)
):
    """List all lab users. Lab users only.""" 
    # TODO: Implement lab user listing
    raise HTTPException(status_code=501, detail="Not implemented")