# Ясно

Ясно — приложение для изучения иностранных языков. Проект состоит из backend API на FastAPI и frontend на Vue 3. Frontend использует API для регистрации и входа, профиля, каталога курсов и уроков, а также словаря пользователя и отметок повторения.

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
observability/
  prometheus/        конфигурация сбора метрик backend
  loki/              конфигурация хранилища логов
  promtail/          конфигурация сбора логов Docker-контейнеров
  grafana/           datasources и готовый дашборд (provisioning)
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
SECRET_KEY=длинный_случайный_секрет
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Секрет для JWT можно сгенерировать командой `python -c "import secrets; print(secrets.token_hex(32))"`.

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
Административная панель SQLAdmin находится по адресу `http://127.0.0.1:8000/admin`.

Войти в панель могут только активные пользователи с ролью `ADMIN`; логин — email и пароль пользователя. Для первого администратора после регистрации пользователя назначь роль в PostgreSQL:

```sql
UPDATE users SET role = 'ADMIN' WHERE email = 'admin@example.com';
```

В панели доступны пользователи, записи на курсы, курсы, уроки и задания. Поле `password_hash` скрыто, создание пользователей через панель отключено.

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

Для локального запуска через Vite укажи адрес backend в `frontend/.env.local`:

```env
VITE_API_URL=http://localhost:8000
VITE_GOOGLE_CLIENT_ID=your-google-oauth-client-id.apps.googleusercontent.com
```

При запуске через Docker Compose миграции базы применяются автоматически перед запуском API. Адрес API задаётся корневой переменной `VITE_API_URL` (по умолчанию `http://localhost:8000`). Для авторизации API сохраняет access token в браузере и передаёт его в заголовке `Authorization: Bearer ...`.

## Мониторинг: Prometheus, Loki, Grafana

В `docker-compose.yml` добавлен стек наблюдаемости. Он поднимается вместе с остальными сервисами:

```powershell
docker compose up -d --build
```

| Сервис | Адрес | Назначение |
|---|---|---|
| Grafana | `http://localhost:3000` | дашборды и просмотр логов |
| Prometheus | `http://localhost:9090` | метрики, список целей (`/targets`) |
| Loki | `http://localhost:3100` | API хранилища логов |
| Promtail | — | читает логи Docker-контейнеров и отправляет их в Loki |
| Backend `/metrics` | `http://localhost:8000/metrics` | метрики в формате Prometheus |

Логин Grafana по умолчанию — `admin` / `admin`; значения задаются переменными `GRAFANA_ADMIN_USER` и `GRAFANA_ADMIN_PASSWORD` в корневом `.env`.

### Как это устроено

1. Backend инструментирован библиотекой `prometheus-fastapi-instrumentator`: на `/metrics` публикуются счётчики и гистограммы HTTP-запросов (`http_requests_total`, `http_request_duration_seconds`, `http_requests_inprogress`).
2. Prometheus каждые 15 секунд опрашивает `backend:8000/metrics` (см. `observability/prometheus/prometheus.yml`).
3. Promtail через Docker API находит контейнеры проекта, читает их stdout/stderr и отправляет строки в Loki с метками `service`, `container`, `project`, `stream`.
4. Grafana при старте автоматически подключает datasources Prometheus и Loki и загружает дашборд **Jasno — API & Logs** (папка `Jasno`).

### Что посмотреть в Grafana

Открой `Dashboards → Jasno → Jasno — API & Logs`:

- RPS, доля ответов 5xx, p95 задержки и число запросов в обработке;
- график запросов по маршрутам и перцентили задержки (p50/p95/p99);
- объём логов по сервисам и живой поток логов backend.

Полезные запросы в разделе **Explore**:

- метрики: `sum by (handler) (rate(http_requests_total[5m]))`;
- логи: `{service="backend"}` — все логи API; `{service="backend"} |= "ERROR"` — только ошибки.

Чтобы сгенерировать данные, достаточно открыть приложение или выполнить запрос к API, например `curl http://localhost:8000/courses`.

> Promtail объявлен Grafana устаревшим (end of life) — для новых проектов вместо него используют Grafana Alloy. Здесь Promtail оставлен как самый простой способ увидеть, как логи попадают в Loki.

### Ошибки плагинов в логах Grafana

Grafana 12+ при старте докачивает набор плагинов с `grafana.com`. Если сети до каталога плагинов нет или она медленная, в логах появляются сообщения вида `Failed to get plugin info ... context deadline exceeded`. Для Prometheus и Loki эти плагины не нужны (это core-плагины), поэтому в compose предустановка отключена: `GF_PLUGINS_PREINSTALL_DISABLED=true`, а также отключены проверки обновлений. Сообщения `provisioning.plugins ... no such file or directory` безвредны — для них добавлены пустые каталоги `provisioning/plugins` и `provisioning/alerting`.

## Доступные API-маршруты

| Метод | Путь | Назначение |
|---|---|---|
| `POST` | `/auth/register` | Зарегистрировать пользователя |
| `POST` | `/auth/login` | Войти и получить JWT access token |
| `POST` | `/auth/logout` | Отозвать текущий JWT access token |
| `GET` | `/users/me` | Получить свой профиль (Bearer token) |
| `PATCH` | `/users/me` | Обновить свой профиль (Bearer token) |
| `DELETE` | `/users/me` | Удалить свой профиль (Bearer token) |
| `GET` | `/courses?offset=0&limit=20` | Получить курсы начиная с позиции `offset` |
| `GET` | `/courses/me` | Получить свои курсы (Bearer token) |
| `POST` | `/courses/{course_id}/enroll` | Добавить опубликованный курс в свой план (Bearer token) |
| `DELETE` | `/courses/{course_id}/enroll` | Убрать курс из своего плана (Bearer token) |
| `GET` | `/courses/{course_id}` | Получить курс |
| `POST` | `/courses` | Создать курс (Bearer token) |
| `PATCH` | `/courses/{course_id}` | Изменить курс (Bearer token) |
| `DELETE` | `/courses/{course_id}` | Удалить курс (Bearer token) |
| `GET` | `/lessons?offset=0&limit=20` | Получить уроки начиная с позиции `offset` |
| `GET` | `/lessons/{lesson_id}` | Получить урок |
| `GET` | `/lessons/progress/me` | Получить прогресс по своим урокам (Bearer token) |
| `POST` | `/lessons/{lesson_id}/progress/start` | Начать урок (Bearer token) |
| `POST` | `/lessons/{lesson_id}/progress/complete` | Завершить урок (Bearer token) |
| `POST` | `/lessons` | Создать урок (Bearer token) |
| `PATCH` | `/lessons/{lesson_id}` | Изменить урок (Bearer token) |
| `DELETE` | `/lessons/{lesson_id}` | Удалить урок (Bearer token) |
| `GET` | `/tasks/{task_id}` | Получить задание |
| `GET` | `/lessons/{lesson_id}/tasks?offset=0&limit=20` | Получить задания начиная с позиции `offset` |
| `POST` | `/tasks/{task_id}/attempts` | Отправить ответ на задание (Bearer token) |
| `GET` | `/tasks/{task_id}/attempts/me` | Получить свои ответы (Bearer token) |
| `POST` | `/lessons/{lesson_id}/tasks` | Создать задание в уроке (Bearer token) |
| `PATCH` | `/tasks/{task_id}` | Изменить задание (Bearer token) |
| `DELETE` | `/tasks/{task_id}` | Удалить задание (Bearer token) |
| `GET` | `/words/me` | Получить свой словарь (Bearer token) |
| `POST` | `/words/{word_id}/save` | Сохранить слово (Bearer token) |
| `POST` | `/words/{word_id}/answer` | Отправить результат повторения (Bearer token) |

Для защищённых маршрутов передавай заголовок `Authorization: Bearer <access_token>`. Logout отзывает текущий access token; после выхода клиенту следует удалить его. Refresh-токенов пока нет.

Для заданий frontend ожидает `content.options` для вариантов ответа. Значение ответа берётся из `value`, затем `id` или `text`; ключ поля можно задать через `content.answer_key` (по умолчанию `answer`). Для текстового ответа используется тот же ключ. Например, `content: {"options": [{"label": "cat", "value": "cat"}], "answer_key": "answer"}` сочетается с `correct_answer: {"answer": "cat"}`. Backend сравнивает присланный объект ответа с `correct_answer` целиком.

### Вход через Google

1. Создай OAuth Client ID типа **Web application** в Google Cloud Console и добавь адрес сайта в Authorized JavaScript origins (для локального compose — `http://localhost:8080`; для Vite — `http://localhost:5173`).
2. Укажи Client ID в корневом `.env`: `GOOGLE_CLIENT_ID=...`. Он используется backend для проверки ID token и передаётся frontend при сборке.
3. Пересобери и запусти приложение: `docker compose up --build`.

Для разработки через Vite задай такой же `VITE_GOOGLE_CLIENT_ID` и `VITE_API_URL=http://localhost:8000` в `frontend/.env.local`. Google выдаёт проверенный ID token; backend проверяет подпись и аудиторию, создаёт аккаунт при первом входе и возвращает API JWT.

Для хранения отзывов токенов после добавления logout примени миграции: `uv run alembic upgrade head` из папки `backend`.

## Статус

- Реализованы базовые модели, схемы, сервисы и CRUD-маршруты пользователей, курсов и уроков.
- Для заданий подготовлены модель, схемы, сервис и CRUD-маршруты.
- Регистрация и вход используют хеширование паролей Argon2 и JWT access tokens.
- Backend поддерживает прогресс уроков, ответы на задания и интервальное повторение слов.
- Frontend регистрирует и авторизует пользователя через API, загружает профиль, курсы пользователя, уроки, задания, словарь и прогресс; слова можно добавить из каталога или страницы урока, ответы на задания и слова сохраняются через API.
- Уровень берётся из выбранного курса, а показатели кабинета рассчитываются по фактическим попыткам и прогрессу уроков. Backend пока не хранит отдельные оценки по языковым навыкам и серию занятий.
