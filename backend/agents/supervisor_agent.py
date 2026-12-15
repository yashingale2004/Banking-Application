import json
import re

from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI

from config import settings

from agents.account_agent import create_account_agent
from agents.transaction_agent import create_transaction_agent
from agents.loan_agent import create_loan_agent
from agents.rag_agent import run_rag_agent
from agents.analysis_agent import create_analysis_agent


class BankingState(TypedDict):
    question: str
    customer_id: int
    route: str
    answer: str


def get_llm():

    return ChatOpenAI(
        model=settings.GENAI_MODEL,
        api_key=settings.GENAI_API_KEY,
        base_url=settings.GENAI_BASE_URL,
        temperature=0
    )


def extract_text(message):

    content = message.content

    if isinstance(content, str):
        return content

    return str(content)


def run_specialist(agent, question):

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config={"recursion_limit": 12}
    )

    return extract_text(result["messages"][-1])


def create_banking_graph():

    llm = get_llm()

    def supervisor(state: BankingState):

        prompt = f"""
        You are the Supervisor Agent for a banking application.

        Classify this customer request.

        Available agents:
        account
        transaction
        loan
        rag
        analysis

        Routing rules:
        - Account details and balances: account
        - Deposits, withdrawals, transfers, history: transaction
        - Loans and EMI: loan
        - Banking policies and uploaded documents: rag
        - Transaction summaries and spending analysis: analysis

        Return ONLY JSON:
        {{"agent": "account"}}

        Customer request:
        {state["question"]}
        """

        response = llm.invoke(prompt)

        raw = extract_text(response)

        raw = re.sub(
            r"^```(?:json)?|```$",
            "",
            raw.strip()
        ).strip()

        try:
            selected = json.loads(raw)["agent"]

        except (ValueError, KeyError, TypeError):
            selected = "account"

        allowed = {
            "account",
            "transaction",
            "loan",
            "rag",
            "analysis"
        }

        if selected not in allowed:
            selected = "account"

        return {"route": selected}

    def account_node(state):

        agent = create_account_agent(
            llm,
            state["customer_id"]
        )

        return {
            "answer": run_specialist(
                agent,
                state["question"]
            )
        }

    def transaction_node(state):

        agent = create_transaction_agent(
            llm,
            state["customer_id"]
        )

        return {
            "answer": run_specialist(
                agent,
                state["question"]
            )
        }

    def loan_node(state):

        agent = create_loan_agent(
            llm,
            state["customer_id"]
        )

        return {
            "answer": run_specialist(
                agent,
                state["question"]
            )
        }

    def rag_node(state):

        print("\n========== SUPERVISOR -> RAG ==========")

        answer = run_rag_agent(
            llm,
            state["question"]
        )

        print("RAG returned:", repr(answer))

        return {
            "answer": answer
        }

    def analysis_node(state):

        agent = create_analysis_agent(
            llm,
            state["customer_id"]
        )

        return {
            "answer": run_specialist(
                agent,
                state["question"]
            )
        }

    workflow = StateGraph(BankingState)

    workflow.add_node("supervisor", supervisor)
    workflow.add_node("account", account_node)
    workflow.add_node("transaction", transaction_node)
    workflow.add_node("loan", loan_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("analysis", analysis_node)

    workflow.add_edge(START, "supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        lambda state: state["route"],
        {
            "account": "account",
            "transaction": "transaction",
            "loan": "loan",
            "rag": "rag",
            "analysis": "analysis"
        }
    )

    for agent_name in [
        "account",
        "transaction",
        "loan",
        "rag",
        "analysis"
    ]:
        workflow.add_edge(agent_name, END)

    return workflow.compile()


banking_graph = create_banking_graph()


def ask_banking_assistant(customer_id, question):

    result = banking_graph.invoke(
        {
            "question": question,
            "customer_id": customer_id,
            "route": "",
            "answer": ""
        }
    )

    return {
        "agent": result["route"],
        "answer": result["answer"]
    }