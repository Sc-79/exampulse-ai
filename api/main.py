import os
import shutil
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from src.config import settings
from src.pdf_parser import extract_questions_from_pdf
from src.indexer import VectorIndexer
from src.predictor_agent import PredictorAgent

app = FastAPI(title=settings.APP_NAME, version="1.0.0")
indexer = VectorIndexer()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}

@app.post("/upload-pdf")
async def upload_exam_pdf(year: int = Form(...), file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_path = os.path.join(settings.UPLOAD_DIR, f"{year}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    questions = extract_questions_from_pdf(file_path, year)
    indexed_count = indexer.index_questions(questions)

    return {
        "message": "PDF processed and indexed successfully.",
        "year": year,
        "extracted_questions": len(questions),
        "indexed_in_db": indexed_count,
    }

@app.post("/predict")
def predict_questions(exam_name: str = "GATE CS"):
    data = indexer.get_all_questions()
    if not data["documents"]:
        raise HTTPException(status_code=404, detail="No questions found in database. Upload PDFs first.")

    agent = PredictorAgent()
    report = agent.generate_prediction(data["documents"], data["metadatas"], exam_name=exam_name)
    return report