from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging
from passlib.hash import bcrypt
from app.models.user import User, UserRole
from app.config.base import Base
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logger = logging.getLogger("bookstore")

# Database configuration
DATABASE_URL = "sqlite:///./bookstore.db"

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False},
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# Create all tables and initialize admin user
def create_tables():
    Base.metadata.create_all(bind=engine)

    # Get admin credentials from environment
    admin_username = os.getenv("ADMIN_USERNAME")
    admin_password_raw = os.getenv("ADMIN_PASSWORD" )
    
  
    
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == admin_username).first()
        
        if not admin:
            admin_password = bcrypt.hash(admin_password_raw)

            admin = User(
                username=admin_username,
                password=admin_password,
                email="admin@bookstore.com",
                role=UserRole.ADMIN
            )
            db.add(admin)
            db.commit()
            
        else:
            logger.info(f"Admin user already exists with ID: {admin.id}")
    except Exception as e:
        logger.error(f"Error managing admin user: {str(e)}")
        db.rollback()
    finally:
        db.close()


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 