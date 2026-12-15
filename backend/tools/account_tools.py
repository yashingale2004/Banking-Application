import json

from langchain_core.tools import tool
from services.account_service import (
    get_accounts,
    get_account
)


def create_account_tools(customer_id):

    @tool
    def list_my_accounts() -> str:
        """Retrieve the authenticated customer's accounts and balances."""

        result = get_accounts(customer_id)

        return json.dumps(result, default=str)

    @tool
    def account_details(account_id: int) -> str:
        """Retrieve details of an account owned by this customer."""

        result = get_account(customer_id, account_id)

        return json.dumps(result, default=str)

    return [
        list_my_accounts,
        account_details
    ]