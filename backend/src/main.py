from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(course_router)
app.include_router(lesson_router)
app.include_router(task_router)
app.include_router(word_router)
admin = setup_admin(app)


    
