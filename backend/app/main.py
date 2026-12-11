from app.api.endpoints.imports_api import router as imports_router
from app.api.endpoints.user_api import router as user_router
from app.core.models.base import Base

# Imported to register the model with SQLAlchemy metadata.
from app.core.models.investment_transaction import InvestmentTransaction  # noqa: F401
from app.core.models.transaction import Transaction  # noqa: F401
from app.core.models.transaction_details import TransactionDetails  # noqa: F401
from app.core.models.transaction_import import TransactionImport  # noqa: F401
from app.infrastructure.database import engine
from fastapi import FastAPI

app = FastAPI(
    title="Personal Finance Dashboard",
    description="API for managing personal finances",
    version="0.1.0",
)


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "Personal Finance Dashboard API"}


from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)

app.include_router(imports_router)
app.include_router(user_router)
