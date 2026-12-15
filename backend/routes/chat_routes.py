from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from routes.customer_routes import get_current_customer
from agents.supervisor_agent import ask_banking_assistant


router = APIRouter(prefix="/api/chat", tags=["AI Chat"])


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@router.post("")
def chat(
    request: ChatRequest,
    customer_id: int = Depends(get_current_customer)
):

    return ask_banking_assistant(
        customer_id,
        request.question
    )