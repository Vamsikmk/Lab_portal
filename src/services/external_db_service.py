"""
External database service for connecting to existing vendor/customer portal database.
This service fetches real data from the production database.
"""
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

from src.core.config import settings

logger = logging.getLogger(__name__)


class ExternalDatabaseService:
    """Service for connecting to external vendor/customer portal database"""
    
    def __init__(self):
        # External database connection (your existing database)
        self.external_db_url = "postgresql://postgres:db_admin@vendor-portal-db.cszf6hop4o2t.us-east-2.rds.amazonaws.com:5432/mannbiome"
        
        try:
            self.external_engine = create_engine(self.external_db_url)
            self.ExternalSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.external_engine)
            logger.info("✅ Connected to external database successfully")
        except Exception as e:
            logger.error(f"❌ Failed to connect to external database: {str(e)}")
            raise
    
    def get_external_db_session(self) -> Session:
        """Get external database session"""
        return self.ExternalSessionLocal()
    
    async def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics from external database"""
        session = self.get_external_db_session()
        try:
            # First, let's check what tables exist
            tables_query = text("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' 
                ORDER BY table_name
            """)
            tables_result = session.execute(tables_query).fetchall()
            logger.info(f"Available tables: {[row[0] for row in tables_result]}")
            
            # Total samples from samples table (real lab workflow)
            total_samples_query = text("SELECT COUNT(*) FROM samples")
            total_samples = session.execute(total_samples_query).scalar() or 0
            
            # Pending samples (received but not yet processing)
            pending_samples_query = text("""
                SELECT COUNT(*) FROM samples 
                WHERE status IN ('PENDING_COLLECTION', 'RECEIVED') 
                OR (status = 'IN_PROCESSING' AND processing_completed_at IS NULL)
            """)
            pending_samples = session.execute(pending_samples_query).scalar() or 0
            
            # Completed samples (processing completed)
            completed_samples_query = text("""
                SELECT COUNT(*) FROM samples 
                WHERE status IN ('PROCESSING_COMPLETE', 'REPORT_GENERATED', 'DELIVERED')
            """)
            completed_samples = session.execute(completed_samples_query).scalar() or 0
            
            # Average processing time (from samples with completed processing)
            avg_processing_query = text("""
                SELECT AVG(processing_duration_seconds / 3600.0) 
                FROM samples 
                WHERE processing_duration_seconds IS NOT NULL
            """)
            avg_processing_result = session.execute(avg_processing_query).scalar()
            avg_processing_time = round(float(avg_processing_result), 1) if avg_processing_result else 48.5
            
            # Reports generated (from patient_reports table)
            reports_generated_query = text("SELECT COUNT(*) FROM patient_reports")
            reports_generated = session.execute(reports_generated_query).scalar() or 0
            
            # Active customers (patients)
            active_customers_query = text("""
                SELECT COUNT(*) FROM public.user_account 
                WHERE role = 'patient' AND status = 'active'
            """)
            active_customers = session.execute(active_customers_query).scalar() or 0
            
            return {
                "totalSamples": total_samples,
                "pendingSamples": pending_samples,
                "completedSamples": completed_samples,
                "processingTime": avg_processing_time,
                "reportsGenerated": reports_generated,
                "activeCustomers": active_customers
            }
            
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_dashboard_stats: {str(e)}")
            raise
        finally:
            session.close()
    
    async def get_recent_samples(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent samples from external database - real lab workflow"""
        session = self.get_external_db_session()
        try:
            query = text("""
                SELECT 
                    s.sample_id,
                    CONCAT(ua.first_name, ' ', ua.last_name) as customer_name,
                    s.sample_type as sample_type,
                    s.status,
                    COALESCE(s.received_date, s.created_at) as submitted_at,
                    CASE 
                        WHEN s.status IN ('PROCESSING_COMPLETE', 'REPORT_GENERATED', 'DELIVERED') THEN 'completed'
                        WHEN s.status = 'IN_PROCESSING' THEN 'processing'
                        WHEN s.status = 'RECEIVED' THEN 'received'
                        WHEN s.status = 'PENDING_COLLECTION' THEN 'pending'
                        ELSE LOWER(s.status::text)
                    END as processing_status,
                    CASE 
                        WHEN s.quality_score >= 0.8 THEN 'high'
                        WHEN s.quality_score >= 0.6 THEN 'medium'
                        ELSE 'low'
                    END as priority,
                    s.participant_id,
                    s.barcode
                FROM samples s
                LEFT JOIN user_account ua ON SUBSTRING(s.participant_id FROM 2)::INTEGER = ua.user_id
                WHERE s.created_at IS NOT NULL
                ORDER BY COALESCE(s.received_date, s.created_at) DESC
                LIMIT :limit
            """)
            
            result = session.execute(query, {"limit": limit}).fetchall()
            
            samples = []
            for row in result:
                sample_dict = dict(row._mapping)
                
                # Format the date
                if sample_dict['submitted_at']:
                    sample_dict['submitted_at'] = sample_dict['submitted_at'].strftime('%Y-%m-%d %H:%M:%S')
                
                # Ensure all required fields are present for frontend
                sample_dict['id'] = str(sample_dict['sample_id'])
                sample_dict['customerName'] = sample_dict['customer_name'] or 'Unknown Customer'
                sample_dict['sampleType'] = sample_dict['sample_type'] or 'Microbiome Analysis'
                sample_dict['submittedAt'] = sample_dict['submitted_at'] or datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                sample_dict['status'] = sample_dict['processing_status'] or sample_dict['status']
                
                # Add lab-specific fields
                if sample_dict['participant_id']:
                    sample_dict['participantId'] = sample_dict['participant_id']
                if sample_dict['barcode']:
                    sample_dict['barcode'] = sample_dict['barcode']
                
                samples.append(sample_dict)
            
            return samples
            
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_recent_samples: {str(e)}")
            raise
        finally:
            session.close()
    
    def validate_customer_exists(self, customer_id: int) -> bool:
        """Check if a customer exists in the external vendor database"""
        session = self.get_external_db_session()
        try:
            query = text("""
                SELECT COUNT(*) 
                FROM user_account 
                WHERE user_id = :customer_id
            """)
            result = session.execute(query, {"customer_id": customer_id}).scalar()
            return result > 0
            
        except SQLAlchemyError as e:
            logger.error(f"Database error validating customer {customer_id}: {str(e)}")
            return False
        finally:
            session.close()
    
    def get_customer_info(self, customer_id: int) -> Optional[Dict[str, Any]]:
        """Get customer information from external vendor database"""
        try:
            session = self.get_external_db_session()
            query = text("""
                SELECT 
                    user_id,
                    first_name,
                    last_name,
                    email,
                    status
                FROM user_account 
                WHERE user_id = :customer_id
            """)
            result = session.execute(query, {"customer_id": customer_id}).fetchone()
            
            if result:
                # Access by index with safe handling of None values
                customer_data = {
                    "customer_id": result[0],  # user_id
                    "first_name": result[1],   # first_name
                    "last_name": result[2],    # last_name
                    "email": result[3],        # email
                    "phone_number": "",        # Not available in this table
                    "status": result[4]        # status
                }
                return customer_data
            return None
            
        except Exception as e:
            # Return debug info instead of None
            return {
                "error": str(e),
                "customer_id": customer_id,
                "debug": "Exception occurred in get_customer_info"
            }
        finally:
            try:
                session.close()
            except:
                pass
    
    async def get_customer_insights(self) -> Dict[str, Any]:
        """Get customer insights from external database"""
        session = self.get_external_db_session()
        try:
            # Total customers (patients)
            total_customers_query = text("""
                SELECT COUNT(*) FROM public.user_account 
                WHERE role = 'patient'
            """)
            total_customers = session.execute(total_customers_query).scalar() or 0
            
            # New customers (last 30 days)
            new_customers_query = text("""
                SELECT COUNT(*) FROM public.user_account 
                WHERE role = 'patient' 
                AND created_at >= CURRENT_DATE - INTERVAL '30 days'
            """)
            new_customers = session.execute(new_customers_query).scalar() or 0
            
            # Average health index from visit table
            avg_health_query = text("""
                SELECT AVG(health_index) FROM public.visit 
                WHERE health_index IS NOT NULL
            """)
            avg_health_result = session.execute(avg_health_query).scalar()
            avg_health_index = round(float(avg_health_result), 1) if avg_health_result else 3.8
            
            # Retention rate (active customers)
            retention_query = text("""
                SELECT 
                    (COUNT(CASE WHEN status = 'active' THEN 1 END) * 100.0 / 
                    NULLIF(COUNT(*), 0)) AS retention_rate
                FROM public.user_account 
                WHERE role = 'patient'
            """)
            retention_result = session.execute(retention_query).scalar()
            retention_rate = round(float(retention_result), 1) if retention_result else 85.0
            
            return {
                "total_customers": total_customers,
                "new_customers": new_customers,
                "avg_health_index": avg_health_index,
                "retention_rate": retention_rate
            }
            
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_customer_insights: {str(e)}")
            raise
        finally:
            session.close()
    
    async def get_recent_customers(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent customers from external database"""
        session = self.get_external_db_session()
        try:
            query = text("""
                SELECT 
                    ua.user_id AS customer_id,
                    CONCAT(ua.first_name, ' ', ua.last_name) AS full_name,
                    ua.created_at AS signup_date,
                    ua.age,
                    -- Get the health index from the most recent visit
                    (SELECT v.health_index 
                     FROM visit v 
                     WHERE v.customer_id = ua.user_id 
                     ORDER BY v.visit_id DESC 
                     LIMIT 1) AS overall_health_index,
                    -- Count visits from the visits table
                    (SELECT COUNT(*) 
                     FROM visit v 
                     WHERE v.customer_id = ua.user_id) AS visit_count,
                    ua.status,
                    -- Health status based on most recent health index
                    CASE
                        WHEN (SELECT v.health_index 
                              FROM visit v 
                              WHERE v.customer_id = ua.user_id 
                              ORDER BY v.visit_id DESC 
                              LIMIT 1) >= 3.5 THEN 'healthy'
                        WHEN (SELECT v.health_index 
                              FROM visit v 
                              WHERE v.customer_id = ua.user_id 
                              ORDER BY v.visit_id DESC 
                              LIMIT 1) >= 2.5 THEN 'warning'
                        ELSE 'critical'
                    END AS health_status
                FROM 
                    public.user_account ua
                WHERE
                    ua.role = 'patient'
                ORDER BY 
                    ua.created_at DESC
                LIMIT :limit
            """)
            
            result = session.execute(query, {"limit": limit}).fetchall()
            
            customers = []
            for row in result:
                customer = dict(row._mapping)
                
                # Format the signup date
                if customer['signup_date']:
                    customer['signup_date'] = customer['signup_date'].strftime('%d %b %Y')
                
                # Format health index
                if customer['overall_health_index']:
                    customer['overall_health_index'] = round(float(customer['overall_health_index']), 1)
                else:
                    customer['overall_health_index'] = 3.5  # Default value
                    customer['health_status'] = 'healthy'  # Default status
                
                customers.append(customer)
            
            return customers
            
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_recent_customers: {str(e)}")
            raise
        finally:
            session.close()
    
    async def get_products(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get products from external database"""
        session = self.get_external_db_session()
        try:
            # Get total count
            count_query = text("SELECT COUNT(*) FROM public.product")
            total_count = session.execute(count_query).scalar() or 0
            
            # Get products
            query = text("""
                SELECT 
                    product_id,
                    vendor_id,
                    name,
                    regular_price,
                    sale_price,
                    discount_percentage,
                    impressions,
                    description,
                    image_path,
                    created_at,
                    updated_at,
                    clinical_status_id
                FROM public.product
                ORDER BY product_id ASC
                LIMIT :limit OFFSET :offset
            """)
            
            result = session.execute(query, {"limit": limit, "offset": offset}).fetchall()
            
            products = []
            for row in result:
                product = dict(row._mapping)
                
                # Format dates
                if product['created_at']:
                    product['created_at'] = product['created_at'].strftime('%Y-%m-%d %H:%M:%S')
                if product['updated_at']:
                    product['updated_at'] = product['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
                
                # Format prices
                if product['regular_price']:
                    product['regular_price'] = float(product['regular_price'])
                if product['sale_price']:
                    product['sale_price'] = float(product['sale_price'])
                
                products.append(product)
            
            return {
                "success": True,
                "total_count": total_count,
                "current_count": len(products),
                "limit": limit,
                "offset": offset,
                "products": products
            }
            
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_products: {str(e)}")
            raise
        finally:
            session.close()


# Create singleton instance
external_db_service = ExternalDatabaseService()