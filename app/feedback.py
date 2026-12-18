import csv
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field

router = APIRouter()

FEEDBACK_FILE = Path("data/feedback.csv")


class FeedbackRequest(BaseModel):
    question: str = Field(max_length=1000)
    answer: str = Field(max_length=5000)
    helpful: bool


@router.post("/feedback")
def save_feedback(feedback: FeedbackRequest) -> dict:
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)  # create the data folder if needed
    is_new_file = not FEEDBACK_FILE.exists()

    with FEEDBACK_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if is_new_file:
            writer.writerow(["timestamp", "question", "answer", "helpful"])
        writer.writerow([datetime.now(timezone.utc).isoformat(), feedback.question, feedback.answer, feedback.helpful])

    return {"saved": True}

security = HTTPBasic()

def require_staff(credentials: HTTPBasicCredentials = Depends(security)) -> None:
    """Allow the request only if the password matches STAFF_PASSWORD."""
    expected = os.getenv("STAFF_PASSWORD", "")
    if not expected or not secrets.compare_digest(credentials.password.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Wrong password", headers={"WWW-Authenticate": "Basic"})

@router.get("/feedback.csv", dependencies=[Depends(require_staff)], include_in_schema=False)
def download_feedback():
    if not FEEDBACK_FILE.exists():
        raise HTTPException(status_code=404, detail="No feedback has been saved yet.")
    return FileResponse(FEEDBACK_FILE, media_type="text/csv", filename="feedback.csv")