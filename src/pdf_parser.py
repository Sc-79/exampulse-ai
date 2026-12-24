import re
from pypdf import PdfReader
from typing import List
from src.schemas import ParsedQuestion

def extract_questions_from_pdf(pdf_path: str, year: int) -> List[ParsedQuestion]:
    reader = PdfReader(pdf_path)
    full_text = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text += text + "\n"

    pattern = r"(?:Q\.?\s*(\d+)|Question\s*(\d+))[:\.\s]*(.*?)(?=(?:Q\.?\s*\d+|Question\s*\d+)|$)"
    matches = re.findall(pattern, full_text, re.DOTALL | re.IGNORECASE)

    questions = []
    for match in matches:
        q_no = match[0] or match[1]
        q_text = re.sub(r"\s+", " ", match[2]).strip()
        if len(q_text) > 25:
            questions.append(
                ParsedQuestion(
                    year=year,
                    question_no=f"Q.{q_no}",
                    text=q_text[:1000],
                )
            )
    return questions