

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="DevOps Task Manager API",
    description="A REST API for our end-to-end DevOps project",
    version="1.0.0"
)

# Temporary in-memory storage
tasks = {}
task_id_counter = 1


class Task(BaseModel):
    title: str
    description: str
    completed: bool = False


@app.get("/")
def home():
    return {"message": "Welcome to DevOps Task Manager API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# CREATE
@app.post("/tasks")
def create_task(task: Task):
    global task_id_counter

    task_id = task_id_counter
    tasks[task_id] = task.model_dump()
    task_id_counter += 1

    return {"id": task_id, **tasks[task_id]}


# READ ALL
@app.get("/tasks")
def get_tasks():
    return [
        {"id": task_id, **task}
        for task_id, task in tasks.items()
    ]


# READ ONE
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"id": task_id, **tasks[task_id]}


# UPDATE
@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    tasks[task_id] = task.model_dump()
    return {"id": task_id, **tasks[task_id]}


# DELETE
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    deleted_task = tasks.pop(task_id)

    return {
        "message": "Task deleted successfully",
        "task": deleted_task
    }

