import json

from langchain_core.tools import tool
from services.loan_service import (
    get_loans,
    calculate_emi,
    LOAN_PRODUCTS
)


def create_loan_tools(customer_id):

    @tool
    def loan_products() -> str:
        """List sample banking loan products and interest rates."""

        return json.dumps(LOAN_PRODUCTS)

    @tool
    def my_loan_applications() -> str:
        """Retrieve loan applications belonging to this customer."""

        return json.dumps(
            get_loans(customer_id),
            default=str
        )

    @tool
    def calculate_loan_emi(
        principal: float,
        annual_rate: float,
        months: int
    ) -> str:
        """Calculate estimated EMI using principal, annual rate and months."""

        return json.dumps(
            calculate_emi(
                principal,
                annual_rate,
                months
            )
        )

    return [
        loan_products,
        my_loan_applications,
        calculate_loan_emi
    ]