from typing import Optional
from sqlalchemy.orm import Session
from app.repository.user_repository import UserRepository
from app.models.user import User, UserRole
from app.schemas.user import UserLogin
import logging
import base64

logger = logging.getLogger("bookstore")

class AuthService:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user with username and password"""
        logger.info(f"AuthService: Authenticating user: {username}")
        logger.debug(f"AuthService: Password length received: {len(password)}")
        
        # Get user from repository
        user = self.repository.verify_user_credentials(username, password)
        
        if user:
            logger.info(f"AuthService: User {username} authenticated successfully with role {user.role}")
            return user
        else:
            logger.warning(f"AuthService: Authentication failed for user {username}")
            return None
    
    def decode_basic_auth(self, authorization: str) -> Optional[tuple]:
        """Decode Basic Authorization header"""
        try:
            logger.debug("AuthService: Decoding Basic Auth header")
            if not authorization.startswith("Basic "):
                logger.warning("AuthService: Invalid auth header format - missing 'Basic' prefix")
                return None
            
            # Remove "Basic " prefix
            encoded_credentials = authorization[6:]
            
            # Decode base64
            try:
                decoded_credentials = base64.b64decode(encoded_credentials).decode('utf-8')
                logger.debug("AuthService: Successfully decoded Base64 credentials")
            except Exception as e:
                logger.error(f"AuthService: Failed to decode Base64 credentials: {str(e)}")
                return None
            
            # Split username and password
            if ':' not in decoded_credentials:
                logger.warning("AuthService: Invalid credentials format - missing separator")
                return None
                
            username, password = decoded_credentials.split(':', 1)
            logger.debug(f"AuthService: Successfully extracted username: {username}")
            return username, password
            
        except Exception as e:
            logger.error(f"AuthService: Error decoding basic auth: {str(e)}")
            return None
    
    def verify_admin_role(self, user: User) -> bool:
        """Check if user has admin role"""
        logger.debug(f"AuthService: Verifying admin role for user {user.username}")
        is_admin = user.role == UserRole.ADMIN
        if is_admin:
            logger.info(f"AuthService: User {user.username} has admin role")
        else:
            logger.warning(f"AuthService: User {user.username} is not an admin")
        return is_admin
    
    def verify_user_role(self, user: User) -> bool:
        """Check if user has user role or higher"""
        logger.debug(f"AuthService: Verifying user role for user {user.username}")
        has_access = user.role in [UserRole.USER, UserRole.ADMIN]
        if has_access:
            logger.info(f"AuthService: User {user.username} has sufficient privileges")
        else:
            logger.warning(f"AuthService: User {user.username} lacks sufficient privileges")
        return has_access 