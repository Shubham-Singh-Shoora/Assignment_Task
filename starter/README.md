# Orbit Status — DevOps Intern Assessment

> A small, dependency-free Python service prepared for repeatable containerized deployment, CI validation, incident troubleshooting, and bounded local testing.

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Desktop-2496ED?logo=docker&logoColor=white)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)

## Project summary

Orbit Status is a fictional HTTP service with liveness and readiness endpoints.
The project demonstrates how to package the service in a secure, non-root
container, validate it in GitHub Actions, reproduce configuration incidents,
and collect evidence from a bounded localhost load test.

No company system, AWS account, database, paid service, public endpoint, or real
credential is required.

## Service contract

| Endpoint | Expected behavior |
|---|---|
| `GET /` | HTTP 200 with service name and version |
| `GET /health` | HTTP 200 liveness response |
| `GET /ready` | HTTP 200 when configuration is valid; HTTP 503 otherwise |
| Unknown path | HTTP 404 |

Production readiness requires a non-empty `SERVICE_TOKEN`. The token used in
local demonstrations is a harmless runtime-only dummy value and is never
committed.

## Repository layout

```text
.
├── app.py                    # HTTP service
├── tests/test_app.py         # Unit tests
├── Dockerfile                # Non-root container image
├── .dockerignore             # Build-context exclusions
├── load_test.py              # 100-request, 5-worker local test
├── incidents/                # Supplied baseline and broken configurations
├── evidence/                 # Captured test, log, and resource evidence
├── docs/
│   ├── INCIDENTS.md          # Incident analysis and recovery
│   ├── ARCHITECTURE.md       # Infrastructure and security design
│   └── DIAGRAMS.md           # Mermaid diagrams
└── ../.github/workflows/ci.yml
```

## Prerequisites

- Python 3.10 or later
- Git
- Docker Desktop with the Linux engine running
- PowerShell on Windows, or an equivalent shell on another platform

The application has no third-party Python dependencies.

## Run the tests

From this `starter` directory:

```powershell
python -m unittest discover -s tests -v
```

The baseline suite verifies the root and health endpoints.

## Build and run with Docker

Build the image:

```powershell
docker build -t orbit-status:local .
```

Run it on loopback only:

```powershell
docker run -d `
  --name orbit-status `
  -p 127.0.0.1:8080:8080 `
  orbit-status:local
```

Verify the service:

```powershell
curl.exe -i http://127.0.0.1:8080/
curl.exe -i http://127.0.0.1:8080/health
curl.exe -i http://127.0.0.1:8080/ready
curl.exe -i http://127.0.0.1:8080/unknown
```

Inspect the container health state:

```powershell
docker inspect --format='{{.State.Health.Status}}' orbit-status
```

Clean up after testing:

```powershell
docker rm -f orbit-status
```

The container runs as the unprivileged `appuser` account and exposes only the
intended application port.

## CI/CD automation

The workflow is located at [`../.github/workflows/ci.yml`](../.github/workflows/ci.yml).
It runs on pushes and pull requests and performs the following checks:

1. Checks out the repository.
2. Sets up Python 3.12.
3. Runs the unit tests.
4. Builds the Docker image.
5. Starts a real container.
6. Smoke-tests `/`, `/health`, and `/ready`.
7. Prints logs and removes the test container, including on failure.

Unit tests validate application behavior; container smoke tests validate the
packaged runtime, port mapping, startup command, and health contract.

## Incident troubleshooting

The original incident files are intentionally preserved and are not edited.
Full analysis is in [`docs/INCIDENTS.md`](docs/INCIDENTS.md).

### Case A — port mismatch

`case-a.env` sets `APP_PORT=8081`, while the intended container mapping targets
port `8080`. The process starts but traffic sent to the expected port cannot
reach it.

The correction is to use a separate corrected configuration or runtime
override with `APP_PORT=8080`, then verify all required endpoints.

### Case B — missing production configuration

`case-b.env` sets `APP_ENV=production` with an empty `SERVICE_TOKEN`. Liveness
continues to work, but readiness correctly returns HTTP 503.

The correction is to inject a harmless runtime-only token:

```powershell
docker run -d `
  --name orbit-case-b-fixed `
  -e APP_ENV=production `
  -e SERVICE_TOKEN=local-demo-token `
  -p 127.0.0.1:8080:8080 `
  orbit-status:local
```

No real secret is stored in source control.

## Monitoring and bounded load test

The test runs only against the local loopback service and uses exactly 100
requests with 5 concurrent workers. It is intentionally a small laptop-scale
check, not a production capacity benchmark.

Run it with:

```powershell
python load_test.py
```

### Captured results

| Metric | Result |
|---|---:|
| Total requests | 100 |
| Concurrent workers | 5 |
| Successful responses | 100 |
| Errors | 0 |
| Average latency | 11.14 ms |
| P95 latency | 10.66 ms |
| Maximum latency | 81.57 ms |
| CPU sample | 0.02% |
| Memory sample | 36.5 MiB / 1.916 GiB |

Evidence files:

- [`evidence/load-test.txt`](evidence/load-test.txt)
- [`evidence/docker-stats.txt`](evidence/docker-stats.txt)
- [`evidence/container-logs.txt`](evidence/container-logs.txt)

## Infrastructure and security design

The proposed design uses a public reverse proxy and keeps the API, dashboard,
worker, database, queue, and monitoring services private. Public traffic is
limited to the reverse proxy; database and queue ports are never internet
facing.

See:

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/DIAGRAMS.md`](docs/DIAGRAMS.md)

The Mermaid diagrams show service relationships, two-server placement, and
trust boundaries. The design also covers TLS, least privilege, secret
management, backup/restore, monitoring, and rollback.

## Recovery and rollback

The deployment uses disposable containers and immutable image tags. If a
release fails readiness or smoke tests:

1. Stop the affected container.
2. Restore the previous known-good image/configuration.
3. Start the previous version with the same loopback binding.
4. Re-run `/health`, `/ready`, and smoke tests.
5. Preserve logs and the failed configuration for diagnosis.

## Limitations

- The load test is local and laptop-scale.
- No public endpoint or production deployment was used.
- The AWS mapping is architectural guidance only; no AWS resources were
  provisioned.
- The service has no persistent database or external dependency by design.

## AI assistance disclosure

AI assistance was used to help explain the assignment, review the starter
project, draft container/CI/documentation content, and create the architecture
diagrams using Mermaid. The submitter reviewed and ran the commands locally and
is responsible for understanding and verifying the final work.

