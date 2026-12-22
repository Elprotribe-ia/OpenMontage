# ELPRO AI STUDIO integration plan

This document describes the integration boundary between ELPRO AI STUDIO and OpenMontage. It is a plan, not a deployed service.

## Important architectural constraint

OpenMontage is agent-first: an AI coding/production agent reads pipeline manifests and skills, then invokes the Python tools. The repository does not expose a general-purpose HTTP video-generation API that can safely be started with Gunicorn. Do not deploy it using `gunicorn your_application.wsgi`.

## Target architecture

- **Cloudflare Worker + D1** remain the public control plane: authentication, user accounts, plans, credit ledger, payment verification, and job ownership.
- **Integration API** is a separate FastAPI service. It authenticates requests from the Worker, validates job payloads, creates job IDs, reports status, and stores only job metadata.
- **Durable queue / job store** must be external to the Render free instance. An in-memory queue or local disk is not durable across restarts/sleep.
- **OpenMontage agent runner** is a separate, controlled process with access to the OpenMontage checkout, Python dependencies, Node.js/Remotion, and FFmpeg. It selects and executes the prescribed pipeline and approval gates.
- **Media storage** should use object storage (for example Cloudflare R2); do not rely on an ephemeral Render filesystem for final videos.

## Request lifecycle

1. The user submits a creation request in ELPRO AI STUDIO.
2. The Cloudflare Worker authenticates the user and checks available credits.
3. The Worker creates a pending job record and sends a signed request to the Integration API.
4. The Integration API validates the request and enqueues it durably.
5. The agent runner claims the job, follows OpenMontage's pipeline and approval rules, and reports progress.
6. The finished media is uploaded to object storage.
7. The runner reports the result; the Worker reconciles credits only according to the application's explicit success/refund rules.
8. The user sees status and a download link in ELPRO AI STUDIO.

## Security requirements

- Use a dedicated service-to-service secret between Cloudflare and the Integration API; never put it in browser JavaScript.
- Keep provider API keys in server-side secret storage only.
- Validate request size, prompt length, media type, user/job ownership, and allowed callback URLs.
- Use signed, timestamped requests and reject replays.
- Never trust a client-supplied user ID, credit balance, payment status, or final media URL.
- Do not grant paid credits or mark a subscription active until the payment provider confirms success server-to-server.
- Add rate limits, job timeouts, cancellation, idempotency keys, and audit logs before production.

## Hosting reality

Render's free web service (512 MB RAM, sleeping on inactivity) is suitable only for a lightweight API experiment. It is not a suitable host for the full OpenMontage toolchain, FFmpeg/Remotion video rendering, or a local Wan model. Wan 2.2 local generation requires a compatible GPU and substantial memory. A free web-service instance must not be presented as an unlimited free video engine.

## Implementation sequence

1. Build and test the Integration API contract (health, submit, status) without running video generation.
2. Add durable queue and object storage.
3. Build the agent-runner process and connect it to the queue.
4. Integrate Cloudflare Worker authentication, job records, credit reservation/reconciliation, and callbacks.
5. Add a real generation provider only after its runtime and costs/quotas are verified.
6. Run end-to-end sandbox tests; keep live payments disabled until explicitly reviewed.

## Current status

No API, queue, agent runner, or video-generation endpoint is implemented by this document. Do not deploy this repository as a video API until those components exist and have passed tests.
