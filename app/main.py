import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

DATABASE_PATH = os.getenv("DATABASE_PATH", "data/tasks.db")
REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "HTTP request latency", ["method", "endpoint"])

class TaskInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    completed: bool = False

def connect():
    path = Path(DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

def serialize(row):
    item = dict(row)
    item["completed"] = bool(item["completed"])
    return item

@contextmanager
def database():
    db = connect()
    try:
        yield db
        db.commit()
    finally:
        db.close()

initialize_database()
app = FastAPI(
    title="DevOps Task Manager API",
    description="A containerized task API with CI/CD and infrastructure monitoring.",
    version="2.0.0",
)

@app.middleware("http")
async def observe_requests(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)
    started = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - started
    endpoint = request.url.path
    LATENCY.labels(request.method, endpoint).observe(elapsed)
    REQUESTS.labels(request.method, endpoint, str(response.status_code)).inc()
    return response

@app.get("/")
def home():
    return {"message": "Welcome to DevOps Task Manager API", "docs": "/docs"}

@app.get("/health")
def health():
    try:
        with database() as db:
            db.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except sqlite3.Error as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc

@app.get("/ready")
def readiness():
    return health()

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/tasks", status_code=201)
def create_task(task: TaskInput):
    with database() as db:
        cursor = db.execute(
            "INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
            (task.title, task.description, int(task.completed)),
        )
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return serialize(row)

@app.get("/tasks")
def list_tasks():
    with database() as db:
        rows = db.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    return [serialize(row) for row in rows]

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    with database() as db:
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return serialize(row)

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskInput):
    with database() as db:
        cursor = db.execute(
            """UPDATE tasks SET title=?, description=?, completed=?,
               updated_at=CURRENT_TIMESTAMP WHERE id=?""",
            (task.title, task.description, int(task.completed), task_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
        row = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    return serialize(row)

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    with database() as db:
        cursor = db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)
