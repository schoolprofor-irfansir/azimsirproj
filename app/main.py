from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from app.routers import login, classes, students
from app.routers import teacher, subjects, teacher_dash
from app.routers import worksheets, admin_dash, student_dashboard
from app.routers import chapters, show_chapters, parent
from app.routers import assignments, notices, permissionslip, notifications
from app.routers import canteen, canteen_ops, wallet
from app.database import Base, engine

#creates all missing tables from the db before starting the application
Base.metadata.create_all(bind=engine)

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent.parent

#mounting css files, all css files are mapped.

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "frontend"),
    name="static"
)

#mounting the uploads directory, any uploads will find this diretory.

app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

@app.get("/health")
async def health_check():
    return {
        "status":"healthy"
    }

#junction for all routers/pages inclusion.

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
app.include_router(assignments.router)
app.include_router(notices.router)
app.include_router(permissionslip.router)
app.include_router(notifications.router)
app.include_router(canteen.router)
app.include_router(canteen_ops.router)
app.include_router(wallet.router)

@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "frontend" / "index.html")

