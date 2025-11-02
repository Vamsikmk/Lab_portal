"""
AWS SES service for email notifications.
"""
import logging
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from typing import List, Dict, Any, Optional
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

from src.core.config import settings

logger = logging.getLogger(__name__)


class SESService:
    """Service for AWS SES email operations"""
    
    def __init__(self):
        self.region = settings.SES_REGION
        self.from_email = settings.SES_FROM_EMAIL
        
        try:
            if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
                self.ses_client = boto3.client(
                    'ses',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=self.region
                )
            else:
                # Use IAM role or default credential chain
                self.ses_client = boto3.client('ses', region_name=self.region)
                
        except NoCredentialsError:
            logger.warning("AWS credentials not found. SES operations will fail in production.")
            self.ses_client = None
    
    async def send_email(
        self,
        to_emails: List[str],
        subject: str,
        body_text: str,
        body_html: Optional[str] = None,
        cc_emails: Optional[List[str]] = None,
        bcc_emails: Optional[List[str]] = None,
        reply_to: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Send an email using AWS SES.
        
        Args:
            to_emails: List of recipient email addresses
            subject: Email subject
            body_text: Plain text email body
            body_html: HTML email body (optional)
            cc_emails: CC recipients (optional)
            bcc_emails: BCC recipients (optional)
            reply_to: Reply-to email address (optional)
            attachments: List of attachments with 'filename' and 'content' keys
            
        Returns:
            dict: Response with message_id and status
        """
        if not self.ses_client:
            logger.error("SES client not initialized")
            return {"success": False, "error": "SES client not initialized"}
        
        try:
            # Prepare destination
            destination = {"ToAddresses": to_emails}
            if cc_emails:
                destination["CcAddresses"] = cc_emails
            if bcc_emails:
                destination["BccAddresses"] = bcc_emails
            
            # Prepare message
            message = {
                "Subject": {"Data": subject, "Charset": "UTF-8"},
                "Body": {"Text": {"Data": body_text, "Charset": "UTF-8"}}
            }
            
            if body_html:
                message["Body"]["Html"] = {"Data": body_html, "Charset": "UTF-8"}
            
            # Send email
            if attachments:
                # Use raw email for attachments
                response = await self._send_raw_email(
                    to_emails=to_emails,
                    subject=subject,
                    body_text=body_text,
                    body_html=body_html,
                    cc_emails=cc_emails,
                    bcc_emails=bcc_emails,
                    reply_to=reply_to,
                    attachments=attachments
                )
            else:
                # Use simple email
                send_kwargs = {
                    "Source": self.from_email,
                    "Destination": destination,
                    "Message": message
                }
                
                if reply_to:
                    send_kwargs["ReplyToAddresses"] = [reply_to]
                
                response = self.ses_client.send_email(**send_kwargs)
            
            message_id = response.get("MessageId")
            logger.info(f"Email sent successfully. Message ID: {message_id}")
            
            return {
                "success": True,
                "message_id": message_id,
                "response": response
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"SES error ({error_code}): {error_message}")
            
            return {
                "success": False,
                "error_code": error_code,
                "error_message": error_message
            }
            
        except Exception as e:
            logger.error(f"Unexpected error sending email: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _send_raw_email(
        self,
        to_emails: List[str],
        subject: str,
        body_text: str,
        body_html: Optional[str] = None,
        cc_emails: Optional[List[str]] = None,
        bcc_emails: Optional[List[str]] = None,
        reply_to: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send raw email with attachments"""
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = self.from_email
        msg['To'] = ', '.join(to_emails)
        msg['Subject'] = subject
        
        if cc_emails:
            msg['Cc'] = ', '.join(cc_emails)
        if reply_to:
            msg['Reply-To'] = reply_to
        
        # Add body
        if body_html:
            msg.attach(MIMEText(body_text, 'plain'))
            msg.attach(MIMEText(body_html, 'html'))
        else:
            msg.attach(MIMEText(body_text, 'plain'))
        
        # Add attachments
        if attachments:
            for attachment in attachments:
                part = MIMEApplication(
                    attachment['content'],
                    Name=attachment['filename']
                )
                part['Content-Disposition'] = f'attachment; filename="{attachment["filename"]}"'
                msg.attach(part)
        
        # Prepare destinations
        destinations = to_emails[:]
        if cc_emails:
            destinations.extend(cc_emails)
        if bcc_emails:
            destinations.extend(bcc_emails)
        
        # Send raw email
        response = self.ses_client.send_raw_email(
            Source=self.from_email,
            Destinations=destinations,
            RawMessage={'Data': msg.as_string()}
        )
        
        return response
    
    async def send_templated_email(
        self,
        to_emails: List[str],
        template_name: str,
        template_data: Dict[str, Any],
        cc_emails: Optional[List[str]] = None,
        bcc_emails: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Send email using SES template.
        
        Args:
            to_emails: List of recipient email addresses
            template_name: SES template name
            template_data: Data for template variables
            cc_emails: CC recipients (optional)
            bcc_emails: BCC recipients (optional)
            
        Returns:
            dict: Response with message_id and status
        """
        if not self.ses_client:
            logger.error("SES client not initialized")
            return {"success": False, "error": "SES client not initialized"}
        
        try:
            # Prepare destinations
            destinations = []
            for email in to_emails:
                destination = {
                    "Destination": {"ToAddresses": [email]},
                    "ReplacementTemplateData": str(template_data)
                }
                destinations.append(destination)
            
            response = self.ses_client.send_bulk_templated_email(
                Source=self.from_email,
                Template=template_name,
                DefaultTemplateData=str(template_data),
                Destinations=destinations
            )
            
            logger.info(f"Templated email sent to {len(to_emails)} recipients")
            
            return {
                "success": True,
                "message_ids": response.get("MessageId", []),
                "response": response
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"SES templated email error ({error_code}): {error_message}")
            
            return {
                "success": False,
                "error_code": error_code,
                "error_message": error_message
            }
            
        except Exception as e:
            logger.error(f"Unexpected error sending templated email: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def verify_email_identity(self, email: str) -> bool:
        """
        Verify an email identity with SES.
        
        Args:
            email: Email address to verify
            
        Returns:
            bool: True if verification initiated successfully
        """
        if not self.ses_client:
            logger.error("SES client not initialized")
            return False
        
        try:
            self.ses_client.verify_email_identity(EmailAddress=email)
            logger.info(f"Email verification initiated for: {email}")
            return True
            
        except ClientError as e:
            logger.error(f"Error verifying email identity: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error verifying email: {e}")
            return False
    
    async def get_send_statistics(self) -> Optional[Dict[str, Any]]:
        """
        Get SES sending statistics.
        
        Returns:
            dict: Send statistics or None if error
        """
        if not self.ses_client:
            logger.error("SES client not initialized")
            return None
        
        try:
            response = self.ses_client.get_send_statistics()
            return response.get('SendDataPoints', [])
            
        except ClientError as e:
            logger.error(f"Error getting SES statistics: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting SES statistics: {e}")
            return None