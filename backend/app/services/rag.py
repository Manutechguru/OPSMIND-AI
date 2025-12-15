# app/services/rag.py

from typing import List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from groq import Groq

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.core.config import settings

groq_client = Groq(
    api_key=settings.GROQ_API_KEY
)


# ------------------------------------------------------------------
# Embeddings (Gemini – embeddings ONLY)
# ------------------------------------------------------------------

embeddings = GoogleGenerativeAIEmbeddings(
    model="text-embedding-004",   # 768 dims (matches DB)
    google_api_key=settings.GEMINI_API_KEY,
)


# ------------------------------------------------------------------
# LLM (Groq – answering ONLY)
# ------------------------------------------------------------------

client = Groq(api_key=settings.GROQ_API_KEY)
model = settings.GROQ_MODEL


# ------------------------------------------------------------------
# Indexing
# ------------------------------------------------------------------

def index_document(
    db: Session,
    user_id: int,
    title: str,
    content: str,
) -> Document:

    doc = Document(
        user_id=user_id,
        title=title,
        original_text=content,
    )
    db.add(doc)
    db.flush()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )

    chunks = splitter.split_text(content)
    if not chunks:
        return doc

    vectors = embeddings.embed_documents(chunks)

    for idx, (text, vec) in enumerate(zip(chunks, vectors)):
        db.add(
            DocumentChunk(
                document_id=doc.id,
                user_id=user_id,
                chunk_text=text,
                embedding=vec,
                order_index=idx,
            )
        )

    db.commit()
    db.refresh(doc)
    return doc


# ------------------------------------------------------------------
# Search
# ------------------------------------------------------------------

def semantic_search(
    db: Session,
    user_id: int,
    query: str,
    top_k: int = 5,
) -> List[DocumentChunk]:

    query_vec = embeddings.embed_query(query)

    stmt = (
        select(DocumentChunk)
        .where(DocumentChunk.user_id == user_id)
        .order_by(DocumentChunk.embedding.cosine_distance(query_vec))
        .limit(top_k)
    )

    return db.execute(stmt).scalars().all()


# ------------------------------------------------------------------
# RAG Answer (Groq ONLY)
# ------------------------------------------------------------------

def generate_answer_from_chunks(
    question: str,
    chunks: List[DocumentChunk],
) -> Tuple[str, List[str]]:

    if not chunks:
        return "No relevant content found in your documents.", []

    context = "\n\n---\n\n".join(c.chunk_text for c in chunks)

    prompt = f"""
You are an AI assistant answering ONLY from the provided context.

CONTEXT:
{context}

QUESTION:
{question}

RULES:
- Answer ONLY from the context.
- If answer not present, say you don't know.
- Be clear and concise.
"""

    response = groq_client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful RAG assistant."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=500,
    )

    answer = response.choices[0].message.content.strip()
    sources = [c.chunk_text for c in chunks]

    return answer, sources
