"""
Celery configuration and application setup.
"""
import logging
from celery import Celery

from src.core.config import settings

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "lab_portal",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        'src.services.celery_tasks'
    ]
)

# Celery configuration
celery_app.conf.update(
    # Task serialization
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Task routing
    task_routes={
        'src.services.celery_tasks.process_sample': {'queue': 'processing'},
        'src.services.celery_tasks.generate_llm_report': {'queue': 'llm'},
        'src.services.celery_tasks.send_notification': {'queue': 'notifications'},
    },
    
    # Task execution
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=1000,
    
    # Result backend
    result_expires=3600,  # 1 hour
    result_backend_transport_options={
        'master_name': 'mymaster'
    },
    
    # Retry configuration
    task_default_retry_delay=60,  # 60 seconds
    task_max_retries=3,
    
    # Beat scheduler (for periodic tasks)
    beat_schedule={
        'cleanup_old_notifications': {
            'task': 'src.services.celery_tasks.cleanup_old_notifications',
            'schedule': 3600.0,  # Every hour
        },
        'process_failed_notifications': {
            'task': 'src.services.celery_tasks.retry_failed_notifications',
            'schedule': 300.0,  # Every 5 minutes
        },
    },
    
    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,
)

# Optional: Configure different queues for different environments
if settings.DEBUG:
    celery_app.conf.task_always_eager = False  # Set to True to run tasks synchronously in development
else:
    celery_app.conf.worker_pool = 'prefork'
    celery_app.conf.worker_concurrency = 4