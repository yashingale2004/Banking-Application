from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

from config import settings
from models.customer import (
    CustomerCreate,
    CustomerLogin,
    CustomerUpdate,
)
from services import customer_service


router = APIRouter(prefix="/api/customers", tags=["Customers"])

security = HTTPBearer()

serializer = URLSafeTimedSerializer(settings.APP_SECRET)


def get_current_customer(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    try:
        customer_id = serializer.loads(
            credentials.credentials,
            max_age=86400,
        )
        customer_service.get_customer(int(customer_id))
        return int(customer_id)

    except (BadSignature, SignatureExpired, ValueError, TypeError):
        raise HTTPException(401, "Invalid or expired token")


@router.post("/register")
def register(data: CustomerCreate):
    return customer_service.create_customer(data)


@router.post("/login")
def login(data: CustomerLogin):
    customer = customer_service.authenticate_customer(
        data.email,
        data.password,
    )

    token = serializer.dumps(customer["id"])

    return {
        "access_token": token,
        "token_type": "bearer",
        "customer_id": customer["id"],
    }


@router.get("/me")
def profile(customer_id: int = Depends(get_current_customer)):
    return customer_service.get_customer(customer_id)


@router.put("/me")
def update_profile(
    data: CustomerUpdate,
    customer_id: int = Depends(get_current_customer),
):
    return customer_service.update_customer(
        customer_id,
        data.name,
    )


@router.delete("/me")
def deactivate(
    customer_id: int = Depends(get_current_customer),
):
    return customer_service.deactivate_customer(customer_id)
