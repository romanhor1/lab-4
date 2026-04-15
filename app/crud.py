from sqlalchemy.orm import Session

from . import models, schemas


def seed_tasks(db: Session) -> None:
    if db.query(models.Task).count() > 0:
        return

    tasks = [
        models.Task(
            title="Подключить SQLAlchemy",
            description="Настроить подключение SQLite через ORM и проверить создание таблицы.",
            priority="high",
            completed=True,
        ),
        models.Task(
            title="Сделать HTML-интерфейс",
            description="Добавить web-страницы для просмотра, создания и редактирования задач.",
            priority="medium",
            completed=False,
        ),
        models.Task(
            title="Подготовить отчёт",
            description="Сделать отчёт со скриншотами выполненных HTTP-запросов и описанием проекта.",
            priority="high",
            completed=False,
        ),
    ]
    db.add_all(tasks)
    db.commit()


def get_tasks(db: Session, completed: bool | None = None):
    query = db.query(models.Task)
    if completed is not None:
        query = query.filter(models.Task.completed == completed)
    return query.order_by(models.Task.id).all()


def get_task(db: Session, task_id: int):
    return db.query(models.Task).filter(models.Task.id == task_id).first()


def create_task(db: Session, task: schemas.TaskCreate):
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def update_task(db: Session, task_id: int, task: schemas.TaskUpdate):
    db_task = get_task(db, task_id)
    if not db_task:
        return None

    update_data = task.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_task, field, value)

    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int):
    db_task = get_task(db, task_id)
    if not db_task:
        return None
    db.delete(db_task)
    db.commit()
    return db_task
