from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn

from app.config.database import create_tables, get_db
from app.config.logging_config import setup_logging
from app.routes import book_router, user_router
from app.exceptions import setup_exception_handlers
from app.services.user_service import UserService
from app.schemas.user import UserCreate
from app.models.user import UserRole
import logging

# Setup logging first
logger = setup_logging()

# Create FastAPI application
app = FastAPI(
    title="Bookstore API",
    description="A comprehensive book management API with user authentication",
    docs_url="/docs",
)

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup exception handlers
setup_exception_handlers(app)

# Include routers
app.include_router(book_router, prefix="/api/v1")
app.include_router(user_router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    """Initialize database and create default admin user"""
    logger.info("Starting up Bookstore API...")
    
    # Create database tables
    create_tables()
    logger.info("Database tables created successfully")
    

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Bookstore API...")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Bookstore API",
        "docs": "/docs",
        
    }


if __name__ == "__main__":
    logger.info("Starting Bookstore API server...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
