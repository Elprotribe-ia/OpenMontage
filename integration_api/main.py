"""Minimal control API for ELPRO AI STUDIO.

This service does not render videos. Job submission stays disabled until a
durable queue and the OpenMontage agent runner are connected.
"""
import os
import secrets
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="ELPRO AI STUDIO Integration API",
    version="0.1.0",
    description="Secure boundary between the Cloudflare Worker and OpenMontage.",
)


class JobRequest(BaseModel):
    request_id: str = Field(min_length=8, max_length=128)
    user_ref: str = Field(min_length=1, max_length=128)
    pipeline: str = Field(min_length=1, max_length=80)
    prompt: str = Field(min_length=1, max_length=8000)
    aspect_ratio: str = Field(default="16:9", pattern=r"^(16:9|9:16|1:1|4:5)$")
    input_asset_ref: str | None = Field(default=None, max_length=512)


def require_service_token(authorization: str | None) -> None:
    expected = os.getenv("ELPRO_SERVICE_TOKEN")
    if not expected:
        raise HTTPException(status_code=503, detail="Service authentication is not configured.")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing service credentials.")
    supplied = authorization.removeprefix("Bearer ").strip()
    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Invalid service credentials.")


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "ok": True,
        "service": "elpro-openmontage-integration",
        "api_version": "0.1.0",
        "queue": "not_configured",
        "runner": "not_connected",
        "media_storage": "not_configured",
        "video_generation": "disabled",
    }


@app.post("/v1/jobs", status_code=503)
def submit_job(
    payload: JobRequest,
    authorization: str | None = Header(default=None),
) -> dict[str, str]:
    require_service_token(authorization)
    # Deliberately refuse jobs: no durable queue/runner exists yet.
    raise HTTPException(
        status_code=503,
        detail=(
            "Job intake is not enabled. Connect a durable queue and the "
            "OpenMontage agent runner before accepting production jobs."
        ),
    )


@app.get("/v1/jobs/{job_id}", status_code=503)
def get_job(
    job_id: str,
    authorization: str | None = Header(default=None),
) -> dict[str, str]:
    require_service_token(authorization)
    raise HTTPException(
        status_code=503,
        detail="Job status is unavailable because the durable job store is not configured.",
    )
