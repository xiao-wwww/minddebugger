"""Public, inspectable simulation. Serves only the prevalidated CPython corpus."""

import json
from backend import session

corpus = {
    (q["spec"]["family"], q["spec"]["seed"]): q
    for q in json.load(open("/experiments.json"))
}


def recorded(family, seed):
    return corpus[family, seed]


session.admit = recorded


def dispatch(path, method, body, stored):
    if method == "DELETE":
        return json.dumps({"state": None, "data": {"deleted": True}})
    if path == "session" and method == "POST":
        if body["mode"] != "demo":
            raise ValueError("Only the public demonstration is available here.")
        state = session.create("demo")
        state["provider"] = "Public demo · curated CPython traces"
        data = {"token": state["id"], "workspace": session.view(state)}
    else:
        state = stored
        if not state:
            raise ValueError("No public demo session is active.")
        if method == "POST":
            if body["revision"] != state["revision"]:
                raise ValueError("This question has expired.")
            kind = body["kind"]
            if kind in ("answer", "simulate"):
                session.answer(
                    state, body["question"], body["value"], kind == "simulate"
                )
            elif kind == "repair":
                session.repair(state, body["value"])
            elif kind == "retry":
                session.retry(state)
            elif kind == "stop":
                session.stop(state)
            elif kind == "restart":
                session.restart(state)
            else:
                raise ValueError("Unknown action")
            state["revision"] += 1
        data = session.view(state)
    return json.dumps({"state": state, "data": data})
