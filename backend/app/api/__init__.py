from fastapi import APIRouter

from app.api import auth, documents, documents_file

api_router = APIRouter()

# Final paths:
#   /api/auth/register
#   /api/auth/login
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])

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
