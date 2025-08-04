from typing import List, Optional
from sqlalchemy.orm import Session
from app.repository.user import UserRepository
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
            raise ValueError("Username already exists")
        
        # Check if email already exists
        existing_email = self.repository.get_user_by_email(user_data.email)
        if existing_email:
            raise ValueError("Email already exists")
        
        user = self.repository.create_user(user_data)
        return UserResponse.model_validate(user)
    
    def get_user(self, user_id: int) -> Optional[UserResponse]:
        user = self.repository.get_user_by_id(user_id)
        if user:
            return UserResponse.model_validate(user)
        return None
    
    def get_user_by_username(self, username: str) -> Optional[UserResponse]:
        user = self.repository.get_user_by_username(username)
        if user:
            return UserResponse.model_validate(user)
        return None
    
    def get_all_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        users = self.repository.get_users(skip=skip, limit=limit)
        return [UserResponse.model_validate(user) for user in users]
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[UserResponse]:   
    # Check if user exists
        existing_user = self.repository.get_user_by_id(user_id)
        if not existing_user:
            return None
        
        # Check if new username conflicts (if username is being updated)
        if user_data.username and user_data.username != existing_user.username:
            username_conflict = self.repository.get_user_by_username(user_data.username)
            if username_conflict:
                raise ValueError("Username already exists")
        
        # Check if new email conflicts (if email is being updated)
        if user_data.email and user_data.email != existing_user.email:
            email_conflict = self.repository.get_user_by_email(user_data.email)
            if email_conflict:
                raise ValueError("Email already exists")
        
        updated_user = self.repository.update_user(user_id, user_data)
        if updated_user:
            return UserResponse.model_validate(updated_user)
        return None
    
    def delete_user(self, user_id: int) -> bool:
        # Check if user exists
        existing_user = self.repository.get_user_by_id(user_id)
        if not existing_user:
            return False
        
        return self.repository.delete_user(user_id) 