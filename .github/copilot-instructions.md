# Lab Portal Microservice - Copilot Instructions

## Project Overview
This is a Lab Portal microservice for a microbiome testing ecosystem, built with FastAPI, PostgreSQL, and AWS services.

## Architecture
- **Backend**: FastAPI (Python 3.12+) with PostgreSQL and SQLAlchemy
- **Authentication**: JWT shared with Customer/Vendor portals
- **File Storage**: AWS S3 integration
- **Background Processing**: Celery + Redis for async FastQ processing
- **Notifications**: AWS SES for email notifications
- **Optional Frontend**: React/Next.js dashboard for lab staff

## Key Features
- Sample submission and tracking workflow
- Integration with existing Customer and Vendor portals
- FastQ processing pipeline integration via AWS Lambda
- LLM-powered microbiome report generation
- Multi-channel notifications (email/SMS/webhook)
- Lab staff dashboard for operational management

## Development Guidelines
- Use clean modular structure with `routers/`, `models/`, `schemas/`, `services/` directories
- Follow 12-factor app principles
- Include comprehensive logging and error handling
- Use environment variables for configuration
- Maintain compatibility with existing Customer/Vendor portal authentication

## Project Status
- [x] Workspace created
- [x] FastAPI backend structure setup
- [x] Database models defined
- [x] API schemas and routes created
- [x] AWS integrations implemented
- [x] Background processing setup
- [x] Configuration and deployment files
- [ ] Optional React dashboard