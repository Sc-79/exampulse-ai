import json
from collections import Counter
from google import genai
from google.genai import types
from src.config import settings
from src.schemas import PredictionReport

class PredictorAgent:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def generate_prediction(self, documents: list, metadatas: list, exam_name: str = "GATE CS") -> PredictionReport:
        total_q = len(documents)
        year_counts = Counter([m["year"] for m in metadatas])

        # টোকেন বাঁচাতে প্রতিটি বছর থেকে নমুনা ও সারসংক্ষেপ পাঠানো
        sample_context = "\n".join(
            [f"[Year {m['year']} | {m['question_no']}] {d[:220]}" for d, m in list(zip(documents, metadatas))[:120]]
        )

        prompt = f"""
        You are an expert AI Exam Analyst specializing in {exam_name}.
        Analyze the following past year questions (Total indexed: {total_q}, Year distribution: {dict(year_counts)}).

        Past Questions Sample:
        {sample_context}

        Tasks:
        1. Identify the top 6-8 recurring high-probability topics and estimate their relative weightage score (0-100) and trend (Rising, Stable, or Declining).
        2. Generate 5 realistic, high-probability conceptual model questions for the upcoming exam based on these recurring patterns.
        3. Provide a concise, actionable study strategy focusing on high-ROI concepts.

        Note: Keep predictions realistic and data-grounded. Do not guarantee exact questions.
        """

        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=PredictionReport,
                temperature=0.3,
            ),
        )
        return PredictionReport.model_validate_json(response.text)