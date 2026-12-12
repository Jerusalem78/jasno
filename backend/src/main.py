from fastapi import FastAPI
from admin_panel import setup_admin
from authentication.route import auth_router
from users.route import user_router
from courses.route import course_router
from lessons.route import lesson_router
from tasks.route import task_router
from words.route import word_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(course_router)
app.include_router(lesson_router)
app.include_router(task_router)
app.include_router(word_router)
admin = setup_admin(app)


    
