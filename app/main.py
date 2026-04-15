from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, SessionLocal, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        crud.seed_tasks(db)
    yield


app = FastAPI(
    title="Task Manager Lab 4",
    description="Web-приложение на FastAPI с подключением SQLite через SQLAlchemy",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
DbDep = Annotated[Session, Depends(get_db)]


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/web/tasks", status_code=status.HTTP_302_FOUND)


@app.get("/health", tags=["Service"])
def healthcheck() -> dict:
    return {"status": "ok", "database": "connected"}


@app.get("/api/tasks", response_model=list[schemas.Task], tags=["API Tasks"])
def api_get_tasks(db: DbDep, completed: bool | None = Query(default=None, description="Фильтр по статусу")):
    return crud.get_tasks(db, completed)


@app.get("/api/tasks/{task_id}", response_model=schemas.Task, tags=["API Tasks"])
def api_get_task(task_id: int, db: DbDep):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


@app.post("/api/tasks", response_model=schemas.Task, status_code=status.HTTP_201_CREATED, tags=["API Tasks"])
def api_create_task(task: schemas.TaskCreate, db: DbDep):
    return crud.create_task(db, task)


@app.put("/api/tasks/{task_id}", response_model=schemas.Task, tags=["API Tasks"])
def api_update_task(task_id: int, task: schemas.TaskUpdate, db: DbDep):
    updated = crud.update_task(db, task_id, task)
    if not updated:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return updated


@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["API Tasks"])
def api_delete_task(task_id: int, db: DbDep):
    deleted = crud.delete_task(db, task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/web/tasks", response_class=HTMLResponse, tags=["Web"])
def web_task_list(request: Request, db: DbDep):
    tasks = crud.get_tasks(db)
    stats = {
        "all": len(tasks),
        "done": len([task for task in tasks if task.completed]),
        "pending": len([task for task in tasks if not task.completed]),
    }
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "tasks": tasks,
            "stats": stats,
            "page_title": "Список задач",
        },
    )


@app.get("/web/tasks/new", response_class=HTMLResponse, tags=["Web"])
def web_task_new(request: Request):
    return templates.TemplateResponse(
        request,
        "task_form.html",
        {
            "task": None,
            "page_title": "Новая задача",
            "action_url": "/web/tasks",
            "submit_label": "Создать задачу",
        },
    )


@app.post("/web/tasks", tags=["Web"])
def web_task_create(
    db: DbDep,
    title: str = Form(...),
    description: str = Form(...),
    priority: str = Form(...),
    completed: bool = Form(False),
):
    task = schemas.TaskCreate(
        title=title,
        description=description,
        priority=priority,
        completed=completed,
    )
    crud.create_task(db, task)
    return RedirectResponse(url="/web/tasks", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/web/tasks/{task_id}/edit", response_class=HTMLResponse, tags=["Web"])
def web_task_edit(task_id: int, request: Request, db: DbDep):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return templates.TemplateResponse(
        request,
        "task_form.html",
        {
            "task": task,
            "page_title": f"Редактирование задачи #{task.id}",
            "action_url": f"/web/tasks/{task.id}/update",
            "submit_label": "Сохранить изменения",
        },
    )


@app.post("/web/tasks/{task_id}/update", tags=["Web"])
def web_task_update(
    task_id: int,
    db: DbDep,
    title: str = Form(...),
    description: str = Form(...),
    priority: str = Form(...),
    completed: bool = Form(False),
):
    updated = crud.update_task(
        db,
        task_id,
        schemas.TaskUpdate(
            title=title,
            description=description,
            priority=priority,
            completed=completed,
        ),
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return RedirectResponse(url="/web/tasks", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/web/tasks/{task_id}/delete", tags=["Web"])
def web_task_delete(task_id: int, db: DbDep):
    deleted = crud.delete_task(db, task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return RedirectResponse(url="/web/tasks", status_code=status.HTTP_303_SEE_OTHER)
