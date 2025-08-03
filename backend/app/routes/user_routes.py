from app.services.auth_service import AuthService
from fastapi import APIRouter, Depends, HTTPException, Query,Header
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.utils.auth_utils import require_admin, require_user
from app.models.user import User
from app.exceptions.custom_exceptions import AuthenticationError, UserNotFoundError, DuplicateEntryError
import logging
from app.exceptions.custom_exceptions import AuthorizationError


logger = logging.getLogger("bookstore")

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/login", response_model=UserResponse)
def login(
    authorization: str = Header(None, alias="Authorization"),  
    db: Session = Depends(get_db)
):
    """Login endpoint for user authentication"""
    
    if not authorization:
        logger.warning("No authorization header provided")
        raise AuthenticationError("Authorization header is required")
    
    auth_service = AuthService(db)
    credentials = auth_service.decode_basic_auth(authorization)
    
    if not credentials:
        logger.warning("Failed to decode authorization header")
        raise AuthenticationError("Invalid authorization header format")
        
    logger.info(f"Login attempt for user: {credentials[0]}")
    
    # Authenticate user
    user = auth_service.authenticate_user(credentials[0], credentials[1])
    
    if not user:
        logger.warning(f"Login failed for user: {credentials[0]}")
        raise AuthenticationError("Invalid username or password")
    
    logger.info(f"Login successful for user: {credentials[0]}")
    return user

@router.post("/", response_model=UserResponse, status_code=201)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # Only admin can create users
):
    user_service = UserService(db)
    
    try:
        return user_service.create_user(user_data)
    except ValueError as e:
        if "Username already exists" in str(e):
            raise DuplicateEntryError("username", user_data.username)
        elif "Email already exists" in str(e):
            raise DuplicateEntryError("email", user_data.email)
        else:
            raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[UserResponse])
def get_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of users to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # Only admin can list all users
):
    """Get all users with pagination (Admin only)"""
    logger.info(f"Admin {current_user.username} retrieving users (skip: {skip}, limit: {limit})")
    user_service = UserService(db)
    return user_service.get_all_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # Only admin can get other users
):
    
    user_service = UserService(db)
    user = user_service.get_user(user_id)
    
    if not user:
        raise UserNotFoundError(str(user_id))
    
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # Only admin can update other users
):
    
    user_service = UserService(db)
    
    try:
        updated_user = user_service.update_user(user_id, user_data)
        if not updated_user:
            raise UserNotFoundError(str(user_id))
        return updated_user
    except ValueError as e:
        if "Username already exists" in str(e):
            raise DuplicateEntryError("username", user_data.username)
        elif "Email already exists" in str(e):
            raise DuplicateEntryError("email", user_data.email)
        else:
            raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # Only admin can delete users
):
   
    # Prevent admin from deleting themselves
    if user_id == current_user.id:
        raise AuthorizationError("Cannot delete your own account")
    
    user_service = UserService(db)
    deleted = user_service.delete_user(user_id)
    
    if not deleted:
        raise UserNotFoundError(str(user_id))
 