import json

from backend.rag.embeddings import embed_model
from backend.rag.vector_store import get_collection

with open("data/clinic_info.json") as f:
    data = json.load(f)

collection = get_collection()
docs = []
metadatas = []
ids = []

for i, item in enumerate(data["faqs"]):
    text = f"Question: {item['question']}\nAnswer: {item['answer']}"
    docs.append(text)
    metadatas.append({"question": item["question"]})
    ids.append(f"faq_{i}")

collection.add(
    documents=docs,
    metadatas=metadatas,
    ids=ids,
    embeddings=embed_model.encode(docs).tolist(),
)
