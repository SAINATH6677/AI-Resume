from fastapi import APIRouter
from app.ai.evaluator import ResumeEvaluator
from app.ai.schemas import AnalyzeRequest

router = APIRouter()
evaluator = ResumeEvaluator()

@router.post("/analyze")
def analyze(data: AnalyzeRequest):
    result = evaluator.evaluate(data.resume, data.job_description)
    return result