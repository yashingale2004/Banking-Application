import uuid
import chromadb

from config import settings
from rag.embeddings import generate_embedding


client = chromadb.PersistentClient(
    path=settings.CHROMA_PATH
)

collection = client.get_or_create_collection(
    name="banking_policies"
)


def store_documents(chunks, filename):
    if not chunks:
        raise ValueError("Document contains no readable text")

    if len(chunks) > 100:
        raise ValueError("Document is too large")

    ids = [str(uuid.uuid4()) for _ in chunks]

    embeddings = [
        generate_embedding(chunk)
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {"source": filename}
            for _ in chunks
        ],
    )

    return {
        "message": "Document indexed",
        "chunks": len(chunks),
    }
