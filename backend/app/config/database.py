from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging
from passlib.hash import bcrypt
from app.models.user import User, UserRole
from app.config.base import Base

# Configure logging
logger = logging.getLogger("bookstore")

# Database configuration
DATABASE_URL = "sqlite:///./bookstore.db"

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False},
    echo=True  # Set to False in production
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# Create all tables and initialize admin user
def create_tables():
    
    logger.info("Creating database tables...")
    # Create tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
    
    # Create admin user if it doesn't exist
    db = SessionLocal()
    try:
        logger.info("Checking if admin user exists...")
        admin = db.query(User).filter(User.username == "admin").first()
        
        if not admin:
            logger.info("Admin user not found. Creating default admin user...")
            # Use bcrypt directly to ensure consistent hashing
            admin_password = bcrypt.hash("admin123")
            logger.debug(f"Generated password hash: {admin_password}")
            
            admin = User(
                username="admin",
                password=admin_password,
                email="admin@bookstore.com",
                role=UserRole.ADMIN
            )
            db.add(admin)
            db.commit()
            logger.info("Created default admin user (username: admin, password: admin123)")
            
            # Verify admin was created
            admin_check = db.query(User).filter(User.username == "admin").first()
            if admin_check:
                logger.info(f"Verified admin user exists with ID: {admin_check.id}")
                logger.debug(f"Admin password hash: {admin_check.password}")
            else:
                logger.error("Failed to verify admin user creation!")
        else:
            logger.info(f"Admin user already exists with ID: {admin.id}")
            logger.debug(f"Existing admin password hash: {admin.password}")
    except Exception as e:
        logger.error(f"Error managing admin user: {str(e)}")
        db.rollback()
    finally:
        db.close()

# Function to verify admin exists
def verify_admin_exists():
    db = SessionLocal()
    try:
        logger.info("Verifying admin user exists...")
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            logger.info(f"Found admin user with ID: {admin.id}")
            logger.debug(f"Admin user details: username={admin.username}, email={admin.email}, role={admin.role}")
            logger.debug(f"Admin password hash: {admin.password}")
            return True
        else:
            logger.warning("Admin user not found in database!")
            return False
    except Exception as e:
        logger.error(f"Error verifying admin user: {str(e)}")
        return False
    finally:
        db.close()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 