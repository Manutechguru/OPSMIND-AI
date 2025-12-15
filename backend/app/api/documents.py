from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.document import (
    DocumentOut,
    QueryRequest,
    QueryResponse,
    QueryResultChunk,
)
from app.services.rag import index_document, semantic_search, generate_answer_from_chunks

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload-text", response_model=DocumentOut)
async def upload_text_document(
    title: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Simple starting point: upload raw text as a document.
    Later we can support actual files (PDF, DOCX etc.).
    """
    doc = index_document(
        db,
        user_id=current_user.id,
        title=title,
        full_text=content,
    )
    return doc


@router.post("/query", response_model=QueryResponse)
async def query_document(
    payload: QueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # verify doc belongs to user
    from app.models.document import Document

    doc = (
        db.query(Document)
        .filter(
            Document.id == payload.document_id,
            Document.user_id == current_user.id,
        )
        .first()
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    results = semantic_search(
        db,
        user_id=current_user.id,
        document_id=doc.id,
        query=payload.query,
        top_k=payload.top_k,
    )

    if not results:
        return QueryResponse(answer="No relevant context found", chunks=[])

    chunks_only = [c for c, _ in results]
    answer = generate_answer_from_chunks(payload.query, chunks_only)

    return QueryResponse(
        answer=answer,
        chunks=[
            QueryResultChunk(chunk_text=c.chunk_text, score=score)
            for c, score in results
        ],
    )
