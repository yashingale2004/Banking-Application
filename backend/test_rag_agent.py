from agents.supervisor_agent import get_llm
from rag.retriever import retrieve_documents
from langchain_core.messages import SystemMessage, HumanMessage

# Step 1: Initialize Capgemini AI
llm = get_llm()

# Step 2: User question
question = "What is the account closure policy?"

# Step 3: Retrieve relevant documents
context = retrieve_documents(question)

print("\n========== RETRIEVED CONTEXT ==========")
print(context)

# Step 4: Send retrieved information to LLM
response = llm.invoke([
    SystemMessage(
        content="""
        You are a banking policy assistant.

        Answer the user's question using only
        the provided banking policy document.

        If the answer is unavailable, say so.

        Give a clear and concise answer.
        """
    ),
    HumanMessage(
        content=f"""
        Banking Policy:

        {context}

        Question:
        {question}
        """
    )
])

# Step 5: Inspect actual LLM response
print("\n========== LLM RESPONSE ==========")
print("Response object:", response)
print("Response content:", repr(response.content))
print("Response type:", type(response.content))