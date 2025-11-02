"""
Core package initialization.
"""

from .config import settings
from .database import get_db, create_tables, close_db_connection

# Temporarily disable auth imports to get server running
# from .auth import (
#     AuthService,
#     get_current_user,
#     get_lab_user,
#     get_vendor_user,
#     get_customer_user,
# )

__all__ = [
    "settings",
    "get_db",
    "create_tables", 
    "close_db_connection",
    # Temporarily disabled auth exports
    # "AuthService",
    # "get_current_user",
    # "get_lab_user",
    # "get_vendor_user",
    # "get_customer_user",
]