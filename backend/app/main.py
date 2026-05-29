# app/main.py
# Routers are registered here with a URL prefix.
# /api/v1/ prefix is a versioning best practice —
# if you break the API later, you add /v2/ without killing existing clients.

from fastapi import FastAPI
from app.core.config import APP_NAME, APP_VERSION
from app.api.upload import router as upload_router

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
)

# Health check
@app.get("/health")
def health_check():
    return {"status": "ok", "app": APP_NAME, "version": APP_VERSION}

# Mount routers
app.include_router(upload_router, prefix="/api/v1", tags=["Upload"])