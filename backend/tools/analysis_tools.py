import json

from langchain_core.tools import tool
from database import database


def create_analysis_tools(customer_id):

    @tool
    def transaction_summary() -> str:
        """Summarize the customer's transactions by type."""

        with database() as connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT
                        t.transaction_type,
                        COUNT(*) AS transaction_count,
                        SUM(t.amount) AS total_amount
                    FROM transactions t
                    JOIN accounts a
                    ON a.id = t.account_id
                    WHERE a.customer_id=%s
                    GROUP BY t.transaction_type
                    """,
                    (customer_id,)
                )

                result = cursor.fetchall()

        return json.dumps(result, default=str)

    return [transaction_summary]