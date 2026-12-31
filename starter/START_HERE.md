# Orbit Status — starter application

This fictional, dependency-free HTTP application is provided for the
NeoSophical Labs DevOps Intern assessment. No company system, AWS account,
database, API key, paid tool or third-party API is needed.

## Prerequisites

- Python 3.10+ (Windows: use `py -3` if `python` is unavailable).
- Git.
- A compatible local container runtime for the primary path: Docker Engine,
  Docker Desktop (personal/educational use), or Podman. If local container
  installation is blocked, a standard GitHub Actions runner may be used at no
  cost in a public repository. If both are unavailable, use the native Python
  fallback and include the container/CI files with an honest limitation note.
- Internet access may be needed for initial tool installation or image pulls.
  No payment details or paid plan are required.

## Quick baseline (native, local only)

From this directory, run:
```
python run_case.py incidents/baseline.env
```
Open http://127.0.0.1:8080/health or use curl. Stop with Ctrl+C.

In a separate terminal:
```
python -m unittest discover -s tests -v
```

## Application contract

| Endpoint | Normal response |
|---|---|
| GET / | 200; JSON service name and version |
| GET /health | 200; liveness |
| GET /ready | 200 when correctly configured; 503 if readiness configuration is invalid |
| Unknown path | 404 |

Configuration is supplied through environment variables. APP_HOST and APP_PORT
control the listening address and port; the intended container port is 8080.
APP_ENV accepts development or production. In production, the application
requires a nonempty SERVICE_TOKEN value for readiness. This is a dummy
configuration field, not a real credential; never expose or commit real
secrets. Set a harmless dummy value through runtime configuration if needed.

The starter is intentionally not containerized and has no CI workflow.
Build those as part of the assignment. The two incident files are deliberately
misconfigured. Reproduce them separately, compare with the working baseline,
capture evidence, and produce corrected configuration without altering the
original incident files. Do not disable the health/readiness checks.

## Incident reproduction

For the primary container path, apply one incident file at a time via your
container runtime's environment-file mechanism, retaining the same intended
container port (8080). Bind the published host port to 127.0.0.1 only. Use
host port 8080 unless occupied; if required, pick another host port and document
the mapping. Stop the previous instance before starting the next one.

Native fallback:
```
python run_case.py incidents/case-a.env
python run_case.py incidents/case-b.env
```
Run these commands separately, stopping the previous process first. Use the
same expected endpoint on localhost:8080; if 8080 is occupied, free the port
or document your alternative setup.

Only test systems you control. For the load test, keep it on loopback with
at most 100 total requests and 5 concurrent workers; stop if the system
struggles. Do not use a public endpoint or a production service.

## Optional official setup references

- Python downloads: https://www.python.org/downloads/
- Git downloads: https://git-scm.com/downloads
- Docker Engine: https://docs.docker.com/engine/install/
- Docker Desktop: https://docs.docker.com/desktop/
- Podman: https://podman.io/docs/installation
- Standard GitHub Actions usage: https://docs.github.com/en/actions/concepts/billing-and-usage

Free public image pulls may be rate-limited. If installation or image pulls are
blocked, report the limitation and use the native fallback; do not buy access.
