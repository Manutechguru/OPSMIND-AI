from pydantic import BaseModel
from typing import List, Optional

class AIQueryRequest(BaseModel):
    question: str
    document_ids: Optional[List[int]] = None

class AIQueryResponse(BaseModel):
    answer: str
