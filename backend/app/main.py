import unittest
from pathlib import Path

from app.api.endpoints.imports_api import router as imports_router
from app.api.endpoints.user_api import router as user_router
from app.core.config import settings
from app.core.exceptions.import_exceptions import ImportValidationError
from app.core.exceptions.token_exceptions import InvalidAccessTokenError
from app.core.exceptions.user_exceptions import (
    EmailNotVerifiedError,
    InvalidCredentialsError,
    InvalidVerificationTokenError,
    UserAlreadyExistsError,
)
from app.core.models.base import Base

# Imported to register the model with SQLAlchemy metadata.
from app.core.models.investment_transaction import InvestmentTransaction  # noqa: F401
from app.core.models.transaction import Transaction  # noqa: F401
from app.core.models.transaction_details import TransactionDetails  # noqa: F401
from app.core.models.transaction_import import TransactionImport  # noqa: F401
from app.infrastructure.database import engine
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(
    title="Personal Finance Dashboard",
    description="API for managing personal finances",
    version="0.1.0",
)


@app.exception_handler(InvalidVerificationTokenError)
async def invalid_verification_token_handler(
    request: Request,
    exc: InvalidVerificationTokenError,
) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={"detail": "The verification token is invalid or has expired."},
    )


@app.exception_handler(InvalidCredentialsError)
async def invalid_credentials_handler(
    request: Request,
    exc: InvalidCredentialsError,
) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"detail": "The username or password is incorrect."},
    )


@app.exception_handler(InvalidAccessTokenError)
async def invalid_access_token_handler(
    request: Request,
    exc: InvalidAccessTokenError,
) -> JSONResponse:
    return JSONResponse(status_code=401, message="Invalid or expired access token.")


@app.exception_handler(EmailNotVerifiedError)
async def email_not_verified_handler(
    request: Request,
    exc: EmailNotVerifiedError,
) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"detail": "Please verify your email address before signing in."},
    )


@app.exception_handler(ImportValidationError)
async def import_validation_error_handler(
    request: Request,
    exc: ImportValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.message,
            "field": exc.field,
            "row_number": exc.row_number,
        },
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)},
    )


@app.exception_handler(UserAlreadyExistsError)
async def user_already_exists_handler(
    request: Request,
    exc: UserAlreadyExistsError,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "A user with this username or email already exists."},
    )


@app.on_event("startup")
def initialize_application() -> None:
    Base.metadata.create_all(bind=engine)

    if not settings.run_unittests_on_startup:
        return

    backend_directory = Path(__file__).resolve().parent.parent
    tests_directory = backend_directory / "tests"
    suite = unittest.defaultTestLoader.discover(
        start_dir=str(tests_directory),
        top_level_dir=str(backend_directory),
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    if not result.wasSuccessful():
        raise RuntimeError("Unit tests failed during application startup")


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
