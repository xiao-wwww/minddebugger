import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import sqlite3
import time
from functools import lru_cache
from threading import Lock
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from . import provider, public_budget, session


@asynccontextmanager
async def lifespan(_app):
    with database():
        pass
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


app = FastAPI(title="MindDebugger", version="0.2.1", docs_url=None, redoc_url=None, lifespan=lifespan)
ROOT = Path(__file__).resolve().parents[1]
STORE_LOCK = Lock()
VISITOR_SIGNER = secrets.token_bytes(32)
if os.getenv("ALLOWED_ORIGINS"):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=os.environ["ALLOWED_ORIGINS"].split(","),
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type", "X-Session"],
    )


@lru_cache(maxsize=8)
def initialize_store(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=5)
    try:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE IF NOT EXISTS sessions (owner TEXT PRIMARY KEY, state TEXT, expires REAL)")
        db.execute("CREATE TABLE IF NOT EXISTS starts (at REAL, network TEXT, visitor TEXT)")
        db.commit()
    finally:
        db.close()


@contextmanager
def database():
    path = Path(os.getenv("MINDDEBUGGER_DB", ROOT / ".local" / "sessions.sqlite"))
    with STORE_LOCK:
        initialize_store(path)
    db = sqlite3.connect(path, timeout=5)
    try:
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
    kind: Literal["answer", "simulate", "repair", "retry", "stop", "restart"]
    question: str = Field(default="", max_length=40)
    value: str = Field(default="", max_length=1200)


def owner(token):
    if not token or len(token) > 80:
        raise HTTPException(404, "Session unavailable.")
    return hashlib.sha256(token.encode()).hexdigest()


class JsonBounds:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        headers = Request(scope).headers
        size = headers.get("content-length")
        if size is not None:
            digits = size.lstrip("0") or "0"
            if not size.isascii() or not size.isdecimal() or len(digits) > 5 or int(digits) > 12000:
                return await JSONResponse({"detail": "Request exceeds size limit."}, 413)(scope, receive, send)
        if headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
            return await JSONResponse({"detail": "JSON required."}, 415)(scope, receive, send)
        body = bytearray()
        while True:
            event = await receive()
            if event["type"] == "http.disconnect":
                return
            chunk = event.get("body", b"")
            if len(body) + len(chunk) > 12000:
                return await JSONResponse({"detail": "Request exceeds size limit."}, 413)(scope, receive, send)
            body.extend(chunk)
            if not event.get("more_body"):
                break
        delivered = False
        async def bounded_receive():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}
        await self.app(scope, bounded_receive, send)


app.add_middleware(JsonBounds)


@app.middleware("http")
async def cache_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def audience(request, response):
    peer = request.client.host if request.client else ""
    # Render Free public ingress overwrites CF-Connecting-IP. Self-hosted
    # servers use the transport peer supplied by their trusted ASGI server.
    if os.getenv("RENDER") == "true" and os.getenv("PUBLIC_LIVE_MODE") == "1":
        peer = request.headers.get("cf-connecting-ip", peer)
    try:
        address = ipaddress.ip_address(peer)
        address = getattr(address, "ipv4_mapped", None) or address
        block = ipaddress.ip_network((address, 64 if address.version == 6 else 32), strict=False)
        network = str(block)
    except ValueError:
        network = "unknown-peer"
    cookie = request.cookies.get("md_visitor", "")
    visitor, _, signature = cookie.partition(".")
    def sign(value):
        return hmac.digest(VISITOR_SIGNER, value.encode(), "sha256").hex()
    if len(visitor) != 32 or not signature.isascii() or not hmac.compare_digest(sign(visitor), signature):
        visitor = secrets.token_hex(16)
        response.set_cookie("md_visitor", visitor + "." + sign(visitor), httponly=True,
                            secure=os.getenv("PUBLIC_LIVE_MODE") == "1", samesite="strict", max_age=86400)
    return hashlib.sha256(network.encode()).hexdigest(), visitor


def claim_slot(key, network, visitor):
    moment = time.time()
    limit = max(1, int(os.getenv("RATE_LIMIT_PER_MINUTE", "20")))
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM sessions WHERE expires <= ?", (moment,))
        if db.execute("SELECT count(*) FROM sessions").fetchone()[0] >= 500:
            raise HTTPException(429, "The session limit has been reached.")
        db.execute("DELETE FROM starts WHERE at <= ?", (moment - 60,))
        total, peers, visits = db.execute(
            "SELECT count(*),count(CASE WHEN network=? THEN 1 END),"
            "count(CASE WHEN visitor=? THEN 1 END) FROM starts", (network, visitor)
        ).fetchone()
        if total >= limit or peers >= max(1, (limit + 1) // 2) or visits >= max(1, (limit + 3) // 4):
            raise HTTPException(429, "Session start limit reached. Try again in a minute.", headers={"Retry-After":"60"})
        db.execute("INSERT INTO starts VALUES(?,?,?)", (moment, network, visitor))
        db.execute("INSERT INTO sessions VALUES(?,NULL,?)", (key, moment + 300))


@app.get("/api/health")
def health(request: Request, response: Response):
    from .engine import admit

    with database() as db:
        db.execute("SELECT 1 FROM sessions LIMIT 1").fetchone()
    admit("outer")
    if os.getenv("PUBLIC_LIVE_MODE") == "1":
        audience(request, response)
    return {
        "ready": True,
        "live_configured": provider.enabled()
        and (os.getenv("PUBLIC_LIVE_MODE") != "1" or public_budget.available()),
        "public_live": os.getenv("PUBLIC_LIVE_MODE") == "1",
    }


@app.post("/api/session")
def start(data: Start, request: Request, response: Response):
    if data.mode == "free" and not data.description.strip():
        raise HTTPException(422, "Describe your understanding of Python lists.")
    token = secrets.token_urlsafe(32)
    key = owner(token)
    identity = audience(request, response)
    claim_slot(key, *identity)
    try:
        if data.mode == "free":
            context = {"id": secrets.token_hex(8), "llm": [], "audience": identity}
            try:
                interpretation = provider.understand(context, data.description.strip())
            except public_budget.RateLimited as err:
                raise HTTPException(429, str(err)) from err
            except ValueError as err:
                raise HTTPException(
                    503 if os.getenv("PUBLIC_LIVE_MODE") == "1" else 422,
                    "Live interpretation is unavailable. Choose Guided diagnosis to continue.",
                ) from err
            if interpretation.scope == "clarify":
                raise HTTPException(422, "Describe one assignment, slice, append or list addition you want to explore.")
            if interpretation.scope == "unsupported":
                raise HTTPException(422, "This workspace covers Python list binding, slicing, append and list addition.")
            s = session.create("free", scope=interpretation.scope)
            s.update(context, interpretation=interpretation.restatement, provider="OpenAI interpretation · curated library")
            try:
                provider.generate(s, data.description)
                if s.get("generated"):
                    s["provider"] = "OpenAI + validated library"
            except ValueError:
                pass
            s.pop("audience", None)
        else:
            s = session.create(data.mode, scope=data.scope if data.mode == "guided" else "assignment_aliasing")
        workspace = session.view(s)
        with database() as db:
            updated = db.execute(
                "UPDATE sessions SET state=?,expires=? WHERE owner=? AND state IS NULL AND expires>?",
                (json.dumps(s), time.time() + 3600 * int(os.getenv("RETENTION_HOURS", "24")), key, time.time())
            )
            if not updated.rowcount:
                raise HTTPException(503, "Session preparation expired.")
        return {"token": token, "workspace": workspace}
    except BaseException:
        with database() as db:
            db.execute("DELETE FROM sessions WHERE owner=? AND state IS NULL", (key,))
        raise


def fetch(db, key):
    row = db.execute("SELECT state FROM sessions WHERE owner=? AND state IS NOT NULL AND expires>?", (key, time.time())).fetchone()
    if not row:
        raise HTTPException(404, "Session unavailable.")
    return json.loads(row[0])


@app.get("/api/session")
def get_session(x_session: str = Header(default="")):
    with database() as db:
        state = fetch(db, owner(x_session))
    return session.view(state)


@app.post("/api/action")
def action(data: Action, x_session: str = Header(default="")):
    key = owner(x_session)
    with database() as db:
        s = fetch(db, key)
    if s["revision"] != data.revision:
        raise HTTPException(409, "Workspace changed. Refresh to see the current question.")
    try:
        if data.kind in ("simulate", "answer"):
            session.answer(s, data.question, data.value, data.kind == "simulate")
        elif data.kind == "repair":
            session.repair(s, data.value)
        elif data.kind == "retry":
            session.retry(s)
        elif data.kind == "restart":
            session.restart(s)
        else:
            session.stop(s)
    except ValueError as err:
        raise HTTPException(422, str(err)) from err
    s["revision"] += 1
    with database() as db:
        updated = db.execute(
            "UPDATE sessions SET state=? WHERE owner=? AND expires>? AND json_extract(state,'$.revision')=?",
            (json.dumps(s), key, time.time(), data.revision)
        )
        if not updated.rowcount:
            fetch(db, key)
            raise HTTPException(409, "Workspace changed. Refresh to see the current question.")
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
