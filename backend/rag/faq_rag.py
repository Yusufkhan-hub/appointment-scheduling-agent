import json

from backend.rag.embeddings import embed_model
from backend.rag.vector_store import get_collection

collection = get_collection()


def retrieve_faq(question: str, top_k: int = 3):
    results = collection.query(
        query_texts=[question],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    return results["documents"][0] if results["documents"] else None


def answer_faq(question: str) -> str | None:
    docs = retrieve_faq(question=question)
    if not docs:
        return None
    return docs[0].split("Answer: ")[-1]


def ingest():
    with open("data/clinic_info.json") as f:
        data = json.loads(f)

    docs, metas, ids = [], [], []
    i = 0

    def add(text, cat):
        nonlocal i
        if text := text.strip():
            docs.append(text)
            metas.append({"categories": cat})
            ids.append(f"doc_{i}")
            i += 1

    add(
        f"Clinic: {data['clinic_name']}, Phone: {data['phone']}, Address: {data['address']}",
        "general",
    )
    add(data["clinic_details"]["location_and_directions"], "location")
    add(f"Landmark: {data['clinic_details']['landmark']}", "location")
    add(data["clinic_details"]["parking_information"], "parking")
    add(
        f"Hours Mon-Fri: {data['clinic_details']['hours_of_operation']['monday_to_friday']}",
        "hours",
    )
    add(data["insurance_and_billing"]["accepted_insurance_providers"], "insurance")
    add(data["insurance_and_billing"]["payment_methods"], "payment")
    add(data["visit_preparation"]["first_visit_procedures"], "visit_prep")
    add(data["insurance_and_billing"]["billing_policies"], "billing")
    add(
        f"Accepted insurance: {data['insurance_and_billing']['accepted_insurance_providers']}",
        "insurance",
    )
    add(
        f"Payment methods: {data['insurance_and_billing']['payment_methods']}",
        "payment",
    )
    add(
        "Required documents: "
        + ", ".join(data["visit_preparation"]["required_documents"]),
        "visit_prep",
    )
    add(data["policies"]["cancellation_policy"], "policy")
    add(data["policies"]["covid_19_protocols"], "policy")

    collection.add(
        documents=docs,
        embeddings=embed_model.encode(docs).tolist(),
        metadatas=metas,
        ids=ids,
    )
    print("Clinic info ingested!")


ingest()
