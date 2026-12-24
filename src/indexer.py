import chromadb
from sentence_transformers import SentenceTransformer
from typing import List
from src.config import settings
from src.schemas import ParsedQuestion

class VectorIndexer:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.VECTOR_DB_PATH)
        self.collection = self.client.get_or_create_collection(name="gate_questions")
        self.encoder = SentenceTransformer(settings.EMBEDDING_MODEL)

    def index_questions(self, questions: List[ParsedQuestion]) -> int:
        if not questions:
            return 0

        ids = [f"{q.year}_{q.question_no}" for q in questions]
        documents = [q.text for q in questions]
        metadatas = [{"year": q.year, "question_no": q.question_no} for q in questions]
        embeddings = self.encoder.encode(documents).tolist()

        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )
        return len(questions)

    def get_all_questions(self):
        return self.collection.get(include=["documents", "metadatas"])