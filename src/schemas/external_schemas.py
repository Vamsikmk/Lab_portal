"""
Pydantic schemas for external database entities.
These schemas define the structure of data from the existing vendor/customer portal.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


class ExternalCustomer(BaseModel):
    """Customer schema from external database"""
    user_id: int
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    role: str
    status: str
    age: Optional[int] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    created_at: Optional[datetime] = None


class ExternalProduct(BaseModel):
    """Product schema from external database"""
    product_id: int
    vendor_id: Optional[int] = None
    name: str
    regular_price: Optional[float] = None
    sale_price: Optional[float] = None
    discount_percentage: Optional[float] = None
    impressions: Optional[int] = None
    description: Optional[str] = None
    image_path: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    clinical_status_id: Optional[int] = None


class ExternalVisit(BaseModel):
    """Visit schema from external database"""
    visit_id: int
    customer_id: int
    health_index: Optional[float] = None
    visit_date: Optional[datetime] = None
    notes: Optional[str] = None


class ExternalEngagement(BaseModel):
    """Engagement schema from external database"""
    engagement_id: int
    user_id: Optional[int] = None
    engagement_type: str  # 'click', 'view', etc.
    created_at: Optional[datetime] = None


class DashboardStatsResponse(BaseModel):
    """Dashboard statistics response schema"""
    totalSamples: int = 0
    pendingSamples: int = 0
    completedSamples: int = 0
    processingTime: float = 0.0
    reportsGenerated: int = 0
    activeCustomers: int = 0


class RecentSampleResponse(BaseModel):
    """Recent sample response schema"""
    id: str
    customerName: str
    sampleType: str
    status: str
    submittedAt: str
    priority: str = "medium"


class CustomerInsightsResponse(BaseModel):
    """Customer insights response schema"""
    total_customers: int = 0
    new_customers: int = 0
    avg_health_index: float = 0.0
    retention_rate: float = 0.0


class RecentCustomerResponse(BaseModel):
    """Recent customer response schema"""
    customer_id: int
    full_name: str
    signup_date: Optional[str] = None
    age: Optional[int] = None
    overall_health_index: Optional[float] = None
    visit_count: int = 0
    status: str
    health_status: str = "healthy"


class ProductResponse(BaseModel):
    """Product response schema"""
    product_id: int
    vendor_id: Optional[int] = None
    name: str
    regular_price: Optional[float] = None
    sale_price: Optional[float] = None
    discount_percentage: Optional[float] = None
    impressions: Optional[int] = None
    description: Optional[str] = None
    image_path: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    clinical_status_id: Optional[int] = None


class PaginatedProductsResponse(BaseModel):
    """Paginated products response schema"""
    success: bool = True
    total_count: int
    current_count: int
    limit: int
    offset: int
    products: List[ProductResponse]


class UserRegistrationRequest(BaseModel):
    """User registration request schema"""
    username: str
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    role: str
    status: str = "active"
    age: Optional[int] = None
    gender: Optional[str] = None
    phone: Optional[str] = None


class AuthToken(BaseModel):
    """Authentication token schema"""
    access_token: str
    token_type: str = "bearer"


class UserProfile(BaseModel):
    """User profile schema"""
    user_id: int
    username: str
    email: str
    first_name: str
    last_name: str
    role: str
    status: str
    created_at: Optional[datetime] = None
    disabled: bool = False


class APIResponse(BaseModel):
    """Generic API response schema"""
    success: bool = True
    message: Optional[str] = None
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Error response schema"""
    success: bool = False
    error: str
    detail: Optional[str] = None