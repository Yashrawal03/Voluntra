# Voluntra — Where Volunteers Meet Opportunities

> India's AI-powered Volunteer Management Platform connecting verified volunteers with event organizers.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js 15, TypeScript, Tailwind CSS, shadcn/ui, Framer Motion |
| **Backend** | FastAPI, SQLAlchemy 2, Alembic, Pydantic |
| **Database** | PostgreSQL + pgvector |
| **Auth** | JWT + Google OAuth |
| **Storage** | Cloudinary |
| **Email** | Resend |
| **AI** | OpenAI / Gemini, Sentence Transformers, LangChain |
| **Deployment** | Vercel (FE) · Railway (BE) · Neon (DB) |

---

## Project Structure

```
Voluntra/
├── frontend/          # Next.js 15 application
├── backend/           # FastAPI application
├── ai/                # AI engine (Sentence Transformers, LangChain)
├── shared/            # Shared TypeScript types (consumed by frontend)
├── docs/              # Architecture and design documents
├── docker-compose.yml # Local development stack
└── .env.example       # Root-level env template
```

---

## Quick Start

### Prerequisites

- Node.js >= 20
- Python >= 3.11
- Docker & Docker Compose

### 1. Clone and Setup

```bash
git clone <repo-url>
cd Voluntra
cp .env.example .env
```

### 2. Start the full stack locally

```bash
docker compose up -d          # Start PostgreSQL
cd backend && uvicorn app.main:app --reload --port 8000
cd frontend && npm run dev
```

### 3. Backend Only (with local Python)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

### 4. Frontend Only

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

---

## Environment Variables

See `.env.example` (root), `backend/.env.example`, and `frontend/.env.local.example` for all required variables.

---

## Development Standards

- **Backend**: Ruff (lint + format) · mypy (type check) · pytest (tests)
- **Frontend**: ESLint · Prettier · TypeScript strict mode
- **Git**: Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`)
- **Branches**: `main` (prod) · `develop` (integration) · `feature/epic-milestone-desc`

---

## API Documentation

Once backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

---

## License

Private — Voluntra © 2026
