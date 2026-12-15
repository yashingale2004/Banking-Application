from fastapi import APIRouter, Depends

from models.account import AccountCreate, AccountUpdate
from routes.customer_routes import get_current_customer
from services import account_service


router = APIRouter(prefix="/api/accounts", tags=["Accounts"])


@router.post("")
def create(
    data: AccountCreate,
    customer_id: int = Depends(get_current_customer),
):
    return account_service.create_account(
        customer_id,
        data.account_type,
    )


@router.get("")
def list_accounts(
    customer_id: int = Depends(get_current_customer),
):
    return account_service.get_accounts(customer_id)


@router.get("/{account_id}")
def details(
    account_id: int,
    customer_id: int = Depends(get_current_customer),
):
    return account_service.get_account(
        customer_id,
        account_id,
    )


@router.put("/{account_id}")
def update(
    account_id: int,
    data: AccountUpdate,
    customer_id: int = Depends(get_current_customer),
):
    return account_service.update_account(
        customer_id,
        account_id,
        data.account_type,
    )


@router.delete("/{account_id}")
def close(
    account_id: int,
    customer_id: int = Depends(get_current_customer),
):
    return account_service.close_account(
        customer_id,
        account_id,
    )
