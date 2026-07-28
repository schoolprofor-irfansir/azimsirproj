from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from app.routers import login, classes, students
from app.routers import teacher, subjects, teacher_dash
from app.routers import chapters
from app import models
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent.parent

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "frontend"),
    name="static"
)

app.include_router(login.router)
app.include_router(classes.router)
app.include_router(students.router)
app.include_router(teacher.router)
app.include_router(subjects.router)
app.include_router(teacher_dash.router)
app.include_router(chapters.router)

@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "frontend" / "index.html")