
from fastapi import APIRouter

from app.api.routes import resumes, jobs, auth, matching


api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(resumes.router)
api_router.include_router(jobs.router)
api_router.include_router(matching.router)
