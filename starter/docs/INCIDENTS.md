# Incident Troubleshooting

The supplied incident files were reproduced separately. The original files in
`incidents/` remain unchanged.

## Case A — Port mismatch

### Expected behavior

The service is expected to listen on container port `8080`, published locally
as `127.0.0.1:8080`.

### Symptom

The container started, but requests to `http://127.0.0.1:8080/health` could
not reach the application.

### Root cause

`incidents/case-a.env` sets `APP_PORT=8081`, while the Docker port mapping
forwards host port `8080` to container port `8080`. The process was listening
on a different port from the one receiving traffic.

### Correction

The original incident file was preserved. A separate corrected configuration
was used with:

```env
APP_HOST=0.0.0.0
APP_PORT=8080
APP_ENV=development
```

The container was then run with:

```powershell
docker run -d `
  --name orbit-case-a-fixed `
  --env-file incidents\case-a-fixed.env `
  -p 127.0.0.1:8080:8080 `
  orbit-status:local
```

### Verification

The corrected container returned HTTP 200 from `/`, `/health`, and `/ready`.

## Case B — Missing production configuration

### Symptom

The service was reachable and `/health` returned HTTP 200, but `/ready`
returned HTTP 503.

### Root cause

`incidents/case-b.env` sets `APP_ENV=production` while leaving
`SERVICE_TOKEN` empty. The application intentionally treats this as missing
required configuration.

### Correction

The original incident file was preserved. A harmless runtime-only dummy value
was supplied without committing a real secret:

```powershell
docker run -d `
  --name orbit-case-b-fixed `
  -e APP_ENV=production `
  -e SERVICE_TOKEN=local-demo-token `
  -p 127.0.0.1:8080:8080 `
  orbit-status:local
```

### Verification

`/health` and `/ready` returned HTTP 200 after the required configuration was
provided.

## Recovery and rollback

Incident containers were disposable and bound to loopback only. Recovery is to
stop and remove the affected container, restore the last known-good image or
configuration, and rerun the smoke checks. The original incident files are
retained for reproducibility.

