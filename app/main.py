# app/main.py
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from uuid import uuid4

app = FastAPI()

# Allow Streamlit frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# In-memory storage for demo
jobs_db = {}
resumes_db = {}

# ---------------------------
# Models
# ---------------------------
class MatchRequest(BaseModel):
    job_id: str
    resume_id: str

# ---------------------------
# Endpoints
# ---------------------------
@app.post("/upload_jd")
async def upload_jd(
    role_title: str = Form(...),
    jd_text: str = Form(""),
    jd_file: UploadFile = File(None)
):
    if not jd_text and not jd_file:
        raise HTTPException(status_code=400, detail="JD text or file must be provided")

    job_id = str(uuid4())
    jobs_db[job_id] = {
        "role_title": role_title,
        "jd_text": jd_text,
        "jd_file_name": jd_file.filename if jd_file else None
    }
    return {"job_id": job_id, "status": "parsed"}

@app.post("/upload_resume")
async def upload_resume(
    student_id: str = Form(...),
    resume_file: UploadFile = File(None)
):
    if not student_id:
        raise HTTPException(status_code=400, detail="Student ID must be provided")
    if not resume_file:
        raise HTTPException(status_code=400, detail="Resume file must be provided")

    resume_id = str(uuid4())
    resumes_db[resume_id] = {
        "student_id": student_id,
        "file_name": resume_file.filename
    }
    return {"resume_id": resume_id, "status": "parsed"}

@app.get("/jobs")
async def get_jobs():
    return [{"job_id": k, "role_title": v["role_title"]} for k, v in jobs_db.items()]

@app.get("/resumes")
async def get_resumes():
    return [{"resume_id": k, "student_id": v["student_id"]} for k, v in resumes_db.items()]

@app.post("/match")
async def match(request: MatchRequest):
    job_id = request.job_id
    resume_id = request.resume_id

    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    if resume_id not in resumes_db:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Dummy scoring for demo
    return {
        "final_score": 80,
        "matched_skills": ["Python", "Node.js"],
        "missing_skills": ["Docker"],
        "semantic_score": 0.85,
        "keyword_score": 0.9
    }
