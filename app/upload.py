from fastapi import APIRouter, HTTPException, UploadFile
from pydantic import BaseModel

from app.store import PARAGRAPHS

router = APIRouter()

MAX_BYTES = 2 * 1024 * 1024  # 2 MB


class UploadResponse(BaseModel):
    paragraph_count: int
    paragraphs: dict[int, str]


@router.post("/upload")
async def upload(file: UploadFile) -> UploadResponse:
    if not file.filename.lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Only .txt files are supported for now.")

    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=400, detail="The file must be smaller than 2 MB.")

    text = data.decode("utf-8", errors="replace").replace("\r\n", "\n")
    blocks = [block.strip() for block in text.split("\n\n") if block.strip()]
    if not blocks:
        raise HTTPException(status_code=400, detail="The file has no text.")

    PARAGRAPHS.clear()
    for number, block in enumerate(blocks, start=1):
        PARAGRAPHS[number] = " ".join(block.split())

    return UploadResponse(paragraph_count=len(PARAGRAPHS), paragraphs=PARAGRAPHS)