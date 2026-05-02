# routers/education.py
import pdfplumber
import io
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from core.auth import get_current_user
from services.youtube_service import search_videos, get_recommended_videos
from services.ai_service import chat_with_agent, chat_with_document
from models.schemas import (
    ChatRequest, ChatResponse, ChatMode,
    VideoSearchResponse, DocumentQARequest, DocumentQAResponse,
)

router = APIRouter(prefix="/education", tags=["Education"])


@router.get("/videos/search", response_model=VideoSearchResponse)
async def video_search(
    q: str = Query(..., description="Search term e.g. 'reservoir simulation'"),
    max_results: int = Query(10, ge=1, le=20),
    current_user: dict = Depends(get_current_user),
):
    """Search YouTube for petroleum engineering videos."""
    return await search_videos(q, max_results)


@router.get("/videos/recommended", response_model=VideoSearchResponse)
async def recommended_videos(current_user: dict = Depends(get_current_user)):
    """Get AI-curated recommended petroleum engineering videos."""
    return await get_recommended_videos()


@router.post("/chat", response_model=ChatResponse)
async def education_chat(
    body: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """Chat with the AI petroleum engineering tutor."""
    body.mode = ChatMode.education
    return await chat_with_agent(body)


@router.post("/document/qa", response_model=DocumentQAResponse)
async def document_qa(
    question: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """Upload a PDF or text document and ask questions about it."""
    if not file.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")

    content = await file.read()
    extracted = ""

    if file.filename.lower().endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted += text + "\n"
    else:
        extracted = content.decode("utf-8", errors="ignore")

    if not extracted.strip():
        raise HTTPException(status_code=422, detail="Could not extract text from document")

    answer = await chat_with_document(extracted, question, ChatMode.education)

    return DocumentQAResponse(
        answer=answer,
        source_preview=extracted[:300].strip() + "...",
    )
