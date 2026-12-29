# Multi-Service Docker Environment — DevOps Exercise 1.1

A reproducible local stack: React + Nginx frontend, Flask + Gunicorn API, PostgreSQL, Prometheus and Grafana.

## Architecture

- Browser -> Nginx frontend -> Flask API -> PostgreSQL
- Prometheus scrapes Flask `/metrics`.
- Grafana reads Prometheus.
- `frontend` and `backend` Docker networks separate traffic. The backend network is internal.
- PostgreSQL data, Prometheus TSDB and Grafana state use named volumes.

## Requirements

Docker Desktop with the Compose v2 plugin, Git and VS Code. No local Python or Node installation is required for the container workflow.

## Quick start — Windows PowerShell

```powershell
Copy-Item .env.example .env
docker compose config
docker compose up --build -d
docker compose ps
```

Open:
- App: http://localhost:8080
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (local defaults admin / local-admin-change-me)

Test endpoints:

```powershell
Invoke-RestMethod http://localhost:8080
Invoke-RestMethod http://localhost:8080/api/message
Invoke-RestMethod http://localhost:8080/health/frontend
docker compose logs --tail 100 api
```

API metrics are available inside the Docker network at `http://api:5000/metrics`; Prometheus UI -> Status -> Targets should show `flask-api` as UP.

## Development

The Vite development server proxies `/api` requests to the Flask container. The API image includes the runtime dependencies; install `requirements-dev.txt` only when running tests locally in a Python development environment.

```powershell
docker compose -f compose.yaml -f compose.dev.yaml up --build
```

Frontend dev server: http://localhost:5173. Flask debug server is enabled only in this override. Stop with Ctrl+C, then:

```powershell
docker compose -f compose.yaml -f compose.dev.yaml down
```

## Staging

```powershell
docker compose -f compose.yaml -f compose.staging.yaml up --build -d
```

App: http://localhost:8081. This is a local staging simulation, not a hosted staging environment.

## Production-like local profile
Set strong values in `.env` first. Do not commit `.env`. In PowerShell, set required variables for this terminal session:

```powershell
$env:POSTGRES_PASSWORD = "replace-with-a-long-unique-secret"
$env:GRAFANA_PASSWORD = "replace-with-another-long-unique-secret"
docker compose -f compose.yaml -f compose.prod.yaml config
docker compose -f compose.yaml -f compose.prod.yaml up --build -d
```

App: http://localhost. This is a production-oriented local demonstration, not a complete production deployment. For real production, use a secrets manager, TLS/reverse proxy, image pinning by digest, backups and restore tests, vulnerability scanning, resource policies, alerting, and a managed/HA database strategy.


The app is also reachable at http://localhost:8080.

Database and Grafana passwords are applied only when their volumes are first
created. On an existing stack, change the database password with:

    docker compose exec db psql -U appuser -d appdb -c "\password appuser"

and the Grafana password with:

    docker compose exec grafana grafana cli admin reset-admin-password "<new-password>"

PowerShell `$env:` values override `.env` for that terminal only. Keep both the
same, or the API may fail to authenticate when started from another terminal.

## Operations

```powershell
docker compose ps
docker compose logs -f --tail 100
docker compose restart api
docker compose down
```

Delete containers and networks but retain named volumes:

```powershell
docker compose down
```

Destructively delete all stack data (database, metrics history and Grafana state):

```powershell
docker compose down -v
```

## Troubleshooting

- `docker compose` not found: update/start Docker Desktop, then reopen PowerShell.
- Port already allocated: change `WEB_PORT`, `PROMETHEUS_PORT` or `GRAFANA_PORT` in `.env`.
- API unhealthy: `docker compose logs api db`; check DB credentials and DB health.
- Frontend cannot load: `docker compose logs web api`; ensure API is healthy.
- Prometheus target down: check `docker compose logs prometheus api` and target `api:5000`.
- Changed SQL init script not applied: init scripts run only when the data volume is first created. For a disposable lab only, run `docker compose down -v` then start again.

* Dev port 5173 already allocated: stop the other service, or change the host port in `compose.dev.yaml`.
* Nginx reports `host not found in upstream "api"`: check that the API is healthy, then run `docker compose up -d --force-recreate web`.
* `/metrics` returns an error in development: set `DEBUG_METRICS=1` on the `api` service in `compose.dev.yaml`.
* `password authentication failed`: the password in your settings differs from the one stored in the database volume.

## Security notes

This lab uses local-only sample credentials in `.env.example`. Change them before exposing any service. Never commit `.env`. PostgreSQL is not published to the host. Production secrets should come from a secrets manager, not source control or a committed Compose file.
