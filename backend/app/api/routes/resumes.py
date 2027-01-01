
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.api.deps import get_current_user
from app.db.deps import get_db
from app.models.resume import Resume, ResumeSkill
from app.models.user import User
from app.schemas.resume import ResumeResponse, ResumeUploadResponse
from app.services.pdf import extract_pdf_text
from app.services.gemini import analyze_resume


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"],
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post(
    "",
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        # 1. Validate file extension
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed.",
            )

        # 2. Read file and check size
        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 5 MB.",
            )

        # 3. Validate PDF signature
        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file.",
            )

        # 4. Extract text from PDF
        try:
            extracted_text = extract_pdf_text(content)
        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=str(e),
            )

        # 5. Analyze resume with Gemini
        try:
            analysis = await run_in_threadpool(
                analyze_resume,
                extracted_text,
            )
        except Exception:
            logger.exception("Gemini resume analysis failed")

            raise HTTPException(
                status_code=502,
                detail="Failed to analyze resume with AI. Please try again.",
            )

        # 6. Save resume and skills to database
        original_filename = Path(file.filename).name[:255]

        try:
            resume = Resume(
                user_id=current_user.id,
                file_name=original_filename,
                file_path=None,
                extracted_text=extracted_text,
            )

            db.add(resume)

            # Get the generated resume.id
            db.flush()

            # 7. Save extracted skills
            for skill in analysis.skills:
                resume_skill = ResumeSkill(
                    resume_id=resume.id,
                    skill_name=skill.skill_name,
                    normalized_name=skill.normalized_name,
                    category=skill.category,
                    proficiency=skill.proficiency,
                )

                db.add(resume_skill)

            # 8. Commit all database changes
            db.commit()
            db.refresh(resume)

            # 9. Return resume and AI analysis
            return ResumeUploadResponse(
                id=resume.id,
                file_name=resume.file_name,
                created_at=resume.created_at,
                analysis=analysis,
            )

        except Exception:
            logger.exception("Resume upload and database save failed")
            db.rollback()

            raise HTTPException(
                status_code=500,
                detail="Failed to save resume.",
            )

    finally:
        await file.close()


@router.get(
    "",
    response_model=list[ResumeResponse],
)
def get_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(
            Resume.created_at.desc(),
            Resume.id.desc(),
        )
        .all()
    )


@router.get(
    "/{resume_id}",
    response_model=ResumeResponse,
)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id,
            Resume.user_id == current_user.id,
        )
        .first()
    )

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found.",
        )

    return resume
