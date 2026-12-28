from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from admin_panel import setup_admin
from authentication.route import auth_router
from core.settings import setting
from courses.route import course_router
from lessons.route import lesson_router
from tasks.route import task_router
from users.route import user_router
from words.route import word_router

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in setting.CORS_ORIGINS.split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(course_router)
app.include_router(lesson_router)
app.include_router(task_router)
app.include_router(word_router)
admin = setup_admin(app)

Instrumentator(
    should_group_status_codes=False,
    should_instrument_requests_inprogress=True,
    inprogress_labels=True,
    excluded_handlers=["/metrics", "/docs", "/docs/oauth2-redirect", "/redoc", "/openapi.json"],
).instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


    
