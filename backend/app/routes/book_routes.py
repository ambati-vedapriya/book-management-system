from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.config.database import get_db
from app.services.book_service import BookService
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.utils.auth_utils import require_admin, require_user
from app.models.user import User
from app.exceptions.custom_exceptions import BookNotFoundError
import logging


logger=logging.getLogger("bookstore")
router=APIRouter(prefix="/books",tags=["books"])

@router.post("/",response_model=BookResponse,status_code=201)
def create_book(
        book_data:BookCreate,
        db:Session=Depends(get_db),
        current_user :User =Depends(require_admin)):
        
    logger.info(f"Admin {current_user.username} creating new book: {book_data.title}")

    book_service=BookService(db)
    return book_service.create_book(book_data)

@router.get("/",response_model=List[BookResponse])
def get_books(
    skip:int=Query(0,ge=0,description="Number of books to skip"),
    limit:int=Query(100,ge=1,le=1000,description="Number of books to return"),
    db:Session=Depends(get_db),
    current_user: User = Depends(require_user)  
):
    logger.info(f"User {current_user.username} retrieving books (skip: {skip}, limit: {limit})")
    book_service=BookService(db)
    return book_service.get_all_books(skip=skip,limit=limit)

@router.get("/{book_id}", response_model=BookResponse)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user)  # Any authenticated user can read
):
    logger.info(f"User {current_user.username} retrieving book with ID: {book_id}")
    book_service = BookService(db)
    book = book_service.get_book(book_id)
    
    if not book:
        raise BookNotFoundError(book_id)
    
    return book


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    book_data: BookUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  
):
    # Update a book (Admin only)
    logger.info(f"Admin {current_user.username} updating book with ID: {book_id}")
    book_service = BookService(db)
    updated_book = book_service.update_book(book_id, book_data)
    
    if not updated_book:
        raise BookNotFoundError(book_id)
    
    return updated_book

@router.delete("/{book_id}", status_code=204)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # Only admin can delete books
):
    """Delete a book (Admin only)"""
    logger.info(f"Admin {current_user.username} deleting book with ID: {book_id}")
    book_service = BookService(db)
    deleted = book_service.delete_book(book_id)
    
    if not deleted:
        raise BookNotFoundError(book_id)
