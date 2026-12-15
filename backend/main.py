from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import initialize_database

from routes.customer_routes import router as customer_router
from routes.account_routes import router as account_router
from routes.transaction_routes import router as transaction_router
from routes.loan_routes import router as loan_router
from routes.chat_routes import router as chat_router
from routes.document_routes import router as document_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    initialize_database()

    yield


app = FastAPI(
    title="AI Banking Multi-Agent System",
    description="FastAPI + TiDB + Capgemini AI + LangGraph + RAG",
    version="1.0.0",
    lifespan=lifespan
)


allowed_origins = [
    origin.strip().rstrip("/")
    for origin in settings.FRONTEND_URL.split(",")
    if origin.strip()
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"]
)


app.include_router(customer_router)
app.include_router(account_router)
app.include_router(transaction_router)
app.include_router(loan_router)
app.include_router(chat_router)
app.include_router(document_router)


@app.get("/")
def home():

    return {
        "message": "AI Banking Backend Running",
        "status": "healthy"
    }


@app.get("/health")
def health():

    return {"status": "ok"}