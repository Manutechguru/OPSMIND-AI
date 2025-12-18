from fastapi import APIRouter

from app.api import auth, documents, documents_file
from app.api.chat import router as chat_router

api_router = APIRouter()

# Final paths:
#   /api/auth/register
#   /api/auth/login
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(chat_router)

# Assuming documents.router uses plain paths like "/upload-text", "/ask"
# Final paths:
#   /api/documents/...
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])

# File upload endpoints:
#   /api/documents/upload-file
api_router.include_router(
    documents_file.router,
    prefix="/documents",
    tags=["documents-file"],
)
