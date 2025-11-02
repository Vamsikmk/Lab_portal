"""
AWS Lambda service for invoking processing functions.
"""
import logging
import json
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from typing import Dict, Any, Optional

from src.core.config import settings

logger = logging.getLogger(__name__)


class LambdaService:
    """Service for AWS Lambda function invocation"""
    
    def __init__(self):
        self.region = settings.AWS_REGION
        self.fastq_processor_function = settings.FASTQ_PROCESSOR_LAMBDA_NAME
        self.llm_report_generator_function = settings.LLM_REPORT_GENERATOR_LAMBDA_NAME
        
        try:
            if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
                self.lambda_client = boto3.client(
                    'lambda',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=self.region
                )
            else:
                # Use IAM role or default credential chain
                self.lambda_client = boto3.client('lambda', region_name=self.region)
                
        except NoCredentialsError:
            logger.warning("AWS credentials not found. Lambda operations will fail in production.")
            self.lambda_client = None
    
    async def invoke_fastq_processor(
        self,
        sample_id: int,
        s3_input_key: str,
        processing_type: str = "standard",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Invoke FastQ processing Lambda function.
        
        Args:
            sample_id: Database sample ID
            s3_input_key: S3 key for input FastQ file
            processing_type: Type of processing (standard, comprehensive, etc.)
            metadata: Additional processing metadata
            
        Returns:
            dict: Lambda response with job information
        """
        if not self.lambda_client:
            logger.error("Lambda client not initialized")
            return {"success": False, "error": "Lambda client not initialized"}
        
        try:
            # Prepare payload
            payload = {
                "sample_id": sample_id,
                "s3_input_key": s3_input_key,
                "processing_type": processing_type,
                "s3_bucket": settings.S3_BUCKET_NAME,
                "metadata": metadata or {}
            }
            
            # Invoke Lambda function asynchronously
            response = self.lambda_client.invoke(
                FunctionName=self.fastq_processor_function,
                InvocationType='Event',  # Asynchronous invocation
                Payload=json.dumps(payload)
            )
            
            logger.info(f"FastQ processor invoked for sample {sample_id}")
            
            return {
                "success": True,
                "request_id": response.get("ResponseMetadata", {}).get("RequestId"),
                "status_code": response.get("StatusCode"),
                "payload": payload
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Lambda invocation error ({error_code}): {error_message}")
            
            return {
                "success": False,
                "error_code": error_code,
                "error_message": error_message
            }
            
        except Exception as e:
            logger.error(f"Unexpected error invoking Lambda: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def invoke_llm_report_generator(
        self,
        sample_id: int,
        analysis_results: Dict[str, Any],
        report_type: str = "comprehensive",
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Invoke LLM report generation Lambda function.
        
        Args:
            sample_id: Database sample ID
            analysis_results: FastQ analysis results
            report_type: Type of report to generate
            custom_prompt: Custom LLM prompt (optional)
            
        Returns:
            dict: Lambda response with generated report
        """
        if not self.lambda_client:
            logger.error("Lambda client not initialized")
            return {"success": False, "error": "Lambda client not initialized"}
        
        try:
            # Prepare payload
            payload = {
                "sample_id": sample_id,
                "analysis_results": analysis_results,
                "report_type": report_type,
                "custom_prompt": custom_prompt,
                "s3_bucket": settings.S3_BUCKET_NAME
            }
            
            # Invoke Lambda function synchronously for LLM generation
            response = self.lambda_client.invoke(
                FunctionName=self.llm_report_generator_function,
                InvocationType='RequestResponse',  # Synchronous invocation
                Payload=json.dumps(payload)
            )
            
            # Parse response
            response_payload = json.loads(response['Payload'].read())
            
            logger.info(f"LLM report generator invoked for sample {sample_id}")
            
            return {
                "success": True,
                "request_id": response.get("ResponseMetadata", {}).get("RequestId"),
                "status_code": response.get("StatusCode"),
                "response": response_payload
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Lambda LLM invocation error ({error_code}): {error_message}")
            
            return {
                "success": False,
                "error_code": error_code,
                "error_message": error_message
            }
            
        except Exception as e:
            logger.error(f"Unexpected error invoking LLM Lambda: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_function_info(self, function_name: str) -> Optional[Dict[str, Any]]:
        """
        Get Lambda function information.
        
        Args:
            function_name: Name of the Lambda function
            
        Returns:
            dict: Function configuration or None if error
        """
        if not self.lambda_client:
            logger.error("Lambda client not initialized")
            return None
        
        try:
            response = self.lambda_client.get_function(FunctionName=function_name)
            
            return {
                "function_name": response['Configuration']['FunctionName'],
                "runtime": response['Configuration']['Runtime'],
                "timeout": response['Configuration']['Timeout'],
                "memory_size": response['Configuration']['MemorySize'],
                "last_modified": response['Configuration']['LastModified'],
                "state": response['Configuration']['State'],
                "code_size": response['Configuration']['CodeSize']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'ResourceNotFoundException':
                logger.warning(f"Lambda function not found: {function_name}")
            else:
                logger.error(f"Error getting Lambda function info: {e}")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error getting Lambda info: {e}")
            return None
    
    async def check_function_health(self) -> Dict[str, bool]:
        """
        Check health of configured Lambda functions.
        
        Returns:
            dict: Health status for each function
        """
        health_status = {}
        
        # Check FastQ processor
        fastq_info = await self.get_function_info(self.fastq_processor_function)
        health_status['fastq_processor'] = (
            fastq_info is not None and 
            fastq_info.get('state') == 'Active'
        )
        
        # Check LLM report generator
        llm_info = await self.get_function_info(self.llm_report_generator_function)
        health_status['llm_report_generator'] = (
            llm_info is not None and 
            llm_info.get('state') == 'Active'
        )
        
        return health_status