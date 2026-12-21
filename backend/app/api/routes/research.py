"""Research: web search + fast answer with sources, streaming.
Search uses DuckDuckGo (free, no key). Answer is built from sources;
with a Claude key it becomes a full AI-written answer."""
import json, re, threading, urllib.parse, urllib.request
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.services.storage import storage_dir
from app.services import payments, users as user_service

router = APIRouter(prefix="/api/research", tags=["research"])
_lock = threading.Lock()

def _file(): return storage_dir() / "research.json"
def _load() -> list:
    f = _file()
    if not f.exists(): return []
    try: return json.loads(f.read_text(encoding="utf-8"))
    except Exception: return []
def _save(rows): _file().write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

def _user(request: Request) -> dict:
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if not user:
        raise HTTPException(401, "Please sign in to use Research.")
    return user

def search_web(query: str, count: int = 6) -> list[dict]:
    url = "https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 KVS-AI-Geol"})
    try:
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "ignore")
    except Exception:
        return []
    clean = lambda s: re.sub(r"<[^>]+>", "", s).strip()
    links = re.findall(r'<a[^>]+href="([^"]+)"[^>]*class=.result-link.[^>]*>(.*?)</a>', html, re.S)
    if not links:
        links = re.findall(r'class="result__a" href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
    snippets = re.findall(r"class='result-snippet'[^>]*>(.*?)</td>", html, re.S)
    results = []
    for i, (href, title) in enumerate(links[:count]):
        if "uddg=" in href:
            href = urllib.parse.unquote(href.split("uddg=")[1].split("&")[0])
        results.append({"title": clean(title), "url": href,
                        "snippet": clean(snippets[i]) if i < len(snippets) else ""})
    return results

def build_answer(query: str, sources: list[dict], deep: bool) -> str:
    if not sources:
        return f"I could not find reliable sources for \"{query}\" right now. Please try a different wording."
    lines = [f"Here is what I found about **{query}**:\n"]
    for i, s in enumerate(sources[: 8 if deep else 4], 1):
        if s["snippet"]:
            lines.append(f"{s['snippet']} [{i}]")
    if deep:
        lines.append("\n**Key points**")
        for s in sources[:6]:
            lines.append(f"- {s['title']}")
        lines.append("\nOpen the sources below to read the full details.")
    return "\n".join(lines)

class ResearchRequest(BaseModel):
    query: str
    deep: bool = False
    save_history: bool = True

def _check_limit(user: dict):
    if payments.plan_active(user):
        return
    today = datetime.now(timezone.utc).date().isoformat()
    used = sum(1 for r in _load() if r["user_id"] == user["id"] and r["created_at"].startswith(today))
    if used >= 3:
        raise HTTPException(402, "Free plan includes 3 research searches per day. Upgrade for unlimited Research.")

@router.post("")
def research(req: ResearchRequest, request: Request):
    user = _user(request); _check_limit(user)
    sources = search_web(req.query, 8 if req.deep else 6)
    answer = build_answer(req.query, sources, req.deep)
    if req.save_history:
        with _lock:
            rows = _load()
            rows.append({"user_id": user["id"], "query": req.query, "answer": answer,
                         "sources": sources, "deep": req.deep,
                         "created_at": datetime.now(timezone.utc).isoformat()})
            _save(rows[-500:])
    return {"answer": answer, "sources": sources}

@router.post("/stream")
def research_stream(req: ResearchRequest, request: Request):
    user = _user(request); _check_limit(user)
    def gen():
        sources = search_web(req.query, 8 if req.deep else 6)
        answer = build_answer(req.query, sources, req.deep)
        for word in answer.split(" "):
            yield f"data: {json.dumps({'text': word + ' '})}\n\n"
        yield f"data: {json.dumps({'sources': sources, 'done': True})}\n\n"
        if req.save_history:
            with _lock:
                rows = _load()
                rows.append({"user_id": user["id"], "query": req.query, "answer": answer,
                             "sources": sources, "deep": req.deep,
                             "created_at": datetime.now(timezone.utc).isoformat()})
                _save(rows[-500:])
    return StreamingResponse(gen(), media_type="text/event-stream")

@router.get("/history")
def history(request: Request):
    user = _user(request)
    return {"history": [r for r in reversed(_load()) if r["user_id"] == user["id"]][:50]}

@router.delete("/history")
def clear_history(request: Request):
    user = _user(request)
    with _lock:
        _save([r for r in _load() if r["user_id"] != user["id"]])
    return {"message": "Research history deleted."}
