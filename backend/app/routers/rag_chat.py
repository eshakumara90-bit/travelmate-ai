"""RAG Document Assistant, Encrypted Document Vault, Autonomous AI Agent, and Multilingual Chatbot router."""
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import ChatHistory, Document, User
from ..schemas import AgentPlanRequest, ChatRequest, RagCompareRequest, RagQueryRequest
from ..security import get_current_user
from ..services.ai_agent import handle_chat_message, run_autonomous_travel_agent
from ..services.rag_service import compare_user_documents, ingest_document, query_user_documents

router = APIRouter(prefix="/api/ai", tags=["RAG, AI Agent & Chatbot"])

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "md"}


@router.post("/documents/upload")
async def upload_travel_document(
    file: UploadFile = File(...),
    category: str = Form("travel_guide"),
    trip_id: Optional[int] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    filename = file.filename or "document.txt"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '.{ext}'. Allowed: pdf, docx, txt, md")

    raw_bytes = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(raw_bytes) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_size_mb}MB limit")
    if len(raw_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    return ingest_document(
        db=db,
        user_id=current_user.id,
        filename=filename,
        raw_bytes=raw_bytes,
        category=category,
        trip_id=trip_id,
    )


@router.get("/documents")
def list_user_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = db.query(Document).filter(Document.user_id == current_user.id).order_by(Document.created_at.desc()).all()
    return {
        "documents": [
            {
                "id": d.id,
                "filename": d.filename,
                "doc_type": d.doc_type,
                "category": d.category,
                "chunk_count": d.chunk_count,
                "summary": d.extracted_summary,
                "expiry_date": d.expiry_date.isoformat() if d.expiry_date else None,
                "created_at": d.created_at.isoformat(),
            }
            for d in docs
        ]
    }


@router.delete("/documents/{doc_id}")
def delete_user_document(doc_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}


@router.post("/rag/query")
def rag_question_answering(
    payload: RagQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return query_user_documents(
        db=db,
        user_id=current_user.id,
        question=payload.question,
        document_ids=payload.document_ids,
        top_k=payload.top_k,
    )


@router.post("/rag/compare")
def rag_compare_docs(
    payload: RagCompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return compare_user_documents(db=db, user_id=current_user.id, document_ids=payload.document_ids, aspect=payload.aspect)


@router.post("/agent/plan")
def autonomous_agent_plan(
    payload: AgentPlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return run_autonomous_travel_agent(
        db=db,
        user_id=current_user.id,
        prompt=payload.prompt,
        language=payload.language,
        approve_and_save=payload.approve_and_save,
        default_origin=current_user.home_city or "Bengaluru",
    )


@router.post("/chat")
def chat_with_assistant(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return handle_chat_message(
        db=db,
        user_id=current_user.id,
        message=payload.message,
        session_id=payload.session_id,
        language=payload.language,
    )


@router.get("/chat/history")
def get_chat_history(
    session_id: str = "default",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == current_user.id, ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.asc())
        .all()
    )
    return {
        "history": [
            {"role": r.role, "message": r.message, "language": r.language, "tools_used": r.tools_used}
            for r in rows
        ]
    }
