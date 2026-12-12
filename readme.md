# Server Monitoring & Alerting System

A full-stack real-time server monitoring platform. Lightweight Python agents collect live CPU, RAM, disk, and network metrics from monitored machines and report them to a FastAPI backend, which stores the data in PostgreSQL, caches hot reads in Redis, tracks server liveness, and automatically detects and resolves alerts for threshold breaches and server outages. A React dashboard displays everything live.

## Features

- **Metrics ingestion** — REST API receives metrics from Python agents, with automatic registration of unknown servers
- **Redis caching** — latest metric per server cached in Redis, with automatic fallback to PostgreSQL on a cache miss
- **Heartbeat-based liveness detection** — Redis TTL keys determine whether a server is currently reporting, with no stale database flags to maintain
- **Rate limiting** — per-hostname request throttling using atomic Redis counters
- **Automated alerting** — a background task evaluates every server every 15 seconds for CPU/RAM/disk threshold breaches and server-down conditions, automatically creating and resolving alerts as conditions change
- **Historical metrics** — time-range history (24h / 7d / 30d) per server for charting
- **Rootless containerization** — multi-stage Docker/Podman builds running non-root containers; the full stack (Redis, backend, frontend) runs with a single Compose command
- **Linux `systemd` integration** — ready-to-deploy `systemd` service unit for running the telemetry agent as a managed background daemon
- **CI pipeline** — GitHub Actions runs `pytest` backend tests and verifies the frontend build on every push

## Tech Stack

| Layer | Technology |
|---|---|
| Monitoring Agent | Python (`psutil`, `requests`), `systemd` |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, Uvicorn |
| Database | PostgreSQL (Supabase) |
| Cache / Ephemeral State | Redis |
| Frontend | React (Vite), Recharts, Nginx (unprivileged) |
| Testing | `pytest`, `unittest.mock` |
| Containerization | Docker / Podman, Compose (multi-stage builds) |
| CI/CD | GitHub Actions |

## Architecture

```text
+-------------------+     POST /api/metrics     +--------------------------+
|   Python Agent    | ------------------------> |       FastAPI API        |
|  (Linux / Win VM) |   (10s interval, psutil)  | (Rate Limit & Validation)|
+-------------------+                           +------------+-------------+
                                                             |
                                       +---------------------+---------------------+
                                       |                                           |
                                       v                                           v
                         +---------------------------+               +---------------------------+
                         |           Redis           |               |   PostgreSQL (Supabase)   |
                         | - latest_metric:<id>      |               | - servers                 |
                         | - heartbeat:<id> (30s TTL)|               | - metrics (time-series)   |
                         | - rate_limit:<host> (10s) |               | - alerts (active/resolved)|
                         +-------------+-------------+               +-------------+-------------+
                                       ^                                           ^
                                       |      Background Alert Loop (every 15s)    |
                                       +---------------------+---------------------+
                                                             |
+-------------------+     GET /api/servers, /alerts          |
|  React Dashboard  | <--------------------------------------+
|   (Port 8082)     |
+-------------------+
```

## Project Structure

```text
linux-server-monitoring/
├── .github/workflows/ # GitHub Actions CI pipeline
├── agent/             # Lightweight Python psutil collector & systemd unit
├── backend/           # FastAPI API, alerting engine, Redis/PostgreSQL integration, tests
├── frontend/          # React dashboard & unprivileged Nginx config
├── docker-compose.yml # Full-stack orchestration (Docker & Podman compatible)
└── README.md
```

## Running the Project

### Option 1 — Docker Compose / Podman Compose (recommended, one command)

Create a `.env` file inside `backend/` using `backend/.env.example`:

```env
DATABASE_URL=postgresql+psycopg://<user>:<password>@<host>:5432/postgres
REDIS_URL=redis://localhost:6379/0
```

Then run from the root folder:

```bash
docker compose up --build
# Or with rootless Podman:
podman compose up --build
```

This starts Redis, the FastAPI backend (port 8080), and the React frontend (port 8082), fully networked together.

- Dashboard: `http://localhost:8082`
- API Docs: `http://localhost:8080/docs`

### Option 2 — Manual / local development

Requires Python 3.12+, Node.js, PostgreSQL (Supabase), and Redis running locally (e.g., `docker run -d --name monitoring-redis -p 6379:6379 redis:7-alpine`).

**Backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

**Monitoring Agent (Local Machine or Ubuntu/RHEL VM):**

```bash
cd agent
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python agent.py
```

*(To report from a remote Linux VM, run `API_URL="http://<BACKEND_HOST_IP>:8080/api/metrics" python3 agent.py` or install `agent/monitoring-agent.service` under `/etc/systemd/system/`).*

## Running Tests

```bash
cd backend
pytest
```

Unit tests isolate the alerting engine from PostgreSQL and Redis using an in-memory SQLite database and `unittest.mock` to verify threshold breach detection, deduplication of active alerts, and automatic resolution.

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/api/servers` | List all registered servers with live status |
| GET | `/api/servers/{id}` | Get a single server |
| GET | `/api/servers/{id}/metrics` | Latest metric for a server (Redis-cached) |
| GET | `/api/servers/{id}/metrics/history?range=24h,7d,30d` | Historical metrics |
| POST | `/api/metrics` | Ingest a metric from an agent (rate-limited) |
| GET | `/api/alerts` | List currently active alerts |

## Project Status

This is an actively developed portfolio project built with a focus on real infrastructure patterns: caching, liveness detection, rate limiting, scheduled alerting, rootless containerization, and CI automation.
