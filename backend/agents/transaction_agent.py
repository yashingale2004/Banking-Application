from langchain.agents import create_agent
from tools.transaction_tools import create_transaction_tools


def create_transaction_agent(llm, customer_id):

    return create_agent(
        model=llm,
        tools=create_transaction_tools(customer_id),
        system_prompt="""
        You are the Transaction Agent.

        Responsibilities:
        - Retrieve transaction history.
        - Prepare simulated deposits.
        - Prepare simulated withdrawals.
        - Prepare simulated transfers.

        Rules:
        - Never invent transactions.
        - Never claim a prepared transaction has completed.
        - All money-changing operations require confirmation
          through the application's transaction form.
        - Use tools to retrieve transaction facts.
        - Never access another customer's accounts.
        """
    )