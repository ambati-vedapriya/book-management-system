import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config.database import Base, get_db
from app.models.user import UserRole
from app.models import user ,book  # Import all models
from app.schemas.user import UserCreate
from app.services.user import UserService
from main import app
import base64

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_bookstore.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def db_engine():
    """Create test database engine and tables"""
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create test database session with transaction rollback"""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client(db_session):
    """Create test client with database session override"""
    def override_get_db_with_session():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db_with_session
    
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture(scope="function")
def admin_user(db_session):
    """Create admin user for testing"""
    user_service = UserService(db_session)
    admin_data = UserCreate(
        username="testadmin",
        email="testadmin@example.com",
        password="testpass123",
        role=UserRole.ADMIN
    )
    return user_service.create_user(admin_data)

@pytest.fixture(scope="function")
def regular_user(db_session):
    """Create regular user for testing"""
    user_service = UserService(db_session)
    user_data = UserCreate(
        username="testuser",
        email="testuser@example.com",
        password="testpass123",
        role=UserRole.USER
    )
    return user_service.create_user(user_data)

@pytest.fixture(scope="function")
def admin_auth_headers():
    """Create authentication headers for admin user"""
    credentials = base64.b64encode(b"testadmin:testpass123").decode()
    return {"Authorization": f"Basic {credentials}"}

@pytest.fixture(scope="function")
def user_auth_headers():
    """Create authentication headers for regular user"""
    credentials = base64.b64encode(b"testuser:testpass123").decode()
    return {"Authorization": f"Basic {credentials}"} 