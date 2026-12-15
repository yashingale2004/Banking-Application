from rag.vector_store import collection
from rag.retriever import retrieve_documents

print("Total stored chunks:", collection.count())

question = "What is the account closure policy?"

print("\nRetrieved documents:")
print(retrieve_documents(question))