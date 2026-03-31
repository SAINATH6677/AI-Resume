from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, UploadFile, File, Depends, Form
from app.ai.evaluator import ResumeEvaluator
from .auth_utils import get_current_user
from app.routes import analyze

app = FastAPI()
evaluator = ResumeEvaluator()


origins = [
    "http://127.0.0.1:8002",
    "http://localhost:8002"
    # "http://loacalhost:5173"
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload_resume")
async def upload_resume(
    user_id: str = Depends(get_current_user),
    resume: UploadFile = File(...),
    job_description:str = Form(...)

):
    
    resume_content = await resume.read()
    # text = resume_content.decode("utf-8", errors="ignore")
    # resume: resume.filename,
    evaluation = evaluator.evaluate(resume_content, resume.filename, job_description)
    
    return {
        "uploaded_by": user_id,
        "resume": resume.filename,
        "job_description": job_description,
        "message": "Resume uploaded successfully",
        "evaluation report": evaluation
    }



app.include_router(analyze.router, prefix="/ai", tags=["AI"])