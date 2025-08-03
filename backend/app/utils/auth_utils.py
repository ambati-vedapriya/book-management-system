from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.services.auth_service import AuthService
from app.models.user import User, UserRole
from app.exceptions.custom_exceptions import AuthenticationError, AuthorizationError
import logging

logger = logging.getLogger("bookstore")
security = HTTPBasic()

def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user
    """
    auth_service = AuthService(db)
    
    # Authenticate user
    user = auth_service.authenticate_user(credentials.username, credentials.password)
    
    if not user:
        logger.warning(f"Authentication failed for user: {credentials.username}")
        raise AuthenticationError("Invalid credentials")
    
    return user

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency to require admin role
    """
    if current_user.role != UserRole.ADMIN:
        logger.warning(f"Access denied for user {current_user.username} - admin required")
        raise AuthorizationError("Admin privileges required")
    
    return current_user

def require_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency to require user role or higher
    """
    if current_user.role not in [UserRole.USER, UserRole.ADMIN]:
        logger.warning(f"Access denied for user {current_user.username} - user role required")
        raise AuthorizationError("User privileges required")
    
    logger.info(f"User access granted for user: {current_user.username}")
    return current_user 