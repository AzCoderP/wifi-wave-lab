"""WiFi Wave Lab — FastAPI application."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app import __version__
from app.config import get_settings
from app.core.advisor import HomeProfile, recommend
from app.core.assistant import WifiAssistant
from app.core.knowledge import WifiKnowledge
from app.core.selfcheck import run_self_check

BASE = Path(__file__).resolve().parent
settings = get_settings()
knowledge = WifiKnowledge(settings.knowledge_path)
assistant = WifiAssistant(settings, knowledge)

app = FastAPI(
    title="WiFi Wave Lab",
    description="Ethical home Wi-Fi education, advisor, and self-check by Polad",
    version=__version__,
)
app.mount("/static", StaticFiles(directory=str(BASE / "web" / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE / "web" / "templates"))


class AdviceIn(BaseModel):
    rooms: int = Field(3, ge=1, le=30)
    floors: int = Field(1, ge=1, le=10)
    thick_walls: bool = False
    device_count: int = Field(10, ge=1, le=200)
    main_use: str = "mixed"
    has_wifi6e_devices: bool = False
    apartment_dense: bool = True


class ChatIn(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    # Starlette 0.37+: TemplateResponse(request, name, context)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "version": __version__,
            "bands": knowledge.bands,
            "generations": knowledge.generations,
            "ethics": knowledge.ethics,
            "ai_ready": assistant.ai_ready,
        },
    )


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "version": __version__,
        "ai_ready": assistant.ai_ready,
        "project": "wifi-wave-lab",
    }


@app.get("/api/bands")
async def bands():
    return {"bands": knowledge.bands, "generations": knowledge.generations}


@app.get("/api/faq")
async def faq():
    return {"items": knowledge.faq, "ethics": knowledge.ethics}


@app.post("/api/advice")
async def advice(body: AdviceIn):
    profile = HomeProfile(**body.model_dump())
    result = recommend(profile)
    return result.to_dict()


@app.post("/api/selfcheck")
async def selfcheck():
    return run_self_check()


@app.post("/api/chat")
async def chat(body: ChatIn):
    return await assistant.answer(body.message)


def run() -> None:
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    run()
