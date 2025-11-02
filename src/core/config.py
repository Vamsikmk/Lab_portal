"""
Configuration settings for the Lab Portal application.
Uses pydantic-settings for environment variable management.
"""
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    DEBUG: bool = Field(default=False, description="Enable debug mode")
    SECRET_KEY: str = Field(..., description="Secret key for JWT encoding")
    API_VERSION: str = Field(default="v1", description="API version")
    
    # CORS & Security
    CORS_ORIGINS: str = Field(
        default="http://localhost:3000,http://localhost:8080", 
        description="Allowed CORS origins (comma-separated)"
    )
    ALLOWED_HOSTS: str = Field(
        default="localhost,127.0.0.1", 
        description="Allowed hosts for production (comma-separated)"
    )
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://lab_user:lab_password@localhost:5432/lab_portal_db",
        description="PostgreSQL connection URL"
    )
    DATABASE_POOL_SIZE: int = Field(default=10, description="Database connection pool size")
    DATABASE_MAX_OVERFLOW: int = Field(default=20, description="Database max overflow connections")
    
    # Redis & Celery
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL for Celery broker"
    )
    CELERY_BROKER_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Celery broker URL"
    )
    CELERY_RESULT_BACKEND: str = Field(
        default="redis://localhost:6379/0",
        description="Celery result backend URL"
    )
    
    # JWT Authentication
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT encoding algorithm")
    JWT_EXPIRATION_TIME: int = Field(default=3600, description="JWT expiration time in seconds")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="Access token expiration in minutes")
    
    # AWS Settings
    AWS_REGION: str = Field(default="us-east-1", description="AWS region")
    AWS_ACCESS_KEY_ID: Optional[str] = Field(default=None, description="AWS access key ID")
    AWS_SECRET_ACCESS_KEY: Optional[str] = Field(default=None, description="AWS secret access key")
    
    # S3 Configuration
    S3_BUCKET_NAME: str = Field(default="lab-portal-files", description="S3 bucket for file storage")
    S3_REGION: str = Field(default="us-east-1", description="S3 bucket region")
    
    # SES Configuration
    SES_REGION: str = Field(default="us-east-1", description="SES region for email notifications")
    SES_FROM_EMAIL: str = Field(
        default="noreply@labportal.com", 
        description="Default sender email for notifications"
    )
    
    # Lambda Configuration
    FASTQ_PROCESSOR_LAMBDA_NAME: str = Field(
        default="fastq-processor",
        description="Lambda function name for FastQ processing"
    )
    LLM_REPORT_GENERATOR_LAMBDA_NAME: str = Field(
        default="llm-report-generator",
        description="Lambda function name for LLM report generation"
    )
    
    # External API URLs
    CUSTOMER_PORTAL_API_URL: str = Field(
        default="https://api.customer-portal.com",
        description="Customer portal API base URL"
    )
    VENDOR_PORTAL_API_URL: str = Field(
        default="https://api.vendor-portal.com",
        description="Vendor portal API base URL"
    )
    FASTQ_PROCESSING_API_URL: str = Field(
        default="https://api.fastq-processor.com",
        description="FastQ processing API base URL"
    )
    
    # Notification Settings
    ENABLE_EMAIL_NOTIFICATIONS: bool = Field(default=True, description="Enable email notifications")
    ENABLE_SMS_NOTIFICATIONS: bool = Field(default=False, description="Enable SMS notifications")
    ENABLE_WEBHOOK_NOTIFICATIONS: bool = Field(default=True, description="Enable webhook notifications")
    
    # Twilio (for SMS notifications)
    TWILIO_ACCOUNT_SID: Optional[str] = Field(default=None, description="Twilio account SID")
    TWILIO_AUTH_TOKEN: Optional[str] = Field(default=None, description="Twilio auth token")
    TWILIO_FROM_NUMBER: Optional[str] = Field(default=None, description="Twilio sender phone number")
    TWILIO_PHONE_NUMBER: Optional[str] = Field(default=None, description="Twilio phone number")
    
    # File Upload Settings
    MAX_FILE_SIZE: int = Field(default=100 * 1024 * 1024, description="Max file size in bytes (100MB)")
    ALLOWED_FILE_EXTENSIONS: List[str] = Field(
        default=[".fastq", ".fq", ".fastq.gz", ".fq.gz", ".txt", ".csv"],
        description="Allowed file extensions for upload"
    )
    
    # Processing Settings
    DEFAULT_PROCESSING_TIMEOUT: int = Field(default=3600, description="Default processing timeout in seconds")
    MAX_CONCURRENT_PROCESSING: int = Field(default=5, description="Maximum concurrent processing tasks")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    LOG_FORMAT: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log format string"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
    
    @property
    def allowed_hosts_list(self) -> List[str]:
        """Parse allowed hosts from comma-separated string"""
        return [host.strip() for host in self.ALLOWED_HOSTS.split(",") if host.strip()]


# Create settings instance
settings = Settings()