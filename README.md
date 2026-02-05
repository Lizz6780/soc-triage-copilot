# SOC Triage Copilot

A lightweight SOC workflow demo built with FastAPI and a custom HTML/CSS/JS dashboard. It includes JWT auth with refresh tokens, role-based access, incident management, and an admin panel for user roles and audit logs.

## Screenshots
![Login](docs/screens/Login.png)
![Dashboard](docs/screens/Dashboard.png)
![Incident Response](docs/screens/IR.png)
![CSV Export](docs/screens/CSV.png)

## Features
- JWT auth with access + refresh tokens
- SQLite-backed users with hashed passwords
- Role-based access control (Tier-1, Tier-2, Lead)
- SOC-themed dashboard with KPIs and charts
- Incident creation and alert linking
- Lead-only user management and audit log viewer
- CSV export for alerts in a selected time range

## Quick Start (Bash)
```bash
cd "/mnt/c/Mini Projects/soc-triage-copilot/backend"
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Then open `http://127.0.0.1:8000/`.

## Demo Accounts
- `analyst / soc123` (Tier-1)
- `responder / soc456` (Tier-2)
- `lead / soc789` (Lead)

## Role Rules
- Tier-1: can view alerts, dashboards
- Tier-2: can create incidents, update status
- Lead: can create incidents, close incidents, manage users, view audit log

## API Endpoints (High-Level)
Auth:
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`
- `GET /auth/users` (Lead only)
- `POST /auth/users` (Lead only)
- `PATCH /auth/users/{username}/role` (Lead only)
- `GET /auth/audit` (Lead only)

Alerts:
- `POST /ingest/alert`
- `GET /ingest/alerts`
- `GET /triage/alert/{alert_id}`
- `GET /correlate/alert/{alert_id}`
- `GET /explain/alert/{alert_id}`

Incidents:
- `POST /incidents/create` (Tier-2/Lead)
- `GET /incidents/`
- `PATCH /incidents/{incident_id}/status` (Tier-2/Lead)
- `POST /incidents/{incident_id}/note`
- `POST /incidents/{incident_id}/close` (Lead)

## Notes
- The dashboard is served from `frontend/` by FastAPI.
- SQLite database lives at `data/soc.db`.
- Tokens are stored in `localStorage` for the demo UI.

## Deployment
### Option A: Local VM / Single Host (systemd)
1. Create a service user and app directory (example: `/opt/soc-triage-copilot`).
2. Copy the repo to the server and create a virtualenv.
3. Set environment variables:
   - `SOC_JWT_SECRET` (required)
   - `SOC_JWT_EXPIRE_MIN` (optional, default 30)
   - `SOC_JWT_REFRESH_HOURS` (optional, default 168)
4. Run with a production server:
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
5. Put Nginx or Caddy in front if you need TLS.

### Option B: Docker
Create a `Dockerfile` like this:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY backend /app
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8000
ENV SOC_JWT_SECRET=change-me
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t soc-triage-copilot .
docker run -p 8000:8000 -e SOC_JWT_SECRET="your-secret" soc-triage-copilot
```

### Option C: Docker Compose
```yaml
services:
  soc:
    build: .
    ports:
      - "8000:8000"
    environment:
      SOC_JWT_SECRET: "your-secret"
```

```bash
docker compose up --build
```
