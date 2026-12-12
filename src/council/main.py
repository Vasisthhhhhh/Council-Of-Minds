from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from .config import get_settings
from .providers import build_provider
from .orchestrator import CouncilOrchestrator
from .schemas import DeliberationRequest
from .storage import HistoryStore

settings = get_settings()
store = HistoryStore(settings.db_path)

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title="Council of Minds", version="1.0.0",
              description="Multi-agent deliberation and decision-support system.", lifespan=lifespan)

STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return (STATIC / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
async def health():
    return {"status": "ok", "provider_default": settings.provider, "max_rounds": settings.max_rounds, "version": "1.0.0"}

@app.get("/api/history")
async def history(limit: int = 30):
    return store.list(max(1, min(limit, 100)))

@app.get("/api/history/{item_id}")
async def history_item(item_id: str):
    result = store.get(item_id)
    if not result:
        raise HTTPException(404, "Deliberation not found")
    return result

@app.post("/api/deliberate")
async def deliberate(request: DeliberationRequest):
    try:
        provider = build_provider(request.provider, settings)
        engine = CouncilOrchestrator(provider, settings.max_rounds)
        result = await engine.deliberate(request.question, request.context,
                                         request.rounds, request.agents)
        store.save(result)
        return result
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, f"Model provider error: {exc}") from exc

@app.post("/api/history/{item_id}/notes")
async def add_note(item_id: str, payload: dict):
    if not store.get(item_id):
        raise HTTPException(404, "Deliberation not found")
    note = str(payload.get("note", "")).strip()
    if not note or len(note) > 2000:
        raise HTTPException(422, "Note must contain 1 to 2000 characters.")
    store.add_note(item_id, note)
    return {"saved": True}
