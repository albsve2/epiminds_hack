from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from main import get_run_status_snapshot, run_swarm
class RunRequest(BaseModel):
    product_description: str = Field(..., min_length=1)
    timeout_seconds: int = Field(default=240, ge=30, le=1800)
    include_sections: bool = Field(default=False)
    sections: Optional[List[Literal[
        "cultural",
        "behavioral",
        "neuroscience",
        "sociologist",
        "linguist",
        "contrarian",
        "fear",
        "meta",
        "youtube_tiktok",
        "video_script",
        "contradiction",
        "synthesizer",
    ]]] = None


app = FastAPI(title="SwarmInsight API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


ALL_SECTIONS = [
    "cultural",
    "behavioral",
    "neuroscience",
    "sociologist",
    "linguist",
    "contrarian",
    "fear",
    "meta",
    "youtube_tiktok",
    "video_script",
    "contradiction",
    "synthesizer",
]


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/run")
def run_campaign(payload: RunRequest) -> Dict[str, Any]:
    try:
        result = run_swarm(
            product_description=payload.product_description,
            timeout_seconds=payload.timeout_seconds,
        )
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Swarm run failed: {exc}") from exc

    response: Dict[str, Any] = {
        "product_description": payload.product_description,
        "synthesis": result["synthesis"],
    }

    requested_sections = payload.sections
    if requested_sections or payload.include_sections:
        names = requested_sections or ALL_SECTIONS
        available = result.get("sections", {})
        response["sections"] = {name: available.get(name, "") for name in names}

    return response


@app.get("/run-status")
def run_status() -> Dict[str, Any]:
    return get_run_status_snapshot()
