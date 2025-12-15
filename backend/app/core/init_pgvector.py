
from sqlalchemy import text
from app.core.database import engine

def ensure_pgvector_extension():
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
