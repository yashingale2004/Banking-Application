from langchain.agents import create_agent
from tools.account_tools import create_account_tools


def create_account_agent(llm, customer_id):

    return create_agent(
        model=llm,
        tools=create_account_tools(customer_id),
        system_prompt="""
        You are the Account Agent for a simulated banking app.

        Responsibilities:
        - Retrieve customer accounts.
        - Retrieve account details.
        - Check account balances.

        Rules:
        - Always use tools for account facts.
        - Never invent account information.
        - Only access the authenticated customer's accounts.
        - Do not execute transactions.
        """
    )