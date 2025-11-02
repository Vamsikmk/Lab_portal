# Lab Portal Microservice

A comprehensive Lab Portal microservice for managing microbiome sample testing workflow, built with FastAPI, PostgreSQL, and AWS services.

## 🏗️ Architecture Overview

### Backend Stack
- **FastAPI** (Python 3.12+) - High-performance web framework
- **PostgreSQL** - Primary database with SQLAlchemy ORM
- **Redis** - Caching and Celery message broker
- **Celery** - Asynchronous task processing
- **AWS Services** - S3 (storage), SES (email), Lambda (processing)

### Key Features
- **Sample Management** - Track microbiome samples from submission to completion
- **Report Generation** - LLM-powered microbiome report creation
- **Multi-Portal Integration** - Compatible with Customer and Vendor portals
- **Async Processing** - Background FastQ file processing
- **Notifications** - Email, SMS, and webhook notifications
- **Lab Dashboard** - Optional React/Next.js frontend for lab staff

## 📋 Prerequisites

- Python 3.12+
- PostgreSQL 14+
- Redis 6+
- Node.js 18+ (for optional dashboard)
- AWS Account (for S3, SES, Lambda integration)

## 🚀 Quick Start

### 1. Environment Setup

Create a `.env` file in the project root:

```bash
# Application
DEBUG=true
SECRET_KEY=your-super-secret-key-change-in-production

# Database
DATABASE_URL=postgresql://lab_user:lab_password@localhost:5432/lab_portal_db

# Redis
REDIS_URL=redis://localhost:6379/0

# AWS (optional for local development)
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
S3_BUCKET_NAME=lab-portal-files

# Email
SES_FROM_EMAIL=noreply@yourdomain.com
```

### 2. Database Setup

```bash
# Create PostgreSQL database
createdb lab_portal_db

# Or using PostgreSQL CLI
psql -c "CREATE DATABASE lab_portal_db;"
```

### 3. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start Redis (if not running)
redis-server

# Start Celery worker (in separate terminal)
celery -A src.services.celery_app worker --loglevel=info
```

### 4. Run the Application

```bash
# Development mode
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python
python -m src.main
```

The API will be available at:
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📚 API Endpoints

### Sample Management
- `POST /api/v1/samples/submit` - Submit new sample
- `GET /api/v1/samples/{sample_id}` - Get sample details
- `PUT /api/v1/samples/{sample_id}/status` - Update sample status
- `POST /api/v1/samples/{sample_id}/process` - Trigger processing

### Report Management
- `POST /api/v1/reports/upload` - Upload report files
- `GET /api/v1/reports/{report_id}` - Get report details
- `POST /api/v1/reports/generate-llm` - Generate LLM report

### Notifications
- `POST /api/v1/notifications/send` - Send notifications
- `GET /api/v1/notifications/logs` - Get notification history

## 🔧 Configuration

The application uses environment variables for configuration. Key settings include:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://lab_user:lab_password@localhost:5432/lab_portal_db` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `AWS_REGION` | AWS region for services | `us-east-1` |
| `S3_BUCKET_NAME` | S3 bucket for file storage | `lab-portal-files` |
| `SECRET_KEY` | JWT signing key | Required |

See `src/core/config.py` for all available configuration options.

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_samples.py
```

## 🐳 Docker Deployment

### Build and Run

```bash
# Build image
docker build -t lab-portal .

# Run with docker-compose
docker-compose up -d
```

### Environment Variables in Docker

Copy `.env.example` to `.env` and update values for your environment.

## 🔄 Background Processing

The application uses Celery for asynchronous task processing:

### Start Celery Worker

```bash
# Development
celery -A src.services.celery_app worker --loglevel=info

# Production
celery -A src.services.celery_app worker --loglevel=info --concurrency=4
```

### Monitor Tasks

```bash
# Celery Flower (web UI)
celery -A src.services.celery_app flower
```

Access Flower at http://localhost:5555

## 🔗 Integration Points

### Customer Portal Integration
- Shared JWT authentication
- Sample submission endpoint compatibility
- Report delivery notifications

### Vendor Portal Integration  
- Vendor-initiated sample requests
- Participant sample tracking
- Batch processing support

### FastQ Processing Pipeline
- AWS Lambda integration for FastQ processing
- S3 file storage and retrieval
- LLM-powered report generation

## 📊 Database Schema

Key tables:
- **samples** - Sample submissions and tracking
- **reports** - Generated microbiome reports
- **customers** - Customer information
- **vendors** - Vendor information
- **lab_users** - Lab staff accounts
- **notification_logs** - Notification history

## 🚦 Monitoring & Health Checks

### Health Check Endpoint
```bash
curl http://localhost:8000/health
```

### Logging
Logs are configured with structured logging to `logs/lab_portal.log` and console output.

### Metrics
Application metrics can be monitored through:
- FastAPI built-in metrics
- Custom Prometheus metrics (optional)
- Database query logging

## 🛠️ Development

### Project Structure
```
src/
├── core/           # Core configuration and database
├── models/         # SQLAlchemy database models  
├── schemas/        # Pydantic request/response models
├── routers/        # FastAPI route handlers
├── services/       # Business logic and external integrations
├── utils/          # Utility functions and helpers
└── main.py         # Application entry point
```

### Adding New Features
1. Create database model in `src/models/`
2. Define Pydantic schemas in `src/schemas/`
3. Implement business logic in `src/services/`
4. Create API routes in `src/routers/`
5. Add tests in `tests/`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the [API Documentation](http://localhost:8000/docs)
- Review the [Issues](https://github.com/your-org/lab-portal/issues)
- Contact the development team

---

**Note**: This is a microservice designed to integrate with existing Customer and Vendor portals. Ensure proper network configuration and shared authentication setup for full functionality.