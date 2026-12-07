import hashlib
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from . import provider, session

app = FastAPI(title="MindDebugger", docs_url=None, redoc_url=None)
ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def database():
    path = Path(os.getenv("MINDDEBUGGER_DB",ROOT/".local"/"sessions.sqlite"))
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=5)
    try:
        db.execute("CREATE TABLE IF NOT EXISTS sessions (owner TEXT PRIMARY KEY, state TEXT, expires REAL)")
        db.execute("DELETE FROM sessions WHERE expires < ?",(time.time(),))
        yield db
        db.commit()
    finally:
        db.close()


class Start(BaseModel):
    model_config=ConfigDict(extra="forbid")
    mode: Literal["guided","demo","free"]
    description: str = Field(default="",max_length=1200)
    scope: Literal["assignment_aliasing","list_mutation"]="assignment_aliasing"


class Action(BaseModel):
    model_config=ConfigDict(extra="forbid")
    revision: int = Field(ge=0)
    kind: Literal["answer","simulate","repair","stop"]
    question: str = Field(default="",max_length=40)
    value: str = Field(default="",max_length=1200)


def owner(token):
    if not token or len(token)>80:
        raise HTTPException(404,"Session unavailable.")
    return hashlib.sha256(token.encode()).hexdigest()


@app.middleware("http")
async def bounds(request: Request, call_next):
    if request.method=="POST":
        size=request.headers.get("content-length","")
        if not size.isdecimal() or int(size)>12000:
            return JSONResponse({"detail":"Request exceeds size limit."},status_code=413)
        if request.headers.get("content-type","").split(";")[0]!="application/json":
            return JSONResponse({"detail":"JSON required."},status_code=415)
    response=await call_next(request)
    response.headers["Cache-Control"]="no-store"
    response.headers["X-Content-Type-Options"]="nosniff"
    return response


@app.get("/api/health")
def health():
    from .engine import admit
    with database():
        admit("outer")
    return {"ready":True}


@app.post("/api/session")
def start(data:Start):
    token=secrets.token_urlsafe(32)
    s=session.create(data.mode,scope=data.scope if data.mode=="guided" else "assignment_aliasing")
    if data.mode=="free":
        try:
            interpretation=provider.understand(s,data.description)
        except ValueError:
            raise HTTPException(422,"Live interpretation is unavailable. Choose Guided diagnosis to continue with the curated library.")
        if interpretation.scope in ("unsupported","clarify"):
            raise HTTPException(422,"Describe a specific Python list assignment, rebinding or slice, or choose Guided diagnosis.")
        if interpretation.scope!=s["scope"]:
            previous=s["llm"]
            s=session.create(data.mode,scope=interpretation.scope)
            s["llm"]=previous
        s["provider"]="OpenAI interpretation · curated library"
        s["interpretation"]=interpretation.restatement
        try:
            provider.generate(s,data.description)
            if s.get("generated"):
                s["provider"]="OpenAI + validated library"
        except ValueError:
            pass
    with database() as db:
        if db.execute("SELECT count(*) FROM sessions").fetchone()[0]>=500:
            raise HTTPException(429,"The session limit has been reached.")
        db.execute("INSERT INTO sessions VALUES(?,?,?)",(owner(token),json.dumps(s),time.time()+86400))
    return {"token":token,"workspace":session.view(s)}


def fetch(db, key):
    row=db.execute("SELECT state FROM sessions WHERE owner=?",(key,)).fetchone()
    if not row:
        raise HTTPException(404,"Session unavailable.")
    return json.loads(row[0])


@app.get("/api/session")
def get_session(x_session:str=Header(default="")):
    with database() as db:
        return session.view(fetch(db,owner(x_session)))


@app.post("/api/action")
def action(data:Action,x_session:str=Header(default="")):
    key=owner(x_session)
    with database() as db:
        s=fetch(db,key)
        if s["revision"]!=data.revision:
            raise HTTPException(409,"Workspace changed. Refresh to see the current question.")
        try:
            if data.kind in ("simulate","answer"):
                session.answer(s,data.question,data.value,data.kind=="simulate")
                if s["phase"]=="REPAIRING" and s["mode"]=="free":
                    try:
                        provider.explain(s)
                    except ValueError:
                        s["provider"] += " · curated repair"
            elif data.kind=="repair":
                session.repair(s,data.value)
            else:
                session.stop(s)
        except ValueError as err:
            raise HTTPException(422,str(err)) from err
        s["revision"]+=1
        db.execute("UPDATE sessions SET state=? WHERE owner=?",(json.dumps(s),key))
    return session.view(s)


@app.delete("/api/session")
def delete(x_session:str=Header(default="")):
    with database() as db:
        db.execute("DELETE FROM sessions WHERE owner=?",(owner(x_session),))
    return {"deleted":True}


if (ROOT/"frontend/dist").is_dir():
    app.mount("/",StaticFiles(directory=ROOT/"frontend/dist",html=True),name="workspace")
