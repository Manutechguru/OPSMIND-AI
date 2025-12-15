
from fastapi import APIRouter

router = APIRouter()

@router.post("/query")
async def query_ai():
    return {"answer": "AI response placeholder"}
