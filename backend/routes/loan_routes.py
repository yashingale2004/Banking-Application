from fastapi import APIRouter, Depends

from models.loan import LoanCreate, EMIRequest
from routes.customer_routes import get_current_customer
from services import loan_service


router = APIRouter(prefix="/api/loans", tags=["Loans"])


@router.get("/products")
def products():
    return loan_service.LOAN_PRODUCTS


@router.post("/emi")
def emi(data: EMIRequest):
    return loan_service.calculate_emi(
        data.principal,
        data.annual_rate,
        data.months,
    )


@router.post("")
def apply(
    data: LoanCreate,
    customer_id: int = Depends(get_current_customer),
):
    return loan_service.create_loan(customer_id, data)


@router.get("")
def applications(
    customer_id: int = Depends(get_current_customer),
):
    return loan_service.get_loans(customer_id)
