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
    file_path: str,
    content: str,
) -> Document:

    doc = Document(
        user_id=user_id,
        title=title,
        file_path=file_path,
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
    query: str,
    top_k: int = 5,
    document_id: int | None = None,
) -> List[DocumentChunk]:

    query_vec = embeddings.embed_query(query)

    stmt = select(DocumentChunk)

    if document_id:
        stmt = stmt.where(DocumentChunk.document_id == document_id)

    stmt = (
        stmt.order_by(DocumentChunk.embedding.cosine_distance(query_vec))
        .limit(top_k)
    )

    return db.execute(stmt).scalars().all()


# ------------------------------------------------------------------
# RAG Answer (Groq ONLY)
# ------------------------------------------------------------------

def generate_answer_from_chunks(
    question: str,
    chunks: List[DocumentChunk],
    chat_history: list[dict] | None = None,
):
    context = "\n\n".join(chunk.chunk_text for chunk in chunks)

    messages = []

    # System prompt
    messages.append({
        "role": "system",
        "content": "You are a helpful AI assistant. Answer strictly based on the provided context."
    })

    # Inject chat history (ChatGPT-style memory)
    if chat_history:
        messages.extend(chat_history)

    # Current user question
    messages.append({
        "role": "user",
        "content": f"Context:\n{context}\n\nQuestion:\n{question}"
    })

    response = groq_client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=messages,
        temperature=0.2,
    )

    answer = response.choices[0].message.content

    sources = [chunk.chunk_text for chunk in chunks]

    return answer, sources
