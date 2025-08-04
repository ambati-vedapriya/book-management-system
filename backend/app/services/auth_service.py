from typing import Optional
from sqlalchemy.orm import Session
from app.repository.user import UserRepository
from app.models.user import User, UserRole
from app.schemas.user import UserLogin
import logging
import base64

logger = logging.getLogger("bookstore")

class AuthService:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        user = self.repository.verify_user_credentials(username, password)
        
        if user:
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
            except Exception as e:
                logger.error(f"AuthService: Failed to decode Base64 credentials: {str(e)}")
                return None
            
            # Split username and password
            if ':' not in decoded_credentials:
                logger.warning("AuthService: Invalid credentials format - missing separator")
                return None
                
            username, password = decoded_credentials.split(':', 1)
            return username, password
            
        except Exception as e:
            return None
    
