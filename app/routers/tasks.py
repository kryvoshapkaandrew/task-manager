from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.database import get_db
from app.models import Task, User, TaskStatus, TaskPriority
from app.schemas import TaskCreate, TaskUpdate, TaskResponse
from app.auth import decode_token
from datetime import datetime, timezone

router = APIRouter(prefix="/tasks", tags=["tasks"])
templates = Jinja2Templates(directory="templates")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# ── PAGES ─────────────────────────────────────────────
@router.get("", response_class=HTMLResponse)
def dashboard(
    request: Request,
    priority: Optional[str] = None,
    db: Session = Depends(get_db)
):
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/auth/login", status_code=302)

    query = db.query(Task).filter(Task.user_id == user.id)
    if priority:
        query = query.filter(Task.priority == priority)

    tasks = query.order_by(Task.created_at.desc()).all()

    todo = [t for t in tasks if t.status == TaskStatus.todo]
    in_progress = [t for t in tasks if t.status == TaskStatus.in_progress]
    done = [t for t in tasks if t.status == TaskStatus.done]

    return templates.TemplateResponse(request, "dashboard.html", {
        "user": user,
        "todo": todo,
        "in_progress": in_progress,
        "done": done,
        "selected_priority": priority,
        "now": datetime.now(timezone.utc),
    })

# ── CREATE ────────────────────────────────────────────
@router.post("/create")
def create_task(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("medium"),
    deadline: str = Form(""),
    db: Session = Depends(get_db)
):
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/auth/login", status_code=302)

    deadline_dt = None
    if deadline:
        try:
            deadline_dt = datetime.fromisoformat(deadline)
        except ValueError:
            pass

    task = Task(
        user_id=user.id,
        title=title,
        description=description or None,
        priority=priority,
        deadline=deadline_dt,
    )
    db.add(task)
    db.commit()
    return RedirectResponse(url="/tasks", status_code=302)


# ── UPDATE STATUS ─────────────────────────────────────
@router.post("/{task_id}/status")
def update_status(
    task_id: UUID,
    request: Request,
    status: str = Form(...),
    db: Session = Depends(get_db)
):
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/auth/login", status_code=302)

    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user.id).first()
    if task:
        task.status = status
        db.commit()
    return RedirectResponse(url="/tasks", status_code=302)


# ── UPDATE TASK ───────────────────────────────────────
@router.post("/{task_id}/edit")
def edit_task(
    task_id: UUID,
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("medium"),
    status: str = Form("todo"),
    deadline: str = Form(""),
    db: Session = Depends(get_db)
):
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/auth/login", status_code=302)

    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user.id).first()
    if task:
        task.title = title
        task.description = description or None
        task.priority = priority
        task.status = status
        if deadline:
            try:
                task.deadline = datetime.fromisoformat(deadline)
            except ValueError:
                pass
        db.commit()
    return RedirectResponse(url="/tasks", status_code=302)


# ── DELETE ────────────────────────────────────────────
@router.post("/{task_id}/delete")
def delete_task(
    task_id: UUID,
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        user = get_current_user(request, db)
    except HTTPException:
        return RedirectResponse(url="/auth/login", status_code=302)

    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user.id).first()
    if task:
        db.delete(task)
        db.commit()
    return RedirectResponse(url="/tasks", status_code=302)
