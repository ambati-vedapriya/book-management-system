from typing import List, Optional
from sqlalchemy.orm import Session
from app.repository.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.models.user import User
import logging

logger = logging.getLogger("bookstore")

class UserService:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)
    
    def create_user(self, user_data: UserCreate) -> UserResponse:
       
        # Check if username already exists
        existing_user = self.repository.get_user_by_username(user_data.username)
        if existing_user:
            logger.error(f"Username {user_data.username} already exists")
            raise ValueError("Username already exists")
        
        # Check if email already exists
        existing_email = self.repository.get_user_by_email(user_data.email)
        if existing_email:
            logger.error(f"Email {user_data.email} already exists")
            raise ValueError("Email already exists")
        
        user = self.repository.create_user(user_data)
        return UserResponse.from_orm(user)
    
    def get_user(self, user_id: int) -> Optional[UserResponse]:
        """Get user by ID"""
        user = self.repository.get_user_by_id(user_id)
        if user:
            return UserResponse.from_orm(user)
        return None
    
    def get_user_by_username(self, username: str) -> Optional[UserResponse]:
        """Get user by username"""
        logger.info(f"Retrieving user with username: {username}")
        user = self.repository.get_user_by_username(username)
        if user:
            return UserResponse.from_orm(user)
        return None
    
    def get_all_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        """Get all users with pagination"""
        logger.info(f"Retrieving users (skip: {skip}, limit: {limit})")
        users = self.repository.get_users(skip=skip, limit=limit)
        return [UserResponse.from_orm(user) for user in users]
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[UserResponse]:
        """Update a user"""
        logger.info(f"Updating user with ID: {user_id}")
        
        # Check if user exists
        existing_user = self.repository.get_user_by_id(user_id)
        if not existing_user:
            logger.warning(f"User with ID {user_id} not found for update")
            return None
        
        # Check if new username conflicts (if username is being updated)
        if user_data.username and user_data.username != existing_user.username:
            username_conflict = self.repository.get_user_by_username(user_data.username)
            if username_conflict:
                logger.error(f"Username {user_data.username} already exists")
                raise ValueError("Username already exists")
        
        # Check if new email conflicts (if email is being updated)
        if user_data.email and user_data.email != existing_user.email:
            email_conflict = self.repository.get_user_by_email(user_data.email)
            if email_conflict:
                logger.error(f"Email {user_data.email} already exists")
                raise ValueError("Email already exists")
        
        updated_user = self.repository.update_user(user_id, user_data)
        if updated_user:
            return UserResponse.from_orm(updated_user)
        return None
    
    def delete_user(self, user_id: int) -> bool:
        
        # Check if user exists
        existing_user = self.repository.get_user_by_id(user_id)
        if not existing_user:
            logger.warning(f"User with ID {user_id} not found for deletion")
            return False
        
        return self.repository.delete_user(user_id) 