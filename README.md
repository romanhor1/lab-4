# Лабораторная работа №4 — Подключение БД к web-приложению

Готовый учебный проект на **FastAPI**, который продолжает лабораторную работу №3 и добавляет полноценное подключение базы данных через **SQLAlchemy**.

## Что реализовано

- SQLite как база данных проекта
- ORM-модель `Task`
- автоматическое создание таблицы при старте
- начальное заполнение базы тестовыми записями
- JSON API для CRUD-операций:
  - `GET /api/tasks`
  - `GET /api/tasks/{task_id}`
  - `POST /api/tasks`
  - `PUT /api/tasks/{task_id}`
  - `DELETE /api/tasks/{task_id}`
- web-интерфейс:
  - `/web/tasks` — список задач
  - `/web/tasks/new` — форма добавления
  - `/web/tasks/{task_id}/edit` — форма редактирования
- Swagger UI `/docs`
- тесты `pytest`

## Структура проекта

```text
lab4_fastapi_db/
├── app/
│   ├── static/
│   │   └── style.css
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── task_form.html
│   ├── __init__.py
│   ├── crud.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── tests/
│   └── test_app.py
├── .gitignore
├── example_requests.http
├── README.md
├── requirements.txt
└── start.bat
```

## Запуск

### 1. Создать виртуальное окружение

```bash
python -m venv .venv
```

### 2. Активировать

Windows:

```bash
.venv\Scripts\activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Запустить сервер

```bash
uvicorn app.main:app --reload
```

После запуска открой:

- <http://127.0.0.1:8000/web/tasks>
- <http://127.0.0.1:8000/docs>

## Проверка тестов

```bash
pytest -q
```

## Git-команды

```bash
git init
git add .
git commit -m "feat: add lab 4 fastapi app with database"
```

Если репозиторий уже создан на GitHub:

```bash
git remote add origin https://github.com/romanhor1/lab-4.git
git branch -M main
git push -u origin main
```

## Связь лабораторных

Проект продолжает идею лабораторной №3: сущность `tasks`, CRUD и FastAPI сохранены, но архитектура стала ближе к полноценному web-приложению благодаря шаблонам и ORM.
