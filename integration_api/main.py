"""Minimal control API for ELPRO AI STUDIO.

This service does not render videos. Job submission stays disabled until a
durable queue, persistent media storage, and an inference runner are connected.
"""
import os
import secrets
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="ELPRO AI STUDIO Integration API",
    version="0.2.0",
    description="Secure boundary between the Cloudflare Worker and the video runner.",
)


class JobRequest(BaseModel):
    request_id: str = Field(min_length=8, max_length=128)
    user_ref: str = Field(min_length=1, max_length=128)
    pipeline: str = Field(pattern=r"^(text-to-video|image-to-video|ai-ad)$")
    prompt: str = Field(min_length=3, max_length=4000)
    aspect_ratio: str = Field(default="16:9", pattern=r"^(16:9|9:16|1:1)$")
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


def readiness_checks() -> dict[str, bool]:
    """Report configuration presence only; never expose values or claim connectivity."""
    return {
        "service_auth_configured": bool(os.getenv("ELPRO_SERVICE_TOKEN")),
        "runner_url_configured": bool(os.getenv("COMFYUI_BASE_URL")),
        "runner_token_configured": bool(os.getenv("COMFYUI_API_TOKEN")),
        "runner_enabled_flag": os.getenv("ELPRO_RUNNER_ENABLED", "false").lower() == "true",
    }


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "ok": True,
        "service": "elpro-openmontage-integration",
        "api_version": "0.2.0",
        "video_generation": "disabled",
    }


@app.get("/ready")
def readiness() -> dict[str, Any]:
    checks = readiness_checks()
    ready = all(checks.values())
    return {
        "ready": ready,
        "checks": checks,
        "note": (
            "Configuration presence only; a real runner connection and test generation "
            "are still required."
        ),
    }


@app.post("/v1/jobs", status_code=503)
def submit_job(
    payload: JobRequest,
    authorization: str | None = Header(default=None),
) -> dict[str, str]:
    require_service_token(authorization)
    # Deliberately refuse jobs until durable queue, R2 persistence, and runner
    # integration have passed end-to-end tests.
    raise HTTPException(
        status_code=503,
        detail="Video job intake is disabled until the complete production pipeline is verified.",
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
