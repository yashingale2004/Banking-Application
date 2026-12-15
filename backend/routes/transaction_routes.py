from fastapi import APIRouter, Depends

from models.transaction import TransactionCreate
from routes.customer_routes import get_current_customer
from services import transaction_service


router = APIRouter(
    prefix="/api/transactions",
    tags=["Transactions"],
)


@router.post("")
def transaction(
    data: TransactionCreate,
    customer_id: int = Depends(get_current_customer),
):
    return transaction_service.execute_transaction(
        customer_id=customer_id,
        transaction_type=data.transaction_type,
        amount=data.amount,
        source_account_id=data.source_account_id,
        target_account_id=data.target_account_id,
    )


@router.get("/{account_id}")
def history(
    account_id: int,
    customer_id: int = Depends(get_current_customer),
):
    return transaction_service.get_transaction_history(
        customer_id,
        account_id,
    )
