from fastapi import FastAPI

from app import ask, upload

app = FastAPI(title="CourseCite")

app.include_router(upload.router)
app.include_router(ask.router)