from langchain.agents import create_agent
from tools.loan_tools import create_loan_tools


def create_loan_agent(llm, customer_id):

    return create_agent(
        model=llm,
        tools=create_loan_tools(customer_id),
        system_prompt="""
        You are the Loan Agent.

        Responsibilities:
        - Explain available sample loan products.
        - Retrieve the customer's loan applications.
        - Calculate estimated EMI.

        Rules:
        - Always use tools for calculations.
        - Do not invent interest rates.
        - Clearly state that rates are illustrative.
        - Never claim that a loan is approved.
        """
    )