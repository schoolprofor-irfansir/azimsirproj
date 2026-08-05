from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from app.routers import login, classes, students
from app.routers import teacher, subjects, teacher_dash
from app.routers import worksheets, admin_dash, student_dashboard
from app.routers import chapters, show_chapters, parent
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent.parent

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "frontend"),
    name="static"
)

app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

app.include_router(login.router)
app.include_router(classes.router)
app.include_router(students.router)
app.include_router(teacher.router)
app.include_router(subjects.router)
app.include_router(teacher_dash.router)
app.include_router(chapters.router)
app.include_router(show_chapters.router)
app.include_router(worksheets.router)
app.include_router(admin_dash.router)
app.include_router(student_dashboard.router)
app.include_router(parent.router)

@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "frontend" / "index.html")

