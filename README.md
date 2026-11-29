# AeroOps Platform — Flight Operations & Booking System

[![AeroOps CI](https://github.com/Vishwaxs/aeroops-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/Vishwaxs/aeroops-platform/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![React 18 + TS](https://img.shields.io/badge/web-React%2018%20%2B%20TS-61dafb.svg)](https://react.dev/)
[![IaC: Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC.svg)](https://www.terraform.io/)

A production-grade, **Python full-stack** platform for airline flight operations: schedule
management, crew, and seat-inventory bookings. Built as a clean **layered architecture**
(API → services → models) with **JWT auth + role-based access control**, **PostgreSQL**,
**Redis**, **Prometheus** metrics, structured logging, a typed **React + TypeScript** console,
**Docker Compose** for local orchestration, **Terraform** IaC for AWS, and a full **GitHub
Actions** CI/CD pipeline.

---

## Live Demo

| Component | URL |
|---|---|
| **Web console** | [aeroops-vishwaxs.vercel.app](https://aeroops-vishwaxs.vercel.app) |
| **API health** | [Backend /health](https://aeroops-api.onrender.com/health) |
| **API docs** | [Swagger UI](https://aeroops-api.onrender.com/docs) |

**Demo login credentials:**

| Email | Password | Role |
|---|---|---|
| `admin@aeroops.dev` | `admin12345` | admin |
| `ops@aeroops.dev` | `ops12345` | ops |
| `viewer@aeroops.dev` | `viewer12345` | viewer |

> **Note:** The backend runs on Render's free tier, which sleeps after 15 minutes of
> inactivity. The first request after sleep takes ~30–60 seconds while the service
> cold-starts. The SQLite database resets on each restart — this is intentional: the app
> re-seeds demo data automatically (`SEED_ON_STARTUP=true`), so the demo is always in a
> clean, working state.

---

## Table of Contents
- [Architecture](#architecture)
- [Feature Highlights](#feature-highlights)
- [Tech Stack](#tech-stack)
- [API & RBAC](#api--rbac)
- [Project Structure](#project-structure)
- [Quick Start (Docker)](#quick-start-docker)
- [Local Development](#local-development)
- [Testing](#testing)
- [Observability](#observability)
- [Infrastructure (Terraform)](#infrastructure-terraform)
- [CI/CD](#cicd)

---

## Architecture

```mermaid
flowchart LR
    subgraph Client["React + TS SPA (nginx)"]
        UI["Dashboard · Flights · Login<br/>TanStack Query · axios"]
    end

    subgraph API["FastAPI service"]
        direction TB
        R["Routers (api/v1)"]
        D["Deps: JWT auth + RBAC"]
        S["Services (business logic)"]
        M["SQLModel models"]
        R --> D --> S --> M
    end

    subgraph Data["Stateful backing services"]
        PG[("PostgreSQL")]
        RD[("Redis")]
    end

    subgraph Obs["Observability"]
        PROM["Prometheus<br/>scrapes /metrics"]
    end

    UI -- "HTTPS / JWT" --> R
    M --> PG
    S -. "optional cache" .-> RD
    PROM -- scrape --> API
```

**Layered separation of concerns** — the request flows router → dependency (auth/RBAC) →
service (business rules) → model (persistence). Services raise *domain exceptions* that a single
handler maps to HTTP responses, so the web layer stays thin and the business logic is unit-testable
without a running server.

### Booking seat-inventory transaction
```mermaid
sequenceDiagram
    participant C as Client (OPS)
    participant A as API
    participant S as booking_service
    participant DB as PostgreSQL
    C->>A: POST /bookings {flight_id, passenger}
    A->>S: create_booking()
    S->>DB: SELECT flight
    alt sold out
        S-->>A: ConflictError (409)
    else not bookable (departed/cancelled)
        S-->>A: ValidationError (422)
    else seat available
        S->>DB: available_seats -= 1; INSERT booking
        S-->>A: Booking (201)
    end
    A-->>C: response
```

---

## Feature Highlights

| Area | Details |
|---|---|
| **Auth** | OAuth2 password flow, JWT (HS256) access tokens, bcrypt password hashing |
| **RBAC** | Three roles (`admin` / `ops` / `viewer`) enforced via a reusable `require_roles` dependency |
| **Domain** | Flights, crew, and a seat-inventory **booking transaction** (decrement / restore seats) |
| **Validation** | Pydantic schemas: IATA-code normalisation, time-ordering, seat bounds, EmailStr |
| **Error model** | Domain exceptions (`NotFound`/`Conflict`/`Validation`) → consistent JSON via one handler |
| **Persistence** | SQLModel ORM; SQLite for zero-setup dev/tests, PostgreSQL in Docker/prod |
| **Caching** | Optional Redis (degrades gracefully when absent) |
| **Observability** | Prometheus `/metrics` (request count + latency histogram), structured JSON logs, `/health` |
| **Frontend** | React 18 + TS + Vite, TanStack Query, protected routes, auth context |
| **Infra** | Docker Compose (5 services) + Terraform AWS skeleton (ECS Fargate, RDS, ElastiCache, ECR) |
| **CI/CD** | GitHub Actions: backend (ruff+pytest), frontend (tsc+vitest+build), terraform validate, image builds |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, SQLModel (SQLAlchemy 2), Pydantic v2 |
| Auth | PyJWT, bcrypt, OAuth2 password flow |
| Data | PostgreSQL (psycopg 3), SQLite, Redis |
| Observability | prometheus-client, structlog |
| Frontend | React 18, TypeScript, Vite, TanStack Query, React Router, axios |
| Infra / DevOps | Docker, Docker Compose, nginx, Terraform (AWS), GitHub Actions |
| Quality | ruff, pytest, Vitest, React Testing Library |

---

## API & RBAC

Base path: `/api/v1`. Interactive docs at `/docs` (Swagger) and `/redoc`.

| Method & path | Description | Min role |
|---|---|---|
| `POST /auth/register` | Self-register (forced to `viewer`) | public |
| `POST /auth/login` | OAuth2 login → JWT | public |
| `GET  /auth/me` | Current profile | any |
| `POST /auth/users` | Create user with a role | **admin** |
| `GET  /flights`, `GET /flights/{id}` | List / fetch flights | any |
| `POST /flights`, `PATCH /flights/{id}` | Create / update | **ops** |
| `DELETE /flights/{id}` | Delete | **admin** |
| `GET  /crew`, `GET /crew/{id}` | List / fetch crew | any |
| `POST /crew`, `PATCH /crew/{id}` | Create / update | **ops** |
| `GET  /bookings`, `GET /bookings/{id}` | List / fetch bookings | any |
| `POST /bookings`, `POST /bookings/{id}/cancel` | Book / cancel a seat | **ops** |
| `GET /health`, `GET /metrics` | Ops endpoints | public |

> `admin` is a superset of `ops` (admins pass every `require_roles` check).

**Seeded demo accounts** (created on first startup):

| Email | Password | Role |
|---|---|---|
| `admin@aeroops.dev` | `admin12345` | admin |
| `ops@aeroops.dev` | `ops12345` | ops |
| `viewer@aeroops.dev` | `viewer12345` | viewer |

---

## Project Structure

```
aeroops-platform/
├── backend/
│   └── src/app/
│       ├── main.py            # app factory: middleware, exception handler, /health /metrics
│       ├── api/
│       │   ├── deps.py        # get_current_user, require_roles (RBAC)
│       │   └── v1/            # auth · flights · crew · bookings routers
│       ├── core/              # config · security (JWT/bcrypt) · logging · metrics · exceptions
│       ├── models/            # SQLModel tables + enums
│       ├── schemas/           # Pydantic request/response contracts
│       ├── services/          # business logic (auth, flight, crew, booking, cache)
│       └── db/                # engine/session + idempotent seed
│   └── tests/                 # unit (security) + integration (auth, flights, bookings, health)
├── frontend/
│   └── src/                   # api client · auth context · components · pages
│   └── tests/                 # Vitest + React Testing Library
├── infra/
│   ├── terraform/             # AWS: ECS Fargate, RDS, ElastiCache, ECR
│   └── prometheus/            # scrape config
├── docker-compose.yml         # db · redis · api · web · prometheus
└── .github/workflows/ci.yml   # backend · frontend · terraform · docker
```

---

## Quick Start (Docker)

```bash
git clone https://github.com/Vishwaxs/aeroops-platform.git
cd aeroops-platform
docker compose up --build
```
| Service | URL |
|---|---|
| API (Swagger) | http://localhost:8000/docs |
| Web console | http://localhost:8080 |
| Prometheus | http://localhost:9090 |

Sign in to the web console with `admin@aeroops.dev` / `admin12345`.

---

## Local Development

**Backend** (SQLite, zero infra):
```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --app-dir src           # http://localhost:8000/docs
```

**Frontend** (proxies /api to the backend):
```bash
cd frontend
npm install
npm run dev                                            # http://localhost:5173
```

---

## Testing

```bash
# Backend — 21 tests (unit + integration, isolated in-memory DB)
cd backend && ruff check src tests && pytest

# Frontend — typecheck + component tests + production build
cd frontend && npm run typecheck && npm test && npm run build
```

Backend integration tests spin up the full app via `TestClient` against an isolated in-memory
SQLite database with `get_session` overridden — fast, hermetic, and parallel-safe.

---

## Observability

- **`GET /health`** — liveness + dependency status: `{ status, database, cache, version }`.
- **`GET /metrics`** — Prometheus exposition: `aeroops_http_requests_total{method,path,status}`
  and `aeroops_http_request_duration_seconds` (histogram), recorded by an ASGI middleware.
- **Structured logs** — JSON (production) or console (dev) via structlog; one configured logger.
- Prometheus (in Compose) scrapes the API every 15s — open http://localhost:9090.

---

## Infrastructure (Terraform)

`infra/terraform/` provisions an AWS deployment skeleton into an existing VPC:
ECR repositories, an **ECS Fargate** cluster + service/task definition for the API, **RDS
PostgreSQL**, **ElastiCache Redis**, IAM execution role, CloudWatch logs, and least-privilege
security groups.

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars   # fill in vpc_id, subnets, image
export TF_VAR_db_password=...                   # never commit secrets
terraform init && terraform plan
```
> **Disclosure:** The Terraform configuration is validated in CI on every push (`terraform init
> -backend=false` + `terraform validate`) but has **not** been applied to a real AWS account.
> It serves as a production-ready IaC blueprint; the live demo runs on Render (free tier) +
> Vercel instead.
>
> Production note: source `DATABASE_URL`/`JWT_SECRET` from AWS Secrets Manager / SSM and inject via
> the task definition's `secrets` block (the skeleton inlines them only to stay self-contained).

---

## CI/CD

`.github/workflows/ci.yml` runs on every push/PR:

```mermaid
flowchart LR
    B[backend<br/>ruff + pytest] --> DK[docker-build<br/>api + web images]
    F[frontend<br/>tsc + vitest + build] --> DK
    T[terraform<br/>validate]
```

Each job is a required check; container images are built to prove the Dockerfiles work.

---

## License

MIT — see [LICENSE](LICENSE).
