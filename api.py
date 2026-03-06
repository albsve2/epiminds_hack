from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from main import run_swarm
from shared_whiteboard import get_section


class CampaignRequest(BaseModel):
    brand: str = Field(..., min_length=1)
    problem: str = Field(..., min_length=1)
    current_approach: str = ""
    goal: str = ""
    channels: str = ""


class RunRequest(BaseModel):
    campaign: CampaignRequest
    timeout_seconds: int = Field(default=240, ge=30, le=1800)
    include_sections: bool = Field(default=False)


app = FastAPI(title="SwarmInsight API", version="1.0.0")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/run")
def run_campaign(payload: RunRequest) -> Dict[str, Any]:
    try:
        result = run_swarm(
            campaign=payload.campaign.model_dump(),
            timeout_seconds=payload.timeout_seconds,
        )
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Swarm run failed: {exc}") from exc

    response: Dict[str, Any] = {
        "campaign": result["campaign"],
        "synthesis": result["synthesis"],
    }

    if payload.include_sections:
        response["sections"] = {
            "cultural": get_section("cultural"),
            "behavioral": get_section("behavioral"),
            "neuroscience": get_section("neuroscience"),
            "sociologist": get_section("sociologist"),
            "linguist": get_section("linguist"),
            "contrarian": get_section("contrarian"),
            "fear": get_section("fear"),
            "meta": get_section("meta"),
            "youtube_tiktok": get_section("youtube_tiktok"),
            "contradiction": get_section("contradiction"),
            "synthesizer": get_section("synthesizer"),
        }

    return response
