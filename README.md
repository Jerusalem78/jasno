# Ясно

Ясно — приложение для изучения иностранных языков. Проект состоит из backend API на FastAPI и frontend на Vue 3. Сейчас backend содержит базовые операции для пользователей, курсов и уроков; интерфейс frontend пока использует демонстрационные данные.

## Структура проекта

```text
backend/
  migrations/       миграции Alembic
  src/
    core/            настройки, база данных, общие репозитории и исключения
    users/           модель, схемы, сервис и API пользователей
    courses/         модель, схемы, репозиторий, сервис и API курсов
    lessons/         модель, схемы, репозиторий, сервис и API уроков
    tasks/           модель и схемы заданий
frontend/
  src/               приложение Vue и страницы интерфейса
```

Связи контента: `courses → lessons → tasks`. В базе также предусмотрена таблица связи `user_courses` для выбора пользователем нескольких курсов.

## Требования

- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL
- Node.js и npm

## Настройка backend

В корне проекта создай `.env` с параметрами подключения к PostgreSQL:

```env
DATABASE_NAME=имя_базы
DATABASE_USERNAME=имя_пользователя
DATABASE_PASSWORD=пароль
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

Установи зависимости и примени доступные миграции:

```powershell
cd backend
uv sync
uv run alembic upgrade head
```

Запусти API:

```powershell
uv run uvicorn main:app --app-dir src --reload
```

После запуска документация API доступна по адресу `http://127.0.0.1:8000/docs`.

### Новые модели и миграции

Модели уроков и заданий уже описаны в коде, но для них ещё нужна миграция базы данных. После изменения моделей создай и примени миграцию из папки `backend`:

```powershell
uv run alembic revision --autogenerate -m "add lessons and tasks"
uv run alembic upgrade head
```

Перед применением проверь сгенерированный файл миграции, особенно изменения PostgreSQL ENUM-типов.

## Запуск frontend

В отдельном терминале из корня проекта:

```powershell
cd frontend
npm ci
npm run dev
```

Vite выведет локальный адрес приложения в терминал.

## Доступные API-маршруты

| Метод | Путь | Назначение |
|---|---|---|
| `GET` | `/users/me?user={id}` | Получить профиль пользователя |
| `PATCH` | `/users/me?user={id}` | Обновить профиль |
| `DELETE` | `/users/me?user={id}` | Удалить профиль |
| `GET` | `/courses` | Получить список курсов |
| `GET` | `/courses/{course_id}` | Получить курс |
| `POST` | `/courses?user_id={id}` | Создать курс от имени пользователя |
| `PATCH` | `/courses/{course_id}?user_id={id}` | Изменить курс |
| `DELETE` | `/courses/{course_id}?user_id={id}` | Удалить курс |
| `GET` | `/lessons` | Получить список уроков |
| `GET` | `/lessons/{lesson_id}` | Получить урок |
| `POST` | `/lessons` | Создать урок |
| `PATCH` | `/lessons/{lesson_id}` | Изменить урок |
| `DELETE` | `/lessons/{lesson_id}` | Удалить урок |
| `GET` | `/tasks/{task_id}` | Получить задание |
| `GET` | `/lessons/{lesson_id}/tasks` | Получить задания урока |
| `POST` | `/lessons/{lesson_id}/tasks` | Создать задание в уроке |
| `PATCH` | `/tasks/{task_id}?user_id={id}` | Изменить задание (требуется роль администратора) |
| `DELETE` | `/tasks/{task_id}` | Удалить задание |

Авторизация пока не подключена: ID пользователя передаётся параметром запроса в тех маршрутах, где он используется. Поэтому такой ID пока не подтверждает личность пользователя.

## Статус

- Реализованы базовые модели, схемы, сервисы и CRUD-маршруты пользователей, курсов и уроков.
- Для заданий подготовлены модель, схемы и CRUD-маршруты.
- Прогресс обучения и повторение слов пока не реализованы.
- Frontend отображает интерфейс с демонстрационными данными и пока не подключён к backend API.
