import json
import os
from src.rag import RAGSystem
from src.models import Consultation
from config import CONSULTATIONS_PATH, AUDIO_PATH, CHROMA_DB_PATH


def main():
    os.makedirs(AUDIO_PATH, exist_ok=True)
    os.makedirs(CHROMA_DB_PATH, exist_ok=True)
    
    if not os.path.exists(CONSULTATIONS_PATH):
        print(f"Ошибка: файл {CONSULTATIONS_PATH} не найден!")
        print("Создайте файл data/consultations.json с вашими консультациями")
        return
    
    with open(CONSULTATIONS_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    consultations = [Consultation(**item) for item in data]
    
    print(f"Загружено {len(consultations)} консультаций")
    
    rag = RAGSystem()
    
    print("Индексация консультаций...")
    rag.index_consultations(consultations)
    
    print(f"Готово! Проиндексировано: {rag.get_collection_count()} консультаций")


if __name__ == "__main__":
    main()
