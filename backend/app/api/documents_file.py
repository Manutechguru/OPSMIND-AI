from pathlib import Path
from io import BytesIO
from typing import List

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session


from app.api.deps import get_db, get_current_user
from app.models.document import Document
from app.models.chat import ChatSession, ChatMessage
from app.services.rag import (
    index_document,
    semantic_search,
    generate_answer_from_chunks,
)

router = APIRouter()

# ✅ SINGLE, GLOBAL UPLOAD DIRECTORY
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploaded_docs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------
# FILE TEXT EXTRACTION (UNCHANGED)
# ---------------------------------------------------------------------
async def _extract_text_from_upload(file: UploadFile) -> str:
    from mimetypes import guess_type

    filename = file.filename or "document"
    mime, _ = guess_type(filename)
    raw = await file.read()

    if mime == "text/plain":
        return raw.decode("utf-8", errors="ignore")

    if filename.lower().endswith(".docx"):
        from docx import Document as DocxDocument
        docx_obj = DocxDocument(BytesIO(raw))
        return "\n".join(p.text for p in docx_obj.paragraphs if p.text.strip())

    if filename.lower().endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    raise HTTPException(
        status_code=400,
        detail="Unsupported file type. Use .txt, .pdf, or .docx",
    )


# ---------------------------------------------------------------------
# UPLOAD FILE (FIXED, CLEAN, PRODUCTION-SAFE)
# ---------------------------------------------------------------------
@router.post("/upload-file")
async def upload_document_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    # 1️⃣ Extract text
    text = await _extract_text_from_upload(file)
    if not text.strip():
        raise HTTPException(status_code=400, detail="No extractable text found")

    # 2️⃣ Save file ONCE
    save_path = UPLOAD_DIR / f"user_{current_user.id}_{file.filename}"
    await file.seek(0)
    with save_path.open("wb") as f:
        f.write(await file.read())

    # 3️⃣ Create document row
    doc = Document(
        user_id=current_user.id,
        title=file.filename,
        file_path=str(save_path),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # 4️⃣ Index document (CORRECT SIGNATURE)
    index_document(
        db=db,
        user_id=current_user.id,
        title=doc.title,
        file_path=doc.file_path,
        content=text,
    )

    return {
        "id": doc.id,
        "title": doc.title,
        "file_path": doc.file_path,
        "message": "File uploaded & indexed successfully",
    }


# ---------------------------------------------------------------------
# RAG QUERY
# ---------------------------------------------------------------------
class QueryRequest(BaseModel):
    question: str
    top_k: int = 5


@router.post("/query")
def query_documents(
    payload: QueryRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    chunks = semantic_search(
        db=db,
        user_id=current_user.id,
        query=payload.question,
        top_k=payload.top_k,
    )

    answer, sources = generate_answer_from_chunks(
        question=payload.question,
        chunks=chunks,
    )

    return {
        "question": payload.question,
        "answer": answer,
        "sources": sources,
    }
