"""Durable admission control for anonymous live calls. CLI is operator-only."""

import argparse
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path


# Microdollars per token, using the short-context standard list rates rather
# than relying on temporary promotional discounts or cached input.
INPUT_RATE = 12
OUTPUT_RATE = 60
OUTPUT_MAX = 850


def path():
    return Path(os.environ["PUBLIC_AI_LEDGER"]).resolve()


def connect():
    return sqlite3.connect(path().as_uri() + "?mode=rw", uri=True, timeout=3)


def initialize(cents, tokens, requests):
    if not 0 < cents <= 5000 or tokens <= 0 or requests <= 0:
        raise ValueError("Specify a positive authorized allocation up to USD 50.")
    # Exclusive creation prevents accidentally resetting outstanding charges.
    with path().open("xb"):
        pass
    with closing(connect()) as db, db:
        db.execute(
            "CREATE TABLE budget (money INTEGER, tokens INTEGER, requests INTEGER, enabled INTEGER)"
        )
        db.execute(
            "INSERT INTO budget VALUES (?,?,?,1)", (cents * 10000, tokens, requests)
        )
        db.execute(
            "CREATE TABLE reservations (session TEXT, at REAL, tokens INTEGER, microdollars INTEGER)"
        )


def stop():
    with closing(connect()) as db, db:
        db.execute("UPDATE budget SET enabled=0")


def reserve(session_id, input_bytes):
    # The request is ASCII-serialized including the entire output schema.
    # Charge an upper bound of one input token per byte plus framing overhead.
    if not session_id or not 0 < input_bytes <= 16000:
        raise ValueError("Live request exceeds input limits.")
    input_max = input_bytes + 2048
    tokens = input_max + OUTPUT_MAX
    money = input_max * INPUT_RATE + OUTPUT_MAX * OUTPUT_RATE
    try:
        with closing(connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            balance = db.execute(
                "SELECT money,tokens,requests,enabled FROM budget"
            ).fetchone()
            if (
                not balance
                or not balance[3]
                or balance[0] < money
                or balance[1] < tokens
                or balance[2] < 1
            ):
                raise ValueError("Live quota is unavailable.")
            at = time.time()
            calls, recent = db.execute(
                "SELECT count(CASE WHEN session=? THEN 1 END),count(CASE WHEN at>? THEN 1 END) FROM reservations",
                (session_id, at - 60),
            ).fetchone()
            if calls >= min(
                3, int(os.getenv("SESSION_REQUEST_LIMIT", "3"))
            ) or recent >= int(os.getenv("LIVE_CALLS_PER_MINUTE", "10")):
                raise ValueError("Live request limit reached.")
            db.execute(
                "INSERT INTO reservations VALUES(?,?,?,?)",
                (session_id, at, tokens, money),
            )
            db.execute(
                "UPDATE budget SET money=money-?,tokens=tokens-?,requests=requests-1",
                (money, tokens),
            )
    except (KeyError, sqlite3.Error, OSError) as exc:
        raise ValueError("Live budget storage is unavailable.") from exc


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    arm = commands.add_parser("initialize")
    for name in ("cents", "tokens", "requests"):
        arm.add_argument("--" + name, type=int, required=True)
    commands.add_parser("stop")
    args = parser.parse_args()
    if args.command == "stop":
        stop()
    else:
        initialize(args.cents, args.tokens, args.requests)
