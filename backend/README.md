# 🚀 Voluntra Backend — Version 1.0.0

> **Where Volunteers Meet Opportunities.**
> India's Production-Ready, AI-Powered Volunteer Management & Event Analytics Platform Backend.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Tech Stack & Architecture](#-tech-stack--architecture)
- [Project Directory Structure](#-project-directory-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Local Installation](#local-installation)
  - [Environment Variables](#environment-variables)
  - [Database Migrations & Seeding](#database-migrations--seeding)
  - [Running the Server](#running-the-server)
- [Docker & Container Deployment](#-docker--container-deployment)
- [API Documentation & Endpoints](#-api-documentation--endpoints)
- [Authentication & Security Hardening](#-authentication--security-hardening)
- [AI Intelligence Module](#-ai-intelligence-module)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [Production Readiness & DevOps](#-production-readiness--devops)
- [License](#-license)

---

## 🌟 Overview

**Voluntra** is an enterprise-grade backend API built with **FastAPI**, **Async SQLAlchemy 2.0**, **PostgreSQL**, and **Google Gemini / OpenAI**. It powers a seamless ecosystem connecting **Volunteers**, **Event Organizers**, and **System Administrators** with intelligent AI automation, real-time analytics, automated certificate issuing, and strict role-based access control.

---

## ✨ Key Features

### 👤 Volunteer Management
- User Registration & Email Verification.
- Secure JWT-based Authentication (Access & Refresh tokens).
- Dynamic Volunteer Profiles, Skill Inventories, and Trust Score tracking.
- Event Browsing, Keyword Search, Category Filtering, and Event Application Submission.
- Automated Volunteer Certificate Generation and Verification Links.
- Real-time Notifications.

### 🏢 Organizer Studio
- Full Event Lifecycle Management (Draft, Published, Approved, Rejected, Cancelled, Archived).
- Event Role Definition with slot allocation (`slots_total`, `slots_filled`) and skill requirements.
- Volunteer Application Review (Accept, Reject, Application Limits).
- Automated AI Volunteer Selection & Rejection Email Generator.

### 🛡️ Admin Management Suite
- Comprehensive Overview Analytics Dashboard with live platform metrics.
- User & Organizer Verification, Activation, and Suspension.
- Soft-deletion safety with data retention across users, organizers, and events.
- Audit Log System recording all administrative actions.
- CSV and Excel Report Exporting for users, events, and applications.

### 🤖 AI Intelligence Suite
1. **Event Description Generator**: Generates engaging event descriptions from basic metadata.
2. **Volunteer Matching Engine**: Ranks volunteers based on skills, location, experience, and trust score.
3. **Event Recommendation System**: Personalizes event recommendations for volunteers.
4. **AI Email Generator**: Drafts professional volunteer emails for organizers.
5. **AI Dashboard Insights**: Analyzes platform trends and generates actionable executive insights.
6. **AI Chat Assistant**: Context-aware assistant answering queries using actual role-scoped platform data.

---

## 🛠️ Tech Stack & Architecture

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.10+)
- **Database ORM**: [SQLAlchemy 2.0](https://www.sqlalchemy.org/) (Async Engine)
- **Database Driver**: `asyncpg` (PostgreSQL) / `aiosqlite` (SQLite for local testing)
- **Database Migrations**: [Alembic](https://alembic.sqlalchemy.org/)
- **Cache Engine**: Async In-Memory TTL Cache (`InMemoryTTLCache`) / Redis
- **Security & Authentication**: `python-jose` (JWT), `passlib` with `bcrypt`, Custom RBAC Dependencies
- **Data Validation & Schemas**: [Pydantic v2](https://docs.pydantic.dev/)
- **Logging & Diagnostics**: `structlog` (Structured JSON logging)
- **Containerization**: Docker, Docker Compose, Gunicorn (Uvicorn Async Workers)
- **CI/CD**: GitHub Actions

### Architecture Design
Voluntra follows **Clean Architecture & SOLID Principles**:
- **Thin Controllers (`app/api/v1`)**: Handle HTTP requests/responses, request validation, and status codes.
- **Rich Business Services (`app/services`)**: Enforce business rules, transactions, and AI processing.
- **SQLAlchemy Models (`app/models`)**: Define database tables, relationships, and column constraints.
- **Pydantic Schemas (`app/schemas`)**: Ensure request/response payload validation and serialization.
- **Core Security & Middleware (`app/core` & `app/middlewares`)**: Provide security headers, rate limiting, and exception handlers.

---

## 📂 Project Directory Structure

```text
d:/Voluntra/backend/
├── alembic/                      # Alembic database migration scripts
│   ├── versions/                 # Versioned migration history
│   └── env.py                    # Alembic async configuration
├── app/
│   ├── api/                      # API Layer (Controllers & Routes)
│   │   ├── deps.py               # Authentication & Authorization dependencies
│   │   └── v1/                   # API v1 Versioned Endpoints
│   │       ├── admin.py          # Admin management API
│   │       ├── ai.py             # AI module endpoints
│   │       ├── applications.py   # Application workflow API
│   │       ├── auth.py           # Authentication & token API
│   │       ├── certificates.py   # Certificate issuance API
│   │       ├── events.py         # Event management API
│   │       ├── health.py         # Health check probe
│   │       ├── notifications.py  # User notification API
│   │       └── users.py          # User profile API
│   ├── core/                     # Core Configuration & Infrastructure
│   │   ├── cache.py              # In-memory async TTL cache
│   │   ├── config.py             # Typed application settings (Pydantic BaseSettings)
│   │   ├── database.py           # SQLAlchemy async engine & sessionmaker
│   │   ├── exception_handlers.py # Global exception handlers
│   │   ├── exceptions.py         # Domain exception hierarchy
│   │   ├── logging.py            # Structlog configuration
│   │   ├── security.py           # Password hashing & JWT tokens
│   │   ├── security_file.py      # File upload validation utility
│   │   └── seeder.py             # Bootstrap admin seeder
│   ├── models/                   # SQLAlchemy Database Models
│   │   ├── application.py        # Application model
│   │   ├── audit_log.py          # Audit log model
│   │   ├── base.py               # Base model with UUID primary keys
│   │   ├── certificate.py        # Certificate model
│   │   ├── event.py              # Event & EventRole models
│   │   ├── notification.py       # Notification model
│   │   └── user.py               # User model
│   ├── schemas/                  # Pydantic Request & Response Schemas
│   │   ├── admin.py              # Admin schemas
│   │   ├── ai.py                 # AI module schemas
│   │   ├── application.py        # Application schemas
│   │   ├── auth.py               # Authentication schemas
│   │   ├── certificate.py        # Certificate schemas
│   │   ├── common.py             # Standardized HTTP response wrappers
│   │   ├── event.py              # Event schemas
│   │   ├── notification.py       # Notification schemas
│   │   └── user.py               # User schemas
│   ├── services/                 # Application Business Logic Layer
│   │   ├── admin_audit.py        # Audit log service
│   │   ├── admin_dashboard.py    # Admin dashboard analytics service
│   │   ├── admin_event.py        # Admin event moderation service
│   │   ├── admin_organizer.py    # Admin organizer management service
│   │   ├── admin_reports.py      # CSV/Excel export service
│   │   ├── admin_user.py         # Admin user management service
│   │   ├── admin_volunteer.py    # Admin volunteer management service
│   │   ├── ai/                   # AI Service Layer
│   │   │   ├── ai_service.py     # Main AI Orchestration service
│   │   │   ├── gemini.py         # Google Gemini provider implementation
│   │   │   ├── mock.py           # Mock AI provider for testing
│   │   │   ├── openai.py         # OpenAI provider implementation
│   │   │   ├── provider.py       # AI Provider abstract interface
│   │   │   └── prompt.py         # AI Prompt templates & sanitization
│   │   ├── email.py              # Email dispatch service
│   │   └── notification.py       # Notification service
│   ├── middlewares/              # Custom ASGI Middlewares
│   │   ├── logging_middleware.py # Request tracing & duration logging
│   │   └── security_middleware.py# Security headers & Rate limiting
│   └── main.py                   # FastAPI Application Entry Point
├── scripts/                      # Deployment Scripts
│   └── entrypoint.sh             # Production container entrypoint script
├── tests/                        # Automated Test Suite (220 tests)
│   ├── test_admin*.py            # Admin module tests
│   ├── test_ai_*.py              # AI module tests
│   ├── test_e2e_integration_qa.py# End-to-End integration workflows
│   └── test_security_hardening.py# Security & header validation tests
├── .dockerignore                 # Docker build exclusions
├── .env.example                  # Environment variable template
├── Dockerfile                    # Production multi-stage Docker build
├── docker-compose.yml            # Multicontainer orchestration (API, Postgres, Redis)
└── pyproject.toml                # Project configuration & tool settings
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or 3.11
- PostgreSQL (or SQLite for local dev)
- Docker & Docker Compose (optional for container execution)

### Local Installation

1. **Clone Repository & Navigate to Backend**:
   ```bash
   cd d:/Voluntra/backend
   ```

2. **Create & Activate Virtual Environment**:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt -r requirements-dev.txt
   ```

### Environment Variables

Copy `.env.example` to `.env` and fill in required values:
```bash
cp .env.example .env
```

| Parameter | Default Value | Description |
|---|---|---|
| `APP_NAME` | `Voluntra` | Platform application name |
| `APP_ENV` | `development` | Environment mode (`development`, `staging`, `production`) |
| `DATABASE_URL` | `sqlite+aiosqlite:///./voluntra.db` | Async SQLAlchemy database URL |
| `JWT_SECRET_KEY` | *(Required)* | 256-bit secret key for JWT signing |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | `15` | Access token lifespan in minutes |
| `AI_PROVIDER` | `mock` | Selected AI provider (`mock`, `gemini`, `openai`) |
| `GEMINI_API_KEY` | `""` | Google Gemini API key |
| `OPENAI_API_KEY` | `""` | OpenAI API key |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated list of allowed frontend origins |

### Database Migrations & Seeding

Apply Alembic migrations to initialize database tables:
```bash
alembic upgrade head
```

The application automatically seeds a bootstrap Admin account on initial startup (`admin@voluntra.org` / `Admin@123`).

### Running the Server

Start development server with live reload:
```bash
uvicorn app.main:app --reload --port 8000
```

---

## 🐳 Docker & Container Deployment

### Run with Docker Compose

Build and start backend API, PostgreSQL, and Redis container services:
```bash
docker compose up --build -d
```

Check container status:
```bash
docker compose ps
```

---

## 🌐 API Documentation & Endpoints

When running in `development` mode, interactive API documentation is available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

*(Note: Documentation routes are automatically disabled when `APP_ENV=production` for security).*

---

## 🔒 Authentication & Security Hardening

- **JWT Tokens**: Dual-token flow with short-lived access tokens (15m) and long-lived refresh tokens (30d).
- **Password Hashing**: `bcrypt` hashing with salt using `passlib`.
- **RBAC**: Strict role boundaries for `admin`, `organizer`, and `volunteer`. Unprivileged calls return `403 Forbidden`.
- **Security Headers**: Injects `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `X-XSS-Protection`, `Referrer-Policy`, and `Content-Security-Policy`.
- **Rate Limiting**: Sliding-window rate limiter on auth and AI endpoints returning `429 Too Many Requests`.
- **File Upload Validation**: Rejects executable extensions (`.exe`, `.sh`, `.py`, `.php`) and validates mime-types.

---

## 🤖 AI Intelligence Module

Provides 6 production-ready AI services powered by an extensible Provider Abstraction (`MockAIProvider`, `GeminiProvider`, `OpenAIProvider`):

1. `POST /api/v1/ai/event-description`: Generates structured event description from title & category.
2. `POST /api/v1/ai/volunteer-matching`: Ranks volunteers for an event based on skills and trust score.
3. `GET /api/v1/ai/event-recommendations`: Personalizes event recommendations for volunteers.
4. `POST /api/v1/ai/email-generator`: Creates professional volunteer notification emails.
5. `GET /api/v1/ai/dashboard-insights`: Generates strategic platform insights for admins/organizers.
6. `POST /api/v1/ai/chat`: Interactive AI chat assistant powered by role-scoped database context.

---

## 🧪 Testing & Quality Assurance

Run complete automated pytest suite:
```bash
pytest --cov=app --cov-report=term-missing
```

**Verification Results**:
- Total Test Cases: **220 / 220 Passed**
- Test Execution Time: **~60 seconds**
- Test Coverage: **100% Core Endpoints & AI Services**

---

## 📦 Production Readiness & DevOps

- **Production Dockerfile**: Multi-stage build running under non-root `appuser`.
- **Gunicorn Process Manager**: Runs 4 Uvicorn worker processes in production mode.
- **Continuous Integration**: GitHub Actions workflow (`.github/workflows/ci.yml`) enforcing linting, pytest, and Docker builds on every commit.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for details.

*Voluntra Backend v1.0.0 — Empowering Communities Through AI Innovation.*
