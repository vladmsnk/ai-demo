import chromadb
from config import CHROMA_DB_PATH


def main():
    print("Очистка базы данных ChromaDB...")
    
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    
    try:
        client.delete_collection("consultations")
        print("✅ Коллекция 'consultations' успешно удалена!")
    except Exception as e:
        print(f"⚠️  Коллекция не найдена или уже удалена: {e}")
    
    print("\nТеперь запустите: python3 setup.py")


if __name__ == "__main__":
    main()

