from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from pydantic import ValidationError as PydanticValidationError
import logging

from .custom_exceptions import (
    BookNotFoundError,
    UserNotFoundError,
    AuthenticationError,
    AuthorizationError,
    ValidationError,
    DuplicateEntryError,
    DatabaseError,
    BookstoreBaseException
)

logger = logging.getLogger("bookstore")

def setup_exception_handlers(app: FastAPI):
    """Setup exception handlers for the FastAPI application"""
    
    @app.exception_handler(BookNotFoundError)
    async def book_not_found_handler(request: Request, exc: BookNotFoundError):
        logger.warning(f"Book not found: {exc}")
        return JSONResponse(
            status_code=404,
            content={"error": "Book not found", "detail": str(exc)}
        )
    
    @app.exception_handler(UserNotFoundError)
    async def user_not_found_handler(request: Request, exc: UserNotFoundError):
        logger.warning(f"User not found: {exc}")
        return JSONResponse(
            status_code=404,
            content={"error": "User not found", "detail": str(exc)}
        )
    
    @app.exception_handler(AuthenticationError)
    async def authentication_error_handler(request: Request, exc: AuthenticationError):
        logger.warning(f"Authentication error: {exc}")
        return JSONResponse(
            status_code=401,
            content={"error": "Authentication failed", "detail": str(exc)},
            headers={"WWW-Authenticate": "Basic"}
        )
    
    @app.exception_handler(AuthorizationError)
    async def authorization_error_handler(request: Request, exc: AuthorizationError):
        logger.warning(f"Authorization error: {exc}")
        return JSONResponse(
            status_code=403,
            content={"error": "Forbidden", "detail": str(exc)}
        )
    
    @app.exception_handler(DuplicateEntryError)
    async def duplicate_entry_handler(request: Request, exc: DuplicateEntryError):
        logger.warning(f"Duplicate entry error: {exc}")
        return JSONResponse(
            status_code=409,
            content={"error": "Conflict", "detail": str(exc)}
        )
    
    @app.exception_handler(ValidationError)
    async def validation_error_handler(request: Request, exc: ValidationError):
        logger.warning(f"Validation error: {exc}")
        return JSONResponse(
            status_code=422,
            content={"error": "Validation failed", "detail": str(exc)}
        )
    
    @app.exception_handler(RequestValidationError)
    async def request_validation_error_handler(request: Request, exc: RequestValidationError):
        logger.warning(f"Request validation error: {exc}")
        return JSONResponse(
            status_code=422,
            content={"error": "Validation failed", "detail": exc.errors()}
        )
    
    @app.exception_handler(PydanticValidationError)
    async def pydantic_validation_error_handler(request: Request, exc: PydanticValidationError):
        logger.warning(f"Pydantic validation error: {exc}")
        return JSONResponse(
            status_code=422,
            content={"error": "Validation failed", "detail": exc.errors()}
        )
    
    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        logger.error(f"Database integrity error: {exc}")
        return JSONResponse(
            status_code=409,
            content={"error": "Database constraint violation", "detail": "The operation violates database constraints"}
        )
    
    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
        logger.error(f"Database error: {exc}")
        return JSONResponse(
            status_code=500,
            content={"error": "Database error", "detail": "An error occurred while processing your request"}
        )
    
    @app.exception_handler(BookstoreBaseException)
    async def bookstore_base_exception_handler(request: Request, exc: BookstoreBaseException):
        logger.error(f"Bookstore application error: {exc}")
        return JSONResponse(
            status_code=500,
            content={"error": "Application error", "detail": str(exc)}
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unexpected error: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error", "detail": "An unexpected error occurred"}
        ) 