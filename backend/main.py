import os
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from llm_service import LLMService
from rate_limiter import InMemoryRateLimiter
from resume_parser import ResumeParser

load_dotenv()

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
MAX_JOB_DESCRIPTION_LENGTH = 20_000


class GenerateResponse(BaseModel):
    cover_letter: str = Field(..., description="Personalized cover letter")
    about_me: str = Field(..., description="Adapted about me section")
    relevant_skills: List[str] = Field(..., description="Relevant skills list")


app = FastAPI(title="AI Job Assistant API", version="1.0.0")

cors_origins_raw = os.getenv("CORS_ORIGINS", "http://localhost:5173")
allow_origins = [origin.strip() for origin in cors_origins_raw.split(",") if origin.strip()]
allow_origin_regex = os.getenv(
    "CORS_ORIGIN_REGEX", r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"
)
rate_limiter = InMemoryRateLimiter(
    max_requests=int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "10")),
    window_seconds=int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60")),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_origin_regex=allow_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

resume_parser = ResumeParser()
llm_service = LLMService()


@app.middleware("http")
async def limit_generate_requests(request: Request, call_next):
    if request.url.path == "/generate" and request.method.upper() == "POST":
        client_ip = request.client.host if request.client else "unknown"
        allowed, retry_after = rate_limiter.hit(client_ip)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Too many requests. Please try again later.",
                    "retry_after_seconds": retry_after,
                },
                headers={"Retry-After": str(retry_after)},
            )

    return await call_next(request)


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
async def generate(
    resume_file: UploadFile = File(...),
    job_description: str = Form(...),
) -> GenerateResponse:
    if not resume_file or not resume_file.filename:
        raise HTTPException(status_code=400, detail="Please upload a resume file (PDF or DOCX).")

    if not job_description or not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")
    if len(job_description) > MAX_JOB_DESCRIPTION_LENGTH:
        raise HTTPException(status_code=400, detail="Job description exceeds 20000 characters.")

    file_bytes = await resume_file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File size exceeds 5MB limit.")

    try:
        resume_text = resume_parser.extract_text(
            file_bytes=file_bytes,
            filename=resume_file.filename,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to parse resume file.") from exc

    try:
        result = llm_service.generate_materials(
            resume_text=resume_text,
            job_description=job_description.strip(),
        )
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Failed to generate response from AI service. Please try again.",
        ) from exc

    return GenerateResponse(
        cover_letter=result.cover_letter,
        about_me=result.about_me,
        relevant_skills=result.relevant_skills,
    )
