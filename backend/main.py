import os
from io import BytesIO
from threading import BoundedSemaphore

import pymupdf

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from src.skill_extractor import extract_skills, categorize_skills
from src.jd_parser import parse_job_description
from src.requirement_analyzer import (
    extract_requirements,
    evaluate_requirements
)
from src.scoring import generate_score_summary
from src.analyser import calculate_text_similarity
from src.recommendations import generate_recommendations
from backend.report_generator import generate_growth_report


# APPLICATION CONFIGURATION

MAX_PDF_SIZE = 10 * 1024 * 1024
MAX_PDF_PAGES = 20
MAX_RESUME_TEXT = 100000
MAX_JD_LENGTH = 20000
MAX_REQUIREMENTS = 300

processing_slots = BoundedSemaphore(1)


app = FastAPI(
    title="CareerLens API",
    description="Built for growth, not judgment.",
    version="2.0.0"
)


from backend.security import configure_security

configure_security(app)


# CORS CONFIGURATION

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

production_origins = os.getenv(
    "ALLOWED_ORIGINS", ""
)

allowed_origins.extend(
    origin.strip().rstrip("/")
    for origin in production_origins.split(",")
    if origin.strip()
)

allowed_origins = list(
    dict.fromkeys(allowed_origins)
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


# PRIVACY HEADERS

@app.middleware("http")
async def privacy_headers(request, call_next):

    response = await call_next(request)

    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"

    return response


# REPORT VALIDATION MODELS

class Coverage(BaseModel):

    percentage: float | None = Field(
        default=None,
        ge=0,
        le=100
    )


class ReportScore(BaseModel):

    weighted_score: float | None = Field(
        default=None,
        ge=0,
        le=100
    )

    category_scores: dict[str, Coverage] = Field(
        default_factory=dict,
        max_length=20
    )


class ReportRequirement(BaseModel):

    skills: list[str] = Field(
        default_factory=list,
        max_length=30
    )

    priority: str = Field(max_length=30)

    type: str = Field(max_length=30)

    satisfied: bool


class ReportRecommendations(BaseModel):

    high_priority: list[str] = Field(
        default_factory=list,
        max_length=300
    )

    medium_priority: list[str] = Field(
        default_factory=list,
        max_length=300
    )

    additional_skills: list[str] = Field(
        default_factory=list,
        max_length=300
    )

    optional_skills: list[str] = Field(
        default_factory=list,
        max_length=300
    )


class ReportData(BaseModel):

    score_summary: ReportScore

    strengths: list[str] = Field(
        default_factory=list,
        max_length=300
    )

    requirements: list[ReportRequirement] = Field(
        default_factory=list,
        max_length=MAX_REQUIREMENTS
    )

    recommendations: ReportRecommendations


# HEALTH ENDPOINTS

@app.get("/")
def home():

    return {
        "status": "online",
        "message": "Welcome to CareerLens!",
        "version": "2.0.0"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# SAFE PDF TEXT EXTRACTION

def read_resume(pdf_content):

    if not pdf_content.startswith(b"%PDF-"):

        raise HTTPException(
            status_code=400,
            detail="Please upload a valid PDF document."
        )

    try:

        with pymupdf.open(
            stream=pdf_content,
            filetype="pdf"
        ) as document:

            if document.needs_pass:

                raise HTTPException(
                    status_code=400,
                    detail="Please upload a PDF without password protection."
                )

            if len(document) > MAX_PDF_PAGES:

                raise HTTPException(
                    status_code=400,
                    detail="Please upload a resume with no more than 20 pages."
                )

            pages = []
            total_length = 0

            for page in document:

                text = page.get_text()

                total_length += len(text)

                if total_length > MAX_RESUME_TEXT:

                    raise HTTPException(
                        status_code=400,
                        detail="The resume contains too much text."
                    )

                pages.append(text)

            return "\n".join(pages)

    except HTTPException:

        raise

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="We couldn't read this PDF. Please try another file."
        )


# RESUME ANALYSIS ENDPOINT

@app.post("/analyze")
def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):

    acquired = False

    try:

        # Validate filename

        if (
            not resume.filename
            or not resume.filename.lower().endswith(".pdf")
        ):

            raise HTTPException(
                status_code=400,
                detail="Please upload a PDF resume."
            )

        # Validate job description

        job_description = job_description.strip()

        if not job_description:

            raise HTTPException(
                status_code=400,
                detail="Please enter a job description."
            )

        if len(job_description) > MAX_JD_LENGTH:

            raise HTTPException(
                status_code=400,
                detail="Please limit the job description to 20,000 characters."
            )

        # Limit concurrent processing

        acquired = processing_slots.acquire(
            blocking=False
        )

        if not acquired:

            raise HTTPException(
                status_code=503,
                detail="CareerLens is busy. Please try again shortly."
            )

        # Read and validate PDF

        pdf_content = resume.file.read(
            MAX_PDF_SIZE + 1
        )

        if len(pdf_content) > MAX_PDF_SIZE:

            raise HTTPException(
                status_code=400,
                detail="Please upload a PDF no larger than 10 MB."
            )

        resume_text = read_resume(pdf_content)

        if not resume_text.strip():

            raise HTTPException(
                status_code=400,
                detail="No readable text was found in your resume."
            )

        # Discover existing skills

        resume_skills = extract_skills(
            resume_text
        )

        # Understand job requirements

        job_sections = parse_job_description(
            job_description
        )

        requirements = extract_requirements(
            job_description
        )

        if len(requirements) > MAX_REQUIREMENTS:

            raise HTTPException(
                status_code=400,
                detail="Please provide a shorter, more focused job description."
            )

        # Evaluate requirements

        results = evaluate_requirements(
            resume_skills,
            requirements
        )

        # Calculate scores

        score_summary = generate_score_summary(
            results
        )

        similarity = calculate_text_similarity(
            resume_text,
            job_description
        )

        # Generate recommendations

        recommendations = generate_recommendations(
            results
        )

        skill_categories = categorize_skills(
            resume_skills
        )

        # Identify job skills

        job_skills = sorted({
            skill
            for requirement in requirements
            for skill in requirement["skills"]
        })

        # Identify strengths

        strengths = sorted(
            set(resume_skills).intersection(job_skills)
        )

        # Identify growth opportunities

        growth_opportunities = sorted({
            skill
            for result in results
            if result["status"] == "missing"
            for skill in result["missing_skills"]
        })

        # Identify optional opportunities

        optional_opportunities = sorted({
            skill
            for result in results
            if result["status"] == "optional_unmatched"
            for skill in result["missing_skills"]
        })

        # Return analysis results

        return {
            "status": "success",

            "message": (
                "Your resume is a chapter, "
                "not your whole story."
            ),

            "resume_filename": resume.filename,

            "resume_skills": resume_skills,

            "job_skills": job_skills,

            "skill_categories": skill_categories,

            "strengths": strengths,

            "growth_opportunities": growth_opportunities,

            "optional_opportunities": optional_opportunities,

            "requirements": results,

            "score_summary": score_summary,

            "text_similarity": round(
                similarity * 100, 2
            ),

            "recommendations": recommendations,

            "job_sections": job_sections,

            "disclaimer": (
                "Role alignment reflects detected resume "
                "content and job requirements. It does not "
                "measure your abilities, potential, worth "
                "or hiring probability."
            )
        }

    except HTTPException:

        raise

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to complete the analysis. Please try again."
        )

    finally:

        try:

            resume.file.close()

        finally:

            if acquired:
                processing_slots.release()


# PDF REPORT ENDPOINT

@app.post("/report")
def download_report(data: ReportData):

    report_data = data.model_dump()

    # Validate individual text lengths

    if any(
        len(skill) > 200
        for skill in report_data["strengths"]
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid report skill data."
        )

    for requirement in report_data["requirements"]:

        if any(
            len(skill) > 200
            for skill in requirement["skills"]
        ):

            raise HTTPException(
                status_code=400,
                detail="Invalid report requirement data."
            )

    for items in report_data["recommendations"].values():

        if any(
            len(item) > 5000
            for item in items
        ):

            raise HTTPException(
                status_code=400,
                detail="Report recommendation is too long."
            )

    acquired = processing_slots.acquire(
        blocking=False
    )

    if not acquired:

        raise HTTPException(
            status_code=503,
            detail="CareerLens is busy. Please try again shortly."
        )

    try:

        pdf_buffer = generate_growth_report(
            report_data
        )

        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    "attachment; "
                    "filename=CareerLens_Growth_Roadmap.pdf"
                )
            }
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to generate your growth roadmap."
        )

    finally:

        processing_slots.release()