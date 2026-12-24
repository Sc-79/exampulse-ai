from pydantic import BaseModel, Field
from typing import List, Optional

class ParsedQuestion(BaseModel):
    year: int
    question_no: str
    text: str
    topic: Optional[str] = "General"

class TopicFrequency(BaseModel):
    topic: str
    count: int
    weightage_score: float = Field(..., description="0-100 scale priority score")
    trend: str = Field(..., description="Rising, Stable, or Declining")

class PredictionReport(BaseModel):
    exam_name: str
    total_questions_analyzed: int
    top_predicted_topics: List[TopicFrequency]
    predicted_questions: List[str]
    study_strategy: str