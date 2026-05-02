# routers/business.py
import pdfplumber
import io
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from core.auth import get_current_user
from core.database import get_db
from services.ai_service import chat_with_agent, chat_with_document
from models.schemas import (
    ChatRequest, ChatResponse, ChatMode,
    CompanyProfile, CompanyResponse,
    DocumentQARequest, DocumentQAResponse,
)

router = APIRouter(prefix="/business", tags=["Business"])


# ── AI Business Advisor ────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def business_chat(
    body: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """Chat with the AI business advisor for the petroleum sector."""
    body.mode = ChatMode.business
    return await chat_with_agent(body)


@router.post("/document/qa", response_model=DocumentQAResponse)
async def business_document_qa(
    question: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """Upload a business document (contract, report, prospectus) and ask questions."""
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

    answer = await chat_with_document(extracted, question, ChatMode.business)

    return DocumentQAResponse(
        answer=answer,
        source_preview=extracted[:300].strip() + "...",
    )


# ── Company Directory ──────────────────────────────────────────────────────

@router.post("/companies", response_model=CompanyResponse, status_code=201)
async def create_company(
    body: CompanyProfile,
    current_user: dict = Depends(get_current_user),
):
    """Register a company profile in the directory."""
    db = get_db()
    result = (
        db.table("companies")
        .insert(
            {
                "user_id": current_user["sub"],
                "company_name": body.company_name,
                "sector": body.sector,
                "country": body.country,
                "description": body.description,
                "contact_email": body.contact_email,
                "website": body.website,
            }
        )
        .execute()
    )
    return result.data[0]


@router.get("/companies")
async def list_companies(
    sector: str = None,
    country: str = None,
    current_user: dict = Depends(get_current_user),
):
    """Browse the petroleum company directory. Optionally filter by sector or country."""
    db = get_db()
    query = db.table("companies").select("*")
    if sector:
        query = query.eq("sector", sector)
    if country:
        query = query.eq("country", country)
    result = query.execute()
    return {"companies": result.data}
