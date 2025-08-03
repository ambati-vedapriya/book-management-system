from typing import List, Optional
from sqlalchemy.orm import Session

import logging
from app.repository.book_repository import BookRepository
from app.schemas.book import BookCreate, BookResponse, BookUpdate

logger=logging.getLogger("bookstore")


class BookService:
    def __init__(self,db:Session):
        self.repository= BookRepository(db)
    
    
    def  create_book(self,book_data:BookCreate)-> BookResponse:
        book=self.repository.create_book(book_data)

        # from_orm Converts a SQLAlchemy model instance (book) into a Pydantic model instance (BookResponse).
        return BookResponse.from_orm(book)
    
    def get_book(self, book_id: int) -> Optional[BookResponse]:
        book = self.repository.get_book_by_id(book_id)
        if book:
            return BookResponse.from_orm(book)
        return None
    
    def get_all_books(self, skip: int = 0, limit: int = 100) -> List[BookResponse]:
        books = self.repository.get_books(skip=skip, limit=limit)
        return [BookResponse.from_orm(book) for book in books]
    

    def update_book(self,book_id:int,book_data:BookUpdate)->Optional[BookResponse]:
        existing_book=self.repository.get_book_by_id(book_id)
        if not existing_book:
            logger.warning(f"Book with ID {book_id} not found for update")
            return None
        update_book=self.repository.update_book(book_id,book_data)
        if update_book:
            return BookResponse.from_orm(update_book)
        return None
    
    def delete_book(self,book_id:int)->bool:
        existing_book= self.repository.get_book_by_id(book_id)
        if not existing_book:
            return None
        
        return self.repository.delete_book(book_id)
