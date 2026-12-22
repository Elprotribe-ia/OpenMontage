# ELPRO AI STUDIO — Integration API

This is a lightweight FastAPI boundary for the Cloudflare Worker. It is **not**
a video-generation server.

## Local setup (from repository root)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r integration_api/requirements.txt
export ELPRO_SERVICE_TOKEN="replace-with-a-long-random-secret"
uvicorn main:app --app-dir integration_api --host 127.0.0.1 --port 8000
```

Open `/health` for service status and `/docs` for the API schema.

## Tests

```bash
pip install -r integration_api/requirements-dev.txt
PYTHONPATH=integration_api pytest integration_api/tests -q
```

## Current behavior

- `GET /health`: reports API readiness and explicitly reports missing queue,
  runner, and media storage.
- `POST /v1/jobs`: authenticated, but intentionally returns HTTP 503 until a
  durable queue and the OpenMontage agent runner are connected.
- `GET /v1/jobs/{job_id}`: intentionally returns HTTP 503 until durable job
  persistence exists.

## Storage decision for the first prototype

Cloudflare R2 is not required for this API skeleton. Until object storage is
available, do not accept user media uploads or promise persistent video
downloads. Do not store media on a Render instance's local filesystem.

Before enabling job intake, add a durable queue/job store, idempotency,
request signing with timestamps/replay protection, rate limits, and a runner
that follows OpenMontage's pipeline manifests, stage skills, and approval
checkpoints. Never bypass the OpenMontage pipeline system.
