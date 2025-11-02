"""
AWS S3 service for file storage and management.
"""
import logging
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from typing import Optional, Dict, Any, BinaryIO
from datetime import datetime, timedelta
from urllib.parse import urlparse

from src.core.config import settings

logger = logging.getLogger(__name__)


class S3Service:
    """Service for AWS S3 file operations"""
    
    def __init__(self):
        self.bucket_name = settings.S3_BUCKET_NAME
        self.region = settings.S3_REGION
        
        try:
            if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=self.region
                )
            else:
                # Use IAM role or default credential chain
                self.s3_client = boto3.client('s3', region_name=self.region)
                
        except NoCredentialsError:
            logger.warning("AWS credentials not found. S3 operations will fail in production.")
            self.s3_client = None
    
    async def upload_file(
        self, 
        file_content: BinaryIO, 
        s3_key: str, 
        content_type: str = None,
        metadata: Dict[str, str] = None
    ) -> bool:
        """
        Upload a file to S3.
        
        Args:
            file_content: File-like object to upload
            s3_key: S3 object key (path)
            content_type: MIME type of the file
            metadata: Additional metadata to store with the file
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.s3_client:
            logger.error("S3 client not initialized")
            return False
        
        try:
            extra_args = {}
            
            if content_type:
                extra_args['ContentType'] = content_type
            
            if metadata:
                extra_args['Metadata'] = metadata
            
            # Add server-side encryption
            extra_args['ServerSideEncryption'] = 'AES256'
            
            self.s3_client.upload_fileobj(
                file_content,
                self.bucket_name,
                s3_key,
                ExtraArgs=extra_args
            )
            
            logger.info(f"File uploaded to S3: s3://{self.bucket_name}/{s3_key}")
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"S3 upload error ({error_code}): {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error uploading to S3: {e}")
            return False
    
    async def download_file(self, s3_key: str, local_path: str) -> bool:
        """
        Download a file from S3 to local path.
        
        Args:
            s3_key: S3 object key
            local_path: Local file path to save to
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.s3_client:
            logger.error("S3 client not initialized")
            return False
        
        try:
            self.s3_client.download_file(self.bucket_name, s3_key, local_path)
            logger.info(f"File downloaded from S3: {s3_key} -> {local_path}")
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchKey':
                logger.error(f"S3 object not found: {s3_key}")
            else:
                logger.error(f"S3 download error ({error_code}): {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error downloading from S3: {e}")
            return False
    
    async def generate_presigned_url(
        self, 
        s3_key: str, 
        expiration: int = 3600,
        http_method: str = 'GET'
    ) -> Optional[str]:
        """
        Generate a presigned URL for S3 object access.
        
        Args:
            s3_key: S3 object key
            expiration: URL expiration time in seconds (default 1 hour)
            http_method: HTTP method (GET, PUT, etc.)
            
        Returns:
            str: Presigned URL or None if error
        """
        if not self.s3_client:
            logger.error("S3 client not initialized")
            return None
        
        try:
            method_map = {
                'GET': 'get_object',
                'PUT': 'put_object',
                'DELETE': 'delete_object'
            }
            
            client_method = method_map.get(http_method.upper(), 'get_object')
            
            url = self.s3_client.generate_presigned_url(
                client_method,
                Params={'Bucket': self.bucket_name, 'Key': s3_key},
                ExpiresIn=expiration
            )
            
            logger.info(f"Generated presigned URL for {s3_key} (expires in {expiration}s)")
            return url
            
        except ClientError as e:
            logger.error(f"Error generating presigned URL: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error generating presigned URL: {e}")
            return None
    
    async def delete_file(self, s3_key: str) -> bool:
        """
        Delete a file from S3.
        
        Args:
            s3_key: S3 object key to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.s3_client:
            logger.error("S3 client not initialized")
            return False
        
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=s3_key)
            logger.info(f"File deleted from S3: {s3_key}")
            return True
            
        except ClientError as e:
            logger.error(f"Error deleting S3 object: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting S3 object: {e}")
            return False
    
    async def file_exists(self, s3_key: str) -> bool:
        """
        Check if a file exists in S3.
        
        Args:
            s3_key: S3 object key to check
            
        Returns:
            bool: True if file exists, False otherwise
        """
        if not self.s3_client:
            logger.error("S3 client not initialized")
            return False
        
        try:
            self.s3_client.head_object(Bucket=self.bucket_name, Key=s3_key)
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                return False
            logger.error(f"Error checking S3 object existence: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error checking S3 object: {e}")
            return False
    
    async def get_file_metadata(self, s3_key: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata for an S3 object.
        
        Args:
            s3_key: S3 object key
            
        Returns:
            dict: Object metadata or None if error
        """
        if not self.s3_client:
            logger.error("S3 client not initialized")
            return None
        
        try:
            response = self.s3_client.head_object(Bucket=self.bucket_name, Key=s3_key)
            
            return {
                'size': response.get('ContentLength'),
                'last_modified': response.get('LastModified'),
                'content_type': response.get('ContentType'),
                'etag': response.get('ETag', '').strip('"'),
                'metadata': response.get('Metadata', {}),
                'storage_class': response.get('StorageClass', 'STANDARD')
            }
            
        except ClientError as e:
            logger.error(f"Error getting S3 object metadata: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting S3 metadata: {e}")
            return None
    
    def generate_s3_key(self, prefix: str, filename: str, include_timestamp: bool = True) -> str:
        """
        Generate a standardized S3 key for file storage.
        
        Args:
            prefix: Key prefix (e.g., 'samples', 'reports')
            filename: Original filename
            include_timestamp: Whether to include timestamp in path
            
        Returns:
            str: Generated S3 key
        """
        if include_timestamp:
            now = datetime.utcnow()
            date_path = now.strftime("%Y/%m/%d")
            timestamp = now.strftime("%H%M%S")
            return f"{prefix}/{date_path}/{timestamp}_{filename}"
        else:
            return f"{prefix}/{filename}"