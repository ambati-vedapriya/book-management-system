from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
import logging
from passlib.hash import bcrypt

logger = logging.getLogger("bookstore")

class UserRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def _hash_password(self, password: str) -> str:
        hashed = bcrypt.hash(password)
        return hashed
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        try:
            result = bcrypt.verify(plain_password, hashed_password)
            if result:
                logger.debug("UserRepository: Password verification successful")
            else:
                logger.debug("UserRepository: Password verification failed")
            return result
        except Exception as e:
            logger.error(f"UserRepository: Error during password verification: {str(e)}")
            return False
    
    def create_user(self, user_data: UserCreate) -> User:
        try:
            user_dict = user_data.dict()
            logger.debug(f"UserRepository: Creating user with username: {user_dict['username']}")
            
            # Hash the password before storing
            user_dict['password'] = self._hash_password(user_dict['password'])
            
            db_user = User(**user_dict)
            self.db.add(db_user)
            self.db.commit()
            self.db.refresh(db_user)
            logger.info(f"UserRepository: Created user with ID: {db_user.id}")
            return db_user
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"UserRepository: Error creating user: {str(e)}")
            raise
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if user:
                logger.info(f"Retrieved user with ID: {user_id}")
            else:
                logger.warning(f"User with ID {user_id} not found")
            return user
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving user {user_id}: {str(e)}")
            raise
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        try:
            user = self.db.query(User).filter(User.username == username).first()
            if user:
                logger.info(f"Retrieved user with username: {username}")
            else:
                logger.warning(f"User with username {username} not found")
            return user
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving user by username {username}: {str(e)}")
            raise
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        try:
            user = self.db.query(User).filter(User.email == email).first()
            return user
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving user by email {email}: {str(e)}")
            raise
    
    def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        try:
            users = self.db.query(User).offset(skip).limit(limit).all()
            logger.info(f"Retrieved {len(users)} users")
            return users
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving users: {str(e)}")
            raise
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        try:
            db_user = self.get_user_by_id(user_id)
            if not db_user:
                return None
            
            update_data = user_data.dict(exclude_unset=True)
            
            # Hash password if it's being updated
            if 'password' in update_data:
                update_data['password'] = self._hash_password(update_data['password'])
            
            for field, value in update_data.items():
                setattr(db_user, field, value)
            
            self.db.commit()
            self.db.refresh(db_user)
            logger.info(f"Updated user with ID: {user_id}")
            return db_user
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Error updating user {user_id}: {str(e)}")
            raise
    
    def delete_user(self, user_id: int) -> bool:
        try:
            db_user = self.get_user_by_id(user_id)
            if not db_user:
                return False
            
            self.db.delete(db_user)
            self.db.commit()
            logger.info(f"Deleted user with ID: {user_id}")
            return True
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Error deleting user {user_id}: {str(e)}")
            raise
    
    def verify_user_credentials(self, username: str, password: str) -> Optional[User]:
        """Verify user credentials for authentication"""
        try:
            user = self.get_user_by_username(username)
            
            if not user:
                logger.warning(f"UserRepository: User not found: {username}")
                return None
            
        
            logger.debug(f"UserRepository: Found user {username}")
            logger.debug(f"UserRepository: Stored password hash: {user.password}")
            
            if self._verify_password(password, user.password):
                logger.info(f"UserRepository: User {username} authenticated successfully")
                return user
            else:
                logger.warning(f"UserRepository: Password verification failed for user {username}")
                return None
        except SQLAlchemyError as e:
            logger.error(f"UserRepository: Error verifying credentials for user {username}: {str(e)}")
            raise 