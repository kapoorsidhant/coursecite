from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app import ask, upload
from app import ask, feedback, upload

app = FastAPI(title="CourseCite")

app.include_router(upload.router)
app.include_router(ask.router)
app.include_router(feedback.router)

# Files in the static folder are served at /static/...
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
def ask_page():
    return FileResponse("static/ask.html")
@app.get("/staff", include_in_schema=False)
def upload_page():
    return FileResponse("static/upload.html")

