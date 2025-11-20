import chromadb
from dotenv import load_dotenv

load_dotenv()

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="a2z_clinic")


def get_collection():
    return collection
