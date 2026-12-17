from fastapi import APIRouter, HTTPException, UploadFile
from pydantic import BaseModel

from app.documents import DocumentError, extract_text, split_paragraphs
from app.store import PARAGRAPHS

from app.store import PARAGRAPHS, SUGGESTED_QUESTIONS
from app.suggest import generate_questions

router = APIRouter()


class UploadResponse(BaseModel):
    paragraph_count: int
    paragraphs: dict[int, str]


@router.post("/upload")
async def upload(file: UploadFile) -> UploadResponse:
    data = await file.read()
    try:
        text = extract_text(file.filename or "", data)
    except DocumentError as error:
        raise HTTPException(status_code=400, detail=str(error))

    PARAGRAPHS.clear()
    PARAGRAPHS.update(split_paragraphs(text))
    SUGGESTED_QUESTIONS.clear()
    SUGGESTED_QUESTIONS.extend(generate_questions())
    return UploadResponse(paragraph_count=len(PARAGRAPHS), paragraphs=PARAGRAPHS)

class DocumentResponse(BaseModel):
    paragraph_count: int
    paragraphs: dict[int, str]
    suggested_questions: list[str]


@router.get("/document")
def get_document() -> DocumentResponse:
    return DocumentResponse(
        paragraph_count=len(PARAGRAPHS),
        paragraphs=PARAGRAPHS,
        suggested_questions=SUGGESTED_QUESTIONS,
    )