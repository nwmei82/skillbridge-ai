from fastapi import FastAPI

from app.api.router import api_router


app = FastAPI(
    title="SkillBridge AI",
    description="AI Job Matching & Skill Gap Analyzer",
    version="1.0.0",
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