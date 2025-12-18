from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import ChatQuestion
from app.models.user import User
from app.api.deps import get_current_user
from app.services.rag import semantic_search, generate_answer_from_chunks

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/start")
def start_chat(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = ChatSession(
        user_id=current_user.id,
        title="New Chat"
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session_id": session.id,
        "message": "Chat session created"
    }

@router.post("/{session_id}/message")
def send_message(
    session_id: int,
    payload: ChatQuestion,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    question = payload.question
    top_k = payload.top_k
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    # 1️⃣ Save user message
    user_msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=question
    )
    db.add(user_msg)
    db.commit()

    # 2️⃣ Fetch recent chat history (last 6 messages)
    history_rows = (
        db.query(ChatMessage.role, ChatMessage.content)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .limit(6)
        .all()
    )

    chat_history = [
        {"role": role, "content": content}
        for role, content in history_rows
    ]

    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id)
        .first()
    )

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    document_id = session.document_id


    # 3️⃣ RAG search
    chunks = semantic_search(
        db=db,
        query=question,
        top_k=top_k,
        document_id=session.document_id
    )


    # 4️⃣ Generate answer
    answer, sources = generate_answer_from_chunks(
        question=question,
        chunks=chunks,
        chat_history=chat_history
    )

    # 5️⃣ Save assistant message
    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=answer
    )
    db.add(assistant_msg)
    db.commit()

    return {
        "answer": answer,
        "sources": sources
    }

@router.get("/{session_id}")
def get_chat_history(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )

    return {
        "session_id": session.id,
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "created_at": m.created_at
            }
            for m in messages
        ]
    }
