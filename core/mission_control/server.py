"""FastAPI server for Mission Control Platform.

Provides HTTP GET endpoints, a WebSocket streaming endpoint,
and serves compiled static frontend assets.
"""

from __future__ import annotations

from pathlib import Path
from fastapi import FastAPI, WebSocket
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from core.mission_control.engine import MissionControlEngine
from core.mission_control.api import MissionControlAPI

# Initialize singleton engine and API wrapper
engine = MissionControlEngine()
api = engine.api  # MissionControlAPI instance

app = FastAPI(title="FIOS Mission Control API", version="1.0")

# Allow origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def model_to_json(model):
    """Convert Pydantic models to JSON-serializable dicts."""
    return model.model_dump()


@app.get("/executive", response_model=None)
async def executive():
    return JSONResponse(content=model_to_json(api.get_executive()))


@app.get("/macro", response_model=None)
async def macro():
    return JSONResponse(content=model_to_json(api.get_macro()))


@app.get("/expectations", response_model=None)
async def expectations():
    return JSONResponse(content=model_to_json(api.get_expectations()))


@app.get("/regime", response_model=None)
async def regime():
    return JSONResponse(content=model_to_json(api.get_regime()))


@app.get("/cross-asset", response_model=None)
async def cross_asset():
    return JSONResponse(content=model_to_json(api.get_cross_asset()))


@app.get("/decision", response_model=None)
async def decision():
    return JSONResponse(content=model_to_json(api.get_decision()))


@app.get("/calendar", response_model=None)
async def calendar():
    return JSONResponse(content=model_to_json(api.get_calendar()))


@app.get("/validation", response_model=None)
async def validation():
    return JSONResponse(content=model_to_json(api.get_validation()))


@app.get("/portfolio", response_model=None)
async def portfolio():
    return JSONResponse(content=model_to_json(api.get_portfolio()))


@app.get("/research", response_model=None)
async def research():
    return JSONResponse(content=model_to_json(api.get_research()))


@app.get("/alerts", response_model=None)
async def alerts():
    return JSONResponse(content=[model_to_json(a) for a in api.get_alerts()])


# WebSocket endpoint for live updates
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    snapshot = await api.stream_websocket()
    await ws.send_json(model_to_json(snapshot))
    await ws.close()


# Mount compiled frontend dist assets if present
dist_path = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if dist_path.exists():
    app.mount("/assets", StaticFiles(directory=dist_path / "assets"), name="assets")

    @app.get("/", response_class=FileResponse)
    async def serve_index():
        return FileResponse(dist_path / "index.html")
