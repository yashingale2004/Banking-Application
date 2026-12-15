from langchain_core.tools import tool
from rag.retriever import retrieve_documents


@tool
def search_banking_policy(question: str) -> str:
    """Retrieve relevant text from uploaded banking policy documents."""

    return retrieve_documents(question)