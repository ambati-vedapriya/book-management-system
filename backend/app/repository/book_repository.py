from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional
from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate
import logging

logger = logging.getLogger("bookstore")

class BookRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_book(self,book_data:BookCreate)->Book:
        try:
            db_book=Book(**book_data.dict())
            self.db.add(db_book)
            self.db.commit()
            self.db.refresh(db_book)
            logger.info(f"Created book with ID: {db_book.id}")

            return db_book
        except SQLAlchemyError as e:
            self.db.roolback()
            logger.error(f"Error creating book: {str(e)}")
            raise

    def get_book_by_id(self,book_id:int)->Optional[Book]:
        try:
            book=self.db.query(Book).filter(Book.id == book_id).first()
            if book:
                logger.info(f"Retrieved book with ID: {book_id}")
            else:
                logger.warning(f"Book with ID {book_id} not found")
            return book
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving book {book_id}: {str(e)}")
            raise

    def get_books(self,skip:int =0,limit:int=100)->List[Book]:
        try:
            book=self.db.query(Book).offset(skip).limit(limit).all()
            return book
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving books: {str(e)}")
            raise

    def update_book(self, book_id:int, book_data:BookUpdate)->Optional[Book]:
        try:
            db_book=self.get_book_by_id(book_id)
            if not db_book:
                return None
            
            update_data=book_data.dict(exclude_unset=True)
            for field,value in update_data.items():
                setattr(db_book,field,value)
            self.db.commit()
            self.db.refresh(db_book)
            logger.info(f"Updated book with ID: {book_id}")
            return db_book
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Error updating book {book_id}: {str(e)}")
            raise


    def delete_book(self,book_id:int)->bool:
        try:
            db_book = self.get_book_by_id(book_id)
            if not db_book:
                return False
            
            self.db.delete(db_book)
            self.db.commit()
            logger.info(f"Deleted book with ID: {book_id}")
            return True
        except SQLAlchemyError as e:
            self.db.roolback()
            logger.error(f"Error deleting book {book_id}: {str(e)}")
            raise
    





        




