import logging
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ai.registries.agent_registry import list_agents
from ai.registries.model_registry import MODELS
from ai.prompts.registry import PROMPTS
from services.ai_orchestrator.cio import run_chat, run_cio, run_market_reasoning
from services.auth_service.auth import (
    RegisterRequest,
    LoginRequest,
    create_access_token,
    decode_token,
)
from services.economic_service.calendar import get_calendar_events, get_today_high_impact
from services.market_data_service.snapshot import get_dashboard_market_summary, get_forex_strength
from services.news_service.feed import get_news_feed, get_news_by_category
from services.user_service.user_repository import authenticate_user, create_user, get_user_by_email, user_to_dict
from shared.config.settings import settings
from shared.database.models import get_db, init_db
from shared.types.responses import error_response, success_response
from shared.events.event_bus import emit_event, get_recent_events

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s %(message)s",
)
logger = logging.getLogger("api-gateway")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.warning("Database init skipped (may be unavailable): %s", e)
    yield


app = FastAPI(
    title="FIOS API Gateway",
    description="Financial Intelligence Operating System — versioned REST API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def correlation_middleware(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    request.state.correlation_id = correlation_id
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000, 2)
    response.headers["X-Correlation-ID"] = correlation_id
    response.headers["X-Response-Time-Ms"] = str(duration_ms)
    return response


class ChatRequest(BaseModel):
    query: str


class ReasoningRequest(BaseModel):
    query: str


def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization")
    token = authorization.split(" ", 1)[1]
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = get_user_by_email(db, payload.email)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# =====================
# Health & Version
# =====================

@app.get("/health")
def health():
    return success_response({"status": "healthy", "service": "api-gateway"})


@app.get("/v1/health")
def health_v1():
    return success_response({
        "status": "healthy",
        "service": "api-gateway",
        "environment": settings.environment,
        "dependencies": {
            "database": "configured",
            "redis": settings.redis_url,
            "qdrant": settings.qdrant_url,
        },
    })


@app.get("/v1/version")
def version():
    return success_response({"version": "1.0.0", "product": "FIOS"})


# =====================
# Auth
# =====================

@app.post("/v1/auth/register")
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if get_user_by_email(db, body.email):
        return error_response("EMAIL_EXISTS", "Email already registered")
    user = create_user(db, body.email, body.password, body.full_name)
    token = create_access_token(str(user.id), user.email, user.role)
    return success_response({"user": user_to_dict(user), "access_token": token})


@app.post("/v1/auth/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, body.email, body.password)
    if not user:
        return error_response("INVALID_CREDENTIALS", "Invalid email or password")
    token = create_access_token(str(user.id), user.email, user.role)
    return success_response({"user": user_to_dict(user), "access_token": token})


@app.get("/v1/users/me")
def me(user=Depends(get_current_user)):
    return success_response(user_to_dict(user))


# =====================
# MVP — Economic Calendar
# =====================

@app.get("/v1/calendar/events")
def calendar_events(
    currency: str = Query(None),
    impact: str = Query(None),
    limit: int = Query(50, le=100),
):
    events = get_calendar_events(currency=currency, impact=impact, limit=limit)
    return success_response(events, meta={"count": len(events)})


@app.get("/v1/calendar/today")
def calendar_today():
    events = get_today_high_impact()
    return success_response(events, meta={"count": len(events)})


# =====================
# MVP — News Feed
# =====================

@app.get("/v1/news")
def news(query: str = Query("forex economic news"), limit: int = Query(20, le=50)):
    articles = get_news_feed(query=query, limit=limit)
    return success_response(articles, meta={"count": len(articles)})


@app.get("/v1/news/category/{category}")
def news_category(category: str, limit: int = Query(10, le=30)):
    articles = get_news_by_category(category, limit=limit)
    return success_response(articles, meta={"count": len(articles), "category": category})


# =====================
# MVP — Market Data & Dashboard
# =====================

@app.get("/v1/market/summary")
def market_summary():
    return success_response(get_dashboard_market_summary())


@app.get("/v1/market/currency-strength")
def currency_strength():
    return success_response(get_forex_strength())


@app.get("/v1/dashboard")
def dashboard():
    market = get_dashboard_market_summary()
    events = get_today_high_impact()
    news = get_news_feed(limit=10)
    strength = get_forex_strength()
    return success_response({
        "market_summary": market,
        "top_events_today": events,
        "news_feed": news,
        "currency_strength": strength,
        "ai_insights": {
            "morning_brief_available": True,
            "market_regime": market.get("regime", "UNKNOWN"),
        },
    })


# =====================
# MVP — AI Chat & Reasoning
# =====================

@app.get("/v1/events")
def recent_events(limit: int = Query(50, le=100)):
    return success_response(get_recent_events(limit=limit))


@app.post("/v1/chat")
def chat(body: ChatRequest):
    if not body.query.strip():
        return error_response("INVALID_QUERY", "Query cannot be empty")
    result = run_chat(body.query)
    emit_event("ChatQueryProcessed", "api-gateway", {"query": body.query})
    return success_response(result)


@app.post("/v1/reasoning")
def reasoning(body: ReasoningRequest):
    if not body.query.strip():
        return error_response("INVALID_QUERY", "Query cannot be empty")
    result = run_market_reasoning(body.query)
    return success_response(result)


@app.post("/v1/intelligence/council")
def intelligence_council(body: ChatRequest):
    if not body.query.strip():
        return error_response("INVALID_QUERY", "Query cannot be empty")
    result = run_cio(body.query)
    return success_response(result)


# =====================
# AI Registries
# =====================

@app.get("/v1/agents")
def agents():
    return success_response(list_agents())


@app.get("/v1/prompts")
def prompts():
    return success_response(list(PROMPTS.keys()))


@app.get("/v1/models")
def models():
    return success_response(MODELS)


# =====================
# Dashboard UI
# =====================

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>FIOS Dashboard</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh}
header{padding:1rem 2rem;border-bottom:1px solid #334155;display:flex;justify-content:space-between;align-items:center}
h1{font-size:1.25rem;color:#38bdf8}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1rem;padding:1.5rem 2rem}
.card{background:#1e293b;border-radius:8px;padding:1rem;border:1px solid #334155}
.card h2{font-size:.875rem;color:#94a3b8;margin-bottom:.75rem;text-transform:uppercase;letter-spacing:.05em}
.item{padding:.5rem 0;border-bottom:1px solid #334155;font-size:.875rem}
.item:last-child{border:none}
.badge{display:inline-block;padding:2px 8px;border-radius:4px;font-size:.75rem;font-weight:600}
.badge-high{background:#dc262633;color:#fca5a5}
.badge-medium{background:#d9770633;color:#fdba74}
.chat-section{padding:1.5rem 2rem}
.chat-box{display:flex;gap:.5rem;margin-top:.5rem}
.chat-box input{flex:1;padding:.75rem;border-radius:6px;border:1px solid #334155;background:#1e293b;color:#e2e8f0}
.chat-box button{padding:.75rem 1.5rem;background:#2563eb;color:white;border:none;border-radius:6px;cursor:pointer}
#chat-result{margin-top:1rem;background:#1e293b;padding:1rem;border-radius:8px;white-space:pre-wrap;font-size:.875rem;display:none}
.loading{opacity:.6}
</style>
</head>
<body>
<header><h1>FIOS — Financial Intelligence Operating System</h1><span id="regime">Loading...</span></header>
<div class="grid">
  <div class="card"><h2>Top Events Today</h2><div id="events">Loading...</div></div>
  <div class="card"><h2>Currency Strength</h2><div id="strength">Loading...</div></div>
  <div class="card"><h2>News Feed</h2><div id="news">Loading...</div></div>
  <div class="card"><h2>Market Summary</h2><div id="market">Loading...</div></div>
</div>
<div class="chat-section">
  <h2 style="font-size:1rem;margin-bottom:.5rem">AI Fundamental Chat</h2>
  <div class="chat-box">
    <input id="query" placeholder="Why is EURUSD falling?" />
    <button onclick="askChat()">Ask</button>
  </div>
  <div id="chat-result"></div>
</div>
<script>
async function loadDashboard(){
  const r=await fetch('/v1/dashboard');
  const j=await r.json();
  if(!j.success)return;
  const d=j.data;
  document.getElementById('regime').textContent='Regime: '+(d.market_summary?.regime||'N/A');
  document.getElementById('events').innerHTML=(d.top_events_today||[]).map(e=>
    `<div class="item"><strong>${e.event_name}</strong> (${e.currency})<br/>
    <span class="badge badge-${e.impact.toLowerCase()}">${e.impact}</span> Forecast: ${e.forecast||'N/A'}</div>`
  ).join('')||'No high-impact events';
  const cs=d.currency_strength?.currency_strength||{};
  document.getElementById('strength').innerHTML=Object.entries(cs).map(([k,v])=>
    `<div class="item">${k}: ${v.toFixed(2)}%</div>`
  ).join('')||'No data';
  document.getElementById('news').innerHTML=(d.news_feed||[]).slice(0,5).map(n=>
    `<div class="item"><strong>${n.title}</strong><br/><span class="badge badge-${n.impact_score.toLowerCase()}">${n.category}</span></div>`
  ).join('')||'No news';
  document.getElementById('market').innerHTML=`<div class="item">Forex pairs: ${Object.keys(d.market_summary?.forex||{}).length}</div>
    <div class="item">Indices: ${Object.keys(d.market_summary?.indices||{}).length}</div>`;
}
async function askChat(){
  const q=document.getElementById('query').value;
  const el=document.getElementById('chat-result');
  el.style.display='block';el.classList.add('loading');el.textContent='Analyzing...';
  const r=await fetch('/v1/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:q})});
  const j=await r.json();
  el.classList.remove('loading');
  if(j.success){
    const d=j.data;
    el.textContent=(d.executive_summary||'')+'\\n\\n'+(d.explanation||'')+'\\n\\nConfidence: '+(d.confidence_score||'N/A');
  }else{el.textContent='Error: '+(j.errors?.[0]?.message||'Unknown');}
}
loadDashboard();
</script>
</body>
</html>"""


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_ui():
    return DASHBOARD_HTML
