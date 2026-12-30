"""Application entry point: uvicorn app.main:app --reload"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import admin, auth, public

app = FastAPI(title="HopeBridge Foundation API", version="1.0.0")

# CORS: which websites may call this API from a browser. It is not a login system.
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

for router in (public.router, auth.router, admin.router):
    app.include_router(router)


@app.get("/api/health", tags=["public"])
def health():
    return {"status": "ok"}
