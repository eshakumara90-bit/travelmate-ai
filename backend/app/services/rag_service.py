"""Complete Retrieval-Augmented Generation (RAG) service with user isolation, hybrid search, reranking, and citations."""
import io
import json
import re
from datetime import date
from typing import Any, Dict, List, Optional

import numpy as np
from docx import Document as DocxDocument
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from ..models import Document, DocumentChunk
from ..security import encrypt_bytes, sanitize_untrusted_text


def extract_text_from_bytes(filename: str, raw_bytes: bytes) -> tuple[str, str]:
    """Extract plain text from PDF, DOCX, or TXT bytes."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "txt"
    if ext == "pdf":
        reader = PdfReader(io.BytesIO(raw_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages), "pdf"
    if ext == "docx":
        doc = DocxDocument(io.BytesIO(raw_bytes))
        paras = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paras), "docx"
    # Default: txt / md / csv
    return raw_bytes.decode("utf-8", errors="ignore"), "txt"


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    """Clean whitespace and split text into overlapping character chunks."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    chunks = []
    start = 0
    while start < len(cleaned):
        end = min(len(cleaned), start + chunk_size)
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = max(0, end - overlap)
    return chunks


def _extract_expiry_date(text: str) -> Optional[date]:
    """Best-effort extraction of expiry/travel dates from uploaded documents."""
    match = re.search(r"(?:expiry|valid\s*until|travel\s*date)[:\s]+(\d{4}-\d{2}-\d{2})", text, re.IGNORECASE)
    if match:
        try:
            return date.fromisoformat(match.group(1))
        except ValueError:
            return None
    return None


def ingest_document(
    db: Session,
    user_id: int,
    filename: str,
    raw_bytes: bytes,
    category: str = "travel_guide",
    trip_id: Optional[int] = None,
) -> Dict[str, Any]:
    """Extract, sanitize, encrypt, chunk, and store a user's travel document."""
    raw_text, doc_type = extract_text_from_bytes(filename, raw_bytes)
    sanitized_text, injection_flagged = sanitize_untrusted_text(raw_text)
    chunks = chunk_text(sanitized_text)
    summary = sanitized_text[:320].strip() + ("..." if len(sanitized_text) > 320 else "")
    expiry = _extract_expiry_date(sanitized_text)

    doc = Document(
        user_id=user_id,
        trip_id=trip_id,
        filename=filename,
        doc_type=doc_type,
        category=category,
        encrypted_content=encrypt_bytes(raw_bytes),
        extracted_summary=summary or "No readable text extracted.",
        expiry_date=expiry,
        chunk_count=len(chunks),
    )
    db.add(doc)
    db.flush()

    for idx, content in enumerate(chunks):
        db.add(DocumentChunk(
            document_id=doc.id,
            user_id=user_id,
            chunk_index=idx,
            content=content,
            metadata_json=json.dumps({"filename": filename, "category": category, "chunk_index": idx}),
        ))

    db.commit()
    db.refresh(doc)
    return {
        "document_id": doc.id,
        "filename": doc.filename,
        "doc_type": doc.doc_type,
        "category": doc.category,
        "chunk_count": doc.chunk_count,
        "summary": doc.extracted_summary,
        "expiry_date": doc.expiry_date.isoformat() if doc.expiry_date else None,
        "prompt_injection_sanitized": injection_flagged,
        "encrypted_at_rest": True,
    }


def query_user_documents(
    db: Session,
    user_id: int,
    question: str,
    document_ids: Optional[List[int]] = None,
    top_k: int = 4,
) -> Dict[str, Any]:
    """Hybrid TF-IDF + lexical overlap retrieval strictly scoped to user_id, with citations."""
    q = db.query(DocumentChunk).filter(DocumentChunk.user_id == user_id)
    if document_ids:
        q = q.filter(DocumentChunk.document_id.in_(document_ids))
    chunks = q.all()

    if not chunks:
        return {
            "answer": "You have no uploaded travel documents matching this query yet. Upload a PDF, DOCX, or TXT file first.",
            "citations": [],
            "retrieval_count": 0,
        }

    corpus = [c.content for c in chunks]
    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        tfidf_matrix = vectorizer.fit_transform(corpus + [question])
        sims = cosine_similarity(tfidf_matrix[-1:], tfidf_matrix[:-1])[0]
    except ValueError:
        sims = np.zeros(len(corpus))

    # Hybrid keyword overlap boost for reranking
    q_tokens = set(re.findall(r"\w+", question.lower()))
    scored = []
    for idx, chunk in enumerate(chunks):
        c_tokens = set(re.findall(r"\w+", chunk.content.lower()))
        overlap = len(q_tokens & c_tokens) / max(1, len(q_tokens))
        hybrid_score = float(0.7 * sims[idx] + 0.3 * overlap)
        scored.append((hybrid_score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_hits = [(s, c) for s, c in scored[:top_k] if s > 0.01] or scored[:min(2, len(scored))]

    citations = []
    excerpts = []
    for score, chunk in top_hits:
        meta = json.loads(chunk.metadata_json or "{}")
        citations.append({
            "document_id": chunk.document_id,
            "filename": meta.get("filename", f"Document #{chunk.document_id}"),
            "chunk_index": chunk.chunk_index,
            "relevance_score": round(score, 3),
            "excerpt": chunk.content[:220] + ("..." if len(chunk.content) > 220 else ""),
        })
        excerpts.append(f"[{meta.get('filename', 'Doc')} #chunk-{chunk.chunk_index}] {chunk.content}")

    answer = (
        f"Based on your uploaded documents ({len(citations)} relevant sections retrieved):\n\n"
        + "\n\n".join(excerpts[:3])
    )
    return {
        "answer": answer,
        "citations": citations,
        "retrieval_count": len(citations),
    }


def compare_user_documents(db: Session, user_id: int, document_ids: List[int], aspect: str) -> Dict[str, Any]:
    """Compare multiple user-owned documents side by side."""
    docs = (
        db.query(Document)
        .filter(Document.user_id == user_id, Document.id.in_(document_ids))
        .all()
    )
    if len(docs) < 2:
        return {"error": "At least two valid user-owned documents are required for comparison.", "comparisons": []}

    comparisons = []
    for d in docs:
        rag = query_user_documents(db, user_id=user_id, question=aspect, document_ids=[d.id], top_k=2)
        comparisons.append({
            "document_id": d.id,
            "filename": d.filename,
            "category": d.category,
            "summary": d.extracted_summary,
            "aspect_highlights": [c["excerpt"] for c in rag["citations"]],
        })
    return {"aspect": aspect, "comparisons": comparisons}
