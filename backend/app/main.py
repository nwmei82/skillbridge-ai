
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import api_router


app = FastAPI(
    title="SkillBridge AI",
    description="AI Job Matching & Skill Gap Analyzer",
    version="1.0.0",
)

# Frontend origins
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# Add Vercel frontend URL after deployment
frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to SkillBridge AI API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
    }


app.include_router(
    api_router,
    prefix="/api/v1",
)
