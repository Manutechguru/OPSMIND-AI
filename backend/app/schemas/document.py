from typing import List, Optional
from pydantic import BaseModel

class DocumentBase(BaseModel):
    title: str

class DocumentCreate(DocumentBase):
    pass

class DocumentOut(DocumentBase):
    id: int

    class Config:
        from_attributes = True

class QueryRequest(BaseModel):
    document_id: int
    query: str
    top_k: int = 5
    session_id: int | None = None

class QueryResultChunk(BaseModel):
    chunk_text: str
    score: float

class QueryResponse(BaseModel):
    answer: str
    chunks: List[QueryResultChunk]
