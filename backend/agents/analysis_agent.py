from langchain.agents import create_agent
from tools.analysis_tools import create_analysis_tools


def create_analysis_agent(llm, customer_id):

    return create_agent(
        model=llm,
        tools=create_analysis_tools(customer_id),
        system_prompt="""
        You are the Banking Analysis Agent.

        Responsibilities:
        - Summarize customer transactions.
        - Explain deposit and withdrawal totals.
        - Provide simple financial insights.

        Rules:
        - Use tools for all financial figures.
        - Do not invent transaction categories.
        - Only analyze authenticated customer data.
        - Do not provide personalized investment advice.
        """
    )