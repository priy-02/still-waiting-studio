"""Still Waiting: customer-support analytics and a local follow-up workbench."""
import csv
import os
import sqlite3
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get("STILL_WAITING_DB", ROOT / "runtime" / "studio.sqlite3"))
AS_OF = "2026-11-29 23:59:59"
TEAMS = ["Billing", "Account access", "Technical support"]
AGENTS = ["Maya Shah", "Ishan Rao", "Leah Thomas"]
SUBJECTS = {
    "Billing": ["Refund missing after cancellation", "Charged twice for one renewal", "Invoice total needs a review"],
    "Account access": ["Password reset link expired", "Sign-in code never arrived", "Locked out after changing phone"],
    "Technical support": ["Export stopped before completion", "Upload stuck in processing", "Changes disappear after refresh"],
}
NAMES = ["Aditi", "Manav", "Sara", "Dev", "Ananya", "Vikram", "Tara", "Neel", "Riya", "Arjun", "Ira", "Kabir"]


def connect():
    db = sqlite3.connect(DB, timeout=12)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='plans'").fetchone():
            return
        for name in ["schema", "analysis", "workbench"]:
            # Individual statements keep schema and seed imports in one transaction.
            sql = (ROOT / "sql" / (name + ".sql")).read_text()
            for statement in sql.split(";"):
                if statement.strip():
                    db.execute(statement)
        for table, cols in [("calendar", 1), ("raw_events", 5)]:
            with (ROOT / "seed" / (table + ".csv")).open(newline="") as source:
                records = csv.reader(source)
                next(records)
                db.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in range(cols))})", records)
        db.execute("INSERT INTO cases SELECT ticket,team FROM ticket_summary")


@asynccontextmanager
async def lifespan(app):
    initialize()
    yield


app = FastAPI(title="Still Waiting Studio", lifespan=lifespan)


def rows(db, sql, params=()):
    return [dict(r) for r in db.execute(sql, params)]


def describe(case):
    number = case["ticket"]
    case["subject"] = SUBJECTS[case["team"]][number % 3]
    case["customer"] = NAMES[number % len(NAMES)]
    return case


@app.get("/api/workspace")
def workspace():
    with closing(connect()) as db:
        db.execute("BEGIN")
        daily = rows(db, "SELECT * FROM backlog ORDER BY day,team")
        queue = rows(db, """SELECT f.*,p.owner,p.note,COALESCE(p.revision,0) revision
                            FROM follow_up f LEFT JOIN plans p USING(ticket)
                            ORDER BY last_customer,ticket""")
        return {"as_of": AS_OF, "teams": TEAMS, "agents": AGENTS, "daily": daily,
                "queue": [describe(r) for r in queue]}


def detail(db, ticket):
    case = db.execute("SELECT * FROM ticket_summary WHERE ticket=?", (ticket,)).fetchone()
    if not case:
        raise HTTPException(404, "Ticket not found")
    plan = db.execute("SELECT * FROM plans WHERE ticket=?", (ticket,)).fetchone()
    return {**describe(dict(case)), "plan": dict(plan) if plan else None,
            "events": rows(db, """SELECT kind,event_time FROM clean_events WHERE ticket=?
                                ORDER BY event_time,source_id""", (ticket,)),
            "activity": rows(db, """SELECT owner,note,saved_at,revision FROM plan_history
                                   WHERE ticket=? ORDER BY revision DESC""", (ticket,))}


@app.get("/api/tickets/{ticket}")
def get_case(ticket: int):
    with closing(connect()) as db:
        db.execute("BEGIN")
        return detail(db, ticket)


class Plan(BaseModel):
    owner: Literal["Maya Shah", "Ishan Rao", "Leah Thomas"]
    note: str = Field(min_length=3, max_length=500)
    revision: int = Field(ge=0)

    @field_validator("note", mode="before")
    @classmethod
    def strip_note(cls, value):
        return value.strip() if isinstance(value, str) else value


@app.put("/api/tickets/{ticket}/plan")
def save_plan(ticket: int, plan: Plan):
    with closing(connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM follow_up WHERE ticket=?", (ticket,)).fetchone():
            raise HTTPException(404, "This ticket is outside the follow-up queue.")
        previous = db.execute("SELECT revision FROM plans WHERE ticket=?", (ticket,)).fetchone()
        if plan.revision != (previous["revision"] if previous else 0):
            raise HTTPException(409, "A newer plan was saved. Reopen the ticket to review it.")
        revision = plan.revision + 1
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        values = (ticket, plan.owner, plan.note, revision, stamp)
        db.execute("""INSERT INTO plans VALUES(?,?,?,?,?) ON CONFLICT(ticket) DO UPDATE SET
                      owner=excluded.owner,note=excluded.note,revision=excluded.revision,
                      saved_at=excluded.saved_at""", values)
        db.execute("INSERT INTO plan_history VALUES(?,?,?,?,?)", values)
        return detail(db, ticket)


app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="dashboard")
