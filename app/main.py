"""
Task Tracker API - Main Application
A simple REST API for managing tasks
"""
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Query
from sqlmodel import Session, select

from app.models import Task, TaskCreate, TaskUpdate, TaskResponse
from app.database import create_db_and_tables, get_session


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup: Create database tables
    create_db_and_tables()
    yield
    # Shutdown: Nothing to clean up


app = FastAPI(
    title="Task Tracker API",
    description="A simple REST API for managing tasks - Learning Docker & Deployment",
    version="1.0.0",
    lifespan=lifespan
)


# ==================== HEALTH CHECK ====================

@app.get("/", tags=["Health"])
def root():
    """Root endpoint - API health check"""
    return {
        "status": "healthy",
        "message": "Task Tracker API is running!",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint for container orchestration"""
    return {"status": "healthy"}


# ==================== TASK CRUD OPERATIONS ====================

@app.post("/tasks", response_model=TaskResponse, status_code=201, tags=["Tasks"])
def create_task(task: TaskCreate, session: Session = Depends(get_session)):
    """Create a new task"""
    db_task = Task.model_validate(task)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.get("/tasks", response_model=list[TaskResponse], tags=["Tasks"])
def get_tasks(
    session: Session = Depends(get_session),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    skip: int = Query(0, ge=0, description="Number of tasks to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of tasks to return")
):
    """Get all tasks with optional filtering"""
    query = select(Task)

    if completed is not None:
        query = query.where(Task.completed == completed)

    query = query.offset(skip).limit(limit)
    tasks = session.exec(query).all()
    return tasks


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
def get_task(task_id: int, session: Session = Depends(get_session)):
    """Get a specific task by ID"""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    session: Session = Depends(get_session)
):
    """Update an existing task"""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Update only provided fields
    update_data = task_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)

    task.updated_at = datetime.utcnow()
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=204, tags=["Tasks"])
def delete_task(task_id: int, session: Session = Depends(get_session)):
    """Delete a task"""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    session.delete(task)
    session.commit()
    return None


# ==================== TASK STATISTICS ====================

@app.get("/tasks/stats/summary", tags=["Statistics"])
def get_task_stats(session: Session = Depends(get_session)):
    """Get task statistics"""
    all_tasks = session.exec(select(Task)).all()

    total = len(all_tasks)
    completed = sum(1 for t in all_tasks if t.completed)
    pending = total - completed

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "completion_rate": round(completed / total * 100, 2) if total > 0 else 0
    }
