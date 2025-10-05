import chromadb
import json
from typing import List, Optional
from openai import OpenAI
from config import OPENAI_API_KEY, CHROMA_DB_PATH, CONSULTATIONS_PATH
from src.models import Consultation


class RAGSystem:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        self.collection = self.client.get_or_create_collection(
            name="consultations",
            metadata={"hnsw:space": "cosine"}
        )
        self.openai_client = OpenAI(api_key=OPENAI_API_KEY)
    
    def get_embedding(self, text: str) -> List[float]:
        response = self.openai_client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    
    def index_consultations(self, consultations: List[Consultation]):
        documents = []
        metadatas = []
        ids = []
        embeddings = []
        
        for consultation in consultations:
            text = f"{consultation.title}. {consultation.description}"
            documents.append(text)
            metadatas.append({
                "id": consultation.id,
                "title": consultation.title,
                "category": consultation.category,
                "audio_file": consultation.audio_file
            })
            ids.append(consultation.id)
            embeddings.append(self.get_embedding(text))
        
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings
        )
    
    def search(self, query: str, top_k: int = 1) -> Optional[Consultation]:
        query_embedding = self.get_embedding(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        if not results['metadatas'] or not results['metadatas'][0]:
            return None
        
        metadata = results['metadatas'][0][0]
        
        return Consultation(
            id=metadata['id'],
            title=metadata['title'],
            category=metadata['category'],
            description=results['documents'][0][0],
            audio_file=metadata['audio_file']
        )
    
    def get_collection_count(self) -> int:
        return self.collection.count()
