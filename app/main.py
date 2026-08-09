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
from app.core.wifi_scanner import run_wifi_analysis
from app.core.speedtest import run_speedtest, get_speedtest_history
from app.core.mesh_planner import MeshPlanner, MeshNode, RoomWall
from app.core.walktest import get_active_session, WalktestSession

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


class MeshNodeIn(BaseModel):
    node_id: str = "router"
    x: int = Field(50, ge=0, le=100)
    y: int = Field(50, ge=0, le=100)
    power: int = Field(20, ge=0, le=30)
    freq: str = "2.4"


class MeshWallIn(BaseModel):
    x1: int = Field(0, ge=0, le=100)
    y1: int = Field(0, ge=0, le=100)
    x2: int = Field(100, ge=0, le=100)
    y2: int = Field(0, ge=0, le=100)
    material: str = "brick"


class MeshPlanIn(BaseModel):
    nodes: list[MeshNodeIn] = []
    walls: list[MeshWallIn] = []
    resolution: int = Field(10, ge=5, le=20)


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


@app.get("/api/wifi-scan")
async def wifi_scan():
    """Real Wi-Fi scan and congestion analysis (ethical, read-only)."""
    return run_wifi_analysis()


@app.post("/api/speedtest")
async def speedtest_endpoint():
    """Run internet speed test and save to history."""
    return run_speedtest()


@app.get("/api/speedtest-history")
async def speedtest_history(limit: int = 10):
    """Get recent speed test history."""
    return get_speedtest_history(limit)


@app.post("/api/chat")
async def chat(body: ChatIn):
    return await assistant.answer(body.message)


class WalktestMeasureIn(BaseModel):
    x: float = Field(..., ge=0, le=100)
    y: float = Field(..., ge=0, le=100)
    rssi: int | None = None  # Əgər None olarsa, avtomatik oxunacaq


class WalktestSaveIn(BaseModel):
    session_name: str = "Otaq Scan"


@app.post("/api/mesh-plan")
async def mesh_plan(body: MeshPlanIn):
    """Calculate Wi-Fi heatmap based on node positions and walls."""
    planner = MeshPlanner()
    
    # Add nodes
    for n in body.nodes:
        planner.add_node(MeshNode(
            node_id=n.node_id,
            x=n.x,
            y=n.y,
            power=n.power,
            freq=n.freq
        ))
    
    # Add walls
    for w in body.walls:
        planner.add_wall(RoomWall(
            x1=w.x1, y1=w.y1,
            x2=w.x2, y2=w.y2,
            material=w.material
        ))
    
    # Calculate heatmap
    result = planner.calculate_heatmap(resolution=body.resolution)
    return result


@app.get("/api/walktest/status")
async def walktest_status():
    """Get current walktest session status and measurements."""
    session = get_active_session()
    return {
        "session_id": session.session_id,
        "measurement_count": len(session.measurements),
        "measurements": session.measurements
    }


@app.post("/api/walktest/measure")
async def walktest_measure(body: WalktestMeasureIn):
    """Add a new measurement point with real WiFi signal reading."""
    session = get_active_session()
    measurement = session.add_measurement(x=body.x, y=body.y, custom_rssi=body.rssi)
    
    if measurement.get('rssi') is None:
        return {
            "success": False,
            "error": "WiFi signal oxuna bilmədi. Zəhmət olmasa əl ilə RSSI dəyərini daxil edin.",
            "measurement": measurement
        }
    
    return {
        "success": True,
        "measurement": measurement
    }


@app.post("/api/walktest/save")
async def walktest_save(body: WalktestSaveIn | None = None):
    """Save current walktest session to history."""
    session = get_active_session()
    if not session.measurements:
        return {"success": False, "error": "Heç bir ölçmə yoxdur"}
    
    saved_data = session.save_session()
    # Yeni sessiya başlat
    global _active_session
    from app.core.walktest import WalktestSession
    _active_session = WalktestSession()
    
    return {
        "success": True,
        "session_saved": saved_data
    }


@app.get("/api/walktest/history")
async def walktest_history(limit: int = 5):
    """Get recent walktest sessions."""
    from app.core.walktest import WALKTEST_FILE
    import json
    
    if not WALKTEST_FILE.exists():
        return {"sessions": []}
    
    try:
        with open(WALKTEST_FILE, "r") as f:
            history = json.load(f)
        return {"sessions": history[-limit:]}
    except:
        return {"sessions": []}


@app.post("/api/walktest/heatmap")
async def walktest_heatmap(resolution: int = 5):
    """Generate interpolated heatmap from current measurements."""
    session = get_active_session()
    if not session.measurements:
        return {"heatmap": [], "error": "Ölçmə yoxdur"}
    
    grid = session.get_interpolated_heatmap(resolution=resolution)
    return {
        "heatmap": grid,
        "measurement_count": len(session.measurements)
    }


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
