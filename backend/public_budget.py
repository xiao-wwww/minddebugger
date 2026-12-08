"""Durable admission control for anonymous live calls. CLI is operator-only."""

import argparse
import hashlib
import json
import os
import sqlite3
import time
from contextlib import closing, contextmanager
from pathlib import Path


# Conservative microdollar reservations per token for standard short context.
INPUT_RATE = 12
OUTPUT_RATE = 60
OUTPUT_MAX = 850
MAX_PUBLIC_CENTS = 300


class RateLimited(ValueError):
    """A visitor, shared network or request window reached its limit."""


def path():
    return Path(os.environ["PUBLIC_AI_LEDGER"]).resolve()


def connect():
    return sqlite3.connect(path().as_uri() + "?mode=rw", uri=True, timeout=3)


@contextmanager
def transaction(write=False):
    url = os.getenv("PUBLIC_LEDGER_DATABASE_URL")
    if url:
        import psycopg

        try:
            with psycopg.connect(
                url, connect_timeout=3, options="-c statement_timeout=4000"
            ) as db:
                yield lambda sql, args=(): db.execute(sql.replace("?", "%s"), args)
        except psycopg.Error:
            raise ValueError("Live budget storage is unavailable.") from None
    else:
        try:
            with closing(connect()) as db, db:
                if write:
                    db.execute("BEGIN IMMEDIATE")
                yield db.execute
        except (KeyError, sqlite3.Error, OSError):
            raise ValueError("Live budget storage is unavailable.") from None


def initialize(cents, tokens, requests):
    if not 0 < cents <= MAX_PUBLIC_CENTS or tokens <= 0 or requests <= 0:
        raise ValueError("The anonymous allocation must be positive and at most USD 3.")
    # Exclusive creation prevents accidentally resetting outstanding charges.
    if not os.getenv("PUBLIC_LEDGER_DATABASE_URL"):
        with path().open("xb"):
            pass
    with transaction(write=True) as execute:
        execute(
            "CREATE TABLE budget (money INTEGER, tokens INTEGER, requests INTEGER, enabled INTEGER)"
        )
        execute(
            "INSERT INTO budget VALUES (?,?,?,1)", (cents * 10000, tokens, requests)
        )
        execute(
            "CREATE TABLE reservations (session TEXT, at DOUBLE PRECISION, tokens INTEGER, microdollars INTEGER)"
        )


def stop():
    with transaction(write=True) as execute:
        execute("UPDATE budget SET enabled=0")


def available():
    try:
        with transaction() as execute:
            row = execute("SELECT money,tokens,requests,enabled FROM budget").fetchone()
            return bool(
                row
                and row[3]
                and OUTPUT_MAX * OUTPUT_RATE < row[0] <= MAX_PUBLIC_CENTS * 10000
                and row[1] > OUTPUT_MAX
                and row[2] > 0
            )
    except ValueError:
        return False


def audit():
    """Read a consistent snapshot, including empty ledgers, without taking reservations."""
    with transaction() as execute:
        rows = execute(
            "SELECT b.money,b.tokens,b.requests,b.enabled,r.session,r.at,r.tokens,r.microdollars "
            "FROM budget AS b LEFT JOIN reservations AS r ON 1=1 "
            "ORDER BY r.at,r.session,r.tokens,r.microdollars"
        ).fetchall()
    if not rows:
        raise ValueError("Missing budget allocation.")
    money, tokens, requests, enabled = rows[0][:4]
    entries = [row[4:] for row in rows if row[4] is not None]
    digest = hashlib.sha256(
        json.dumps(entries, separators=(",", ":")).encode()
    ).hexdigest()
    return {
        "storage": "postgresql"
        if os.getenv("PUBLIC_LEDGER_DATABASE_URL")
        else "sqlite",
        "remaining_microdollars": money,
        "remaining_tokens": tokens,
        "remaining_calls": requests,
        "reserved_microdollars": sum(e[3] for e in entries),
        "reserved_tokens": sum(e[2] for e in entries),
        "reservations": len(entries),
        "enabled": bool(enabled),
        "history_sha256": digest,
    }


def reserve(session_id, input_bytes, *, audience=None):
    # The request is ASCII-serialized including the entire output schema.
    # Charge an upper bound of one input token per byte plus framing overhead.
    if not session_id or not 0 < input_bytes <= 16000:
        raise ValueError("Live request exceeds input limits.")
    input_max = input_bytes + 2048
    tokens = input_max + OUTPUT_MAX
    money = input_max * INPUT_RATE + OUTPUT_MAX * OUTPUT_RATE
    if audience:
        network, visitor = audience
        session_id = f"{network}.{visitor}.{session_id}"
    with transaction(write=True) as execute:
        lock = " FOR UPDATE" if os.getenv("PUBLIC_LEDGER_DATABASE_URL") else ""
        balance = execute(
            "SELECT money,tokens,requests,enabled FROM budget" + lock
        ).fetchone()
        if (
            not balance
            or not balance[3]
            or balance[0] < money
            or balance[0] > MAX_PUBLIC_CENTS * 10000
            or balance[1] < tokens
            or balance[2] < 1
        ):
            raise ValueError("Live quota is unavailable.")
        at = time.time()
        calls, recent, used = execute(
            "SELECT count(CASE WHEN session=? THEN 1 END),count(CASE WHEN at>? THEN 1 END),coalesce(sum(microdollars),0) FROM reservations",
            (session_id, at - 60),
        ).fetchone()
        if used + money > MAX_PUBLIC_CENTS * 10000:
            raise ValueError("Live quota is unavailable.")
        if calls >= min(
            3, int(os.getenv("SESSION_REQUEST_LIMIT", "3"))
        ) or recent >= int(os.getenv("LIVE_CALLS_PER_MINUTE", "10")):
            raise RateLimited("Live request limit reached.")
        if audience:
            # Prefixes are server-created hex digests. Historical session IDs
            # still count towards all global checks and are never rewritten.
            for prefix, max_calls, max_money, max_tokens in (
                (f"%.{visitor}.", 4, 600_000, 40_000),
                (f"{network}.", 12, 1_500_000, 100_000),
            ):
                total, cost, volume = execute(
                    "SELECT count(*),coalesce(sum(microdollars),0),coalesce(sum(tokens),0) "
                    "FROM reservations WHERE session LIKE ?", (prefix + "%",)
                ).fetchone()
                if total >= max_calls or cost + money > max_money or volume + tokens > max_tokens:
                    raise RateLimited("Visitor allocation reached. Guided diagnosis is available.")
        execute(
            "INSERT INTO reservations VALUES(?,?,?,?)",
            (session_id, at, tokens, money),
        )
        execute(
            "UPDATE budget SET money=money-?,tokens=tokens-?,requests=requests-1",
            (money, tokens),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    arm = commands.add_parser("initialize")
    for name in ("cents", "tokens", "requests"):
        arm.add_argument("--" + name, type=int, required=True)
    commands.add_parser("stop")
    commands.add_parser("audit")
    args = parser.parse_args()
    if args.command == "audit":
        print(json.dumps(audit(), sort_keys=True))
    elif args.command == "stop":
        stop()
    else:
        initialize(args.cents, args.tokens, args.requests)
