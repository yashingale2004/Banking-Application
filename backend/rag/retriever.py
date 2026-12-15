from rag.vector_store import collection
from rag.embeddings import generate_embedding


def retrieve_documents(question):

    if collection.count() == 0:
        return "No banking policy documents uploaded."

    query_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(3, collection.count()),
        include=["documents", "metadatas"]
    )

    passages = []

    for document, metadata in zip(
        results["documents"][0],
        results["metadatas"][0]
    ):
        passages.append(
            f"Source: {metadata['source']}\n{document}"
        )

    return "\n\n".join(passages)