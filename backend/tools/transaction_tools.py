import json
from decimal import Decimal

from langchain_core.tools import tool
from services.transaction_service import get_transaction_history
from services.account_service import get_account


def create_transaction_tools(customer_id):

    @tool
    def transaction_history(account_id: int) -> str:
        """Retrieve transaction history for a customer-owned account."""

        result = get_transaction_history(
            customer_id,
            account_id
        )

        return json.dumps(result, default=str)

    @tool
    def prepare_transaction(
        transaction_type: str,
        amount: float,
        source_account_id: int = 0,
        target_account_id: int = 0
    ) -> str:
        """Prepare a simulated deposit, withdrawal or transfer for user confirmation."""

        if transaction_type not in (
            "deposit", "withdraw", "transfer"
        ):
            return "Invalid transaction type"

        try:
            value = Decimal(str(amount))

            if not value.is_finite() or value <= 0:
                return "Amount must be positive"

            if transaction_type in ("withdraw", "transfer"):
                get_account(customer_id, source_account_id)

            if transaction_type in ("deposit", "transfer"):
                get_account(customer_id, target_account_id)

            return json.dumps({
                "status": "requires_confirmation",
                "transaction_type": transaction_type,
                "amount": str(value),
                "source_account_id": source_account_id or None,
                "target_account_id": target_account_id or None,
                "message": "Use the transaction form to confirm and execute."
            })

        except Exception:
            return "Unable to prepare transaction. Verify the account IDs and amount."

    return [
        transaction_history,
        prepare_transaction
    ]