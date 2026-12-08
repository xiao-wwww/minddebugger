import hashlib
import json
import os
import secrets
import sqlite3
import time
from collections import deque
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from . import provider, public_budget, session


@asynccontextmanager
async def lifespan(_app):
    if os.getenv("PUBLIC_LIVE_MODE") == "1":
        try:
            summary = public_budget.audit()
        except ValueError:
            summary = {"status": "unavailable"}
        print(
            "PUBLIC_LEDGER_AUDIT "
            + json.dumps(
                {
                    "boot": secrets.token_hex(8),
                    "commit": os.getenv("RENDER_GIT_COMMIT"),
                    **summary,
                },
                sort_keys=True,
            ),
            flush=True,
        )
    yield


app = FastAPI(title="MindDebugger", version="0.2.0", docs_url=None, redoc_url=None, lifespan=lifespan)
ROOT = Path(__file__).resolve().parents[1]
STARTS = deque()
if os.getenv("ALLOWED_ORIGINS"):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=os.environ["ALLOWED_ORIGINS"].split(","),
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type", "X-Session"],
    )


@contextmanager
def database():
    path = Path(os.getenv("MINDDEBUGGER_DB", ROOT / ".local" / "sessions.sqlite"))
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=5)
    try:
        db.execute(
            "CREATE TABLE IF NOT EXISTS sessions (owner TEXT PRIMARY KEY, state TEXT, expires REAL)"
        )
        db.execute("DELETE FROM sessions WHERE expires < ?", (time.time(),))
        yield db
        db.commit()
    finally:
        db.close()


class Start(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Literal["guided", "demo", "free"]
    description: str = Field(default="", max_length=1200)
    scope: Literal["assignment_aliasing", "list_mutation"] = "assignment_aliasing"


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revision: int = Field(ge=0)
    kind: Literal["answer", "simulate", "repair", "stop", "restart"]
    question: str = Field(default="", max_length=40)
    value: str = Field(default="", max_length=1200)


def owner(token):
    if not token or len(token) > 80:
        raise HTTPException(404, "Session unavailable.")
    return hashlib.sha256(token.encode()).hexdigest()


@app.middleware("http")
async def bounds(request: Request, call_next):
    if request.method == "POST":
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or int(size) > 12000:
            return JSONResponse(
                {"detail": "Request exceeds size limit."}, status_code=413
            )
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            return JSONResponse({"detail": "JSON required."}, status_code=415)
        if request.url.path == "/api/session":
            moment = time.monotonic()
            while STARTS and STARTS[0] < moment - 60:
                STARTS.popleft()
            if len(STARTS) >= int(os.getenv("RATE_LIMIT_PER_MINUTE", "20")):
                return JSONResponse(
                    {"detail": "Session start limit reached. Try again in a minute."},
                    status_code=429,
                )
            STARTS.append(moment)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/api/health")
def health():
    from .engine import admit

    with database():
        admit("outer")
    return {
        "ready": True,
        "live_configured": provider.enabled()
        and (os.getenv("PUBLIC_LIVE_MODE") != "1" or public_budget.available()),
        "public_live": os.getenv("PUBLIC_LIVE_MODE") == "1",
    }


@app.post("/api/session")
def start(data: Start):
    token = secrets.token_urlsafe(32)
    s = session.create(
        data.mode, scope=data.scope if data.mode == "guided" else "assignment_aliasing"
    )
    if data.mode == "free":
        try:
            interpretation = provider.understand(s, data.description)
        except ValueError:
            raise HTTPException(
                503 if os.getenv("PUBLIC_LIVE_MODE") == "1" else 422,
                "Live interpretation is unavailable. Choose Guided diagnosis to continue with the curated library.",
            )
        if interpretation.scope in ("unsupported", "clarify"):
            raise HTTPException(
                422,
                "Describe a specific Python list assignment, rebinding or slice, or choose Guided diagnosis.",
            )
        if interpretation.scope != s["scope"]:
            previous = s["llm"]
            session_id = s["id"]
            s = session.create(data.mode, scope=interpretation.scope)
            s["id"] = session_id
            s["llm"] = previous
        s["provider"] = "OpenAI interpretation · curated library"
        s["interpretation"] = interpretation.restatement
        try:
            provider.generate(s, data.description)
            if s.get("generated"):
                s["provider"] = "OpenAI + validated library"
        except ValueError:
            pass
    with database() as db:
        if db.execute("SELECT count(*) FROM sessions").fetchone()[0] >= 500:
            raise HTTPException(429, "The session limit has been reached.")
        db.execute(
            "INSERT INTO sessions VALUES(?,?,?)",
            (
                owner(token),
                json.dumps(s),
                time.time() + 3600 * int(os.getenv("RETENTION_HOURS", "24")),
            ),
        )
    return {"token": token, "workspace": session.view(s)}


def fetch(db, key):
    row = db.execute("SELECT state FROM sessions WHERE owner=?", (key,)).fetchone()
    if not row:
        raise HTTPException(404, "Session unavailable.")
    return json.loads(row[0])


@app.get("/api/session")
def get_session(x_session: str = Header(default="")):
    with database() as db:
        return session.view(fetch(db, owner(x_session)))


@app.post("/api/action")
def action(data: Action, x_session: str = Header(default="")):
    key = owner(x_session)
    with database() as db:
        s = fetch(db, key)
        if s["revision"] != data.revision:
            raise HTTPException(
                409, "Workspace changed. Refresh to see the current question."
            )
        try:
            if data.kind in ("simulate", "answer"):
                session.answer(s, data.question, data.value, data.kind == "simulate")
            elif data.kind == "repair":
                session.repair(s, data.value)
            elif data.kind == "restart":
                session.restart(s)
            else:
                session.stop(s)
        except ValueError as err:
            raise HTTPException(422, str(err)) from err
        s["revision"] += 1
        db.execute("UPDATE sessions SET state=? WHERE owner=?", (json.dumps(s), key))
    if data.kind == "answer" and s["phase"] == "REPAIRING" and s["mode"] == "free":
        # External I/O must not keep the SQLite writer lock. Merge only the
        # explanation metadata if another tab advanced the session meanwhile.
        try:
            provider.explain(s)
        except ValueError:
            s["provider"] += " · curated repair"
        with database() as db:
            latest = fetch(db, key)
            if latest["revision"] == s["revision"]:
                db.execute(
                    "UPDATE sessions SET state=? WHERE owner=?", (json.dumps(s), key)
                )
            else:
                s = latest
    return session.view(s)


@app.delete("/api/session")
def delete(x_session: str = Header(default="")):
    with database() as db:
        db.execute("DELETE FROM sessions WHERE owner=?", (owner(x_session),))
    return {"deleted": True}


if (ROOT / "frontend/dist").is_dir():
    app.mount(
        "/", StaticFiles(directory=ROOT / "frontend/dist", html=True), name="workspace"
    )
