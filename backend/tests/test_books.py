import pytest
from fastapi.testclient import TestClient
from main import app
from app.schemas.book import BookCreate, BookUpdate




def test_create_book_as_admin(client: TestClient, admin_user, admin_auth_headers):
    """Test creating a book as admin user"""
    book_data = {
        "title": "Test Book",
        "author": "Test Author",
        "description": "A test book description",
        "year_published": 2023
    }
    
    response = client.post("/v1/books/", json=book_data, headers=admin_auth_headers)
    assert response.status_code == 201
    
    data = response.json()
    assert data["title"] == book_data["title"]
    assert data["author"] == book_data["author"]
    assert data["description"] == book_data["description"]
    assert data["year_published"] == book_data["year_published"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data

def test_create_book_as_user_forbidden(client: TestClient, regular_user, user_auth_headers):
    """Test that regular users cannot create books"""
    book_data = {
        "title": "Test Book",
        "author": "Test Author", 
        "year_published": 2023
    }
    
    response = client.post("/v1/books/", json=book_data, headers=user_auth_headers)
    assert response.status_code == 403

def test_create_book_without_auth(client: TestClient):
    """Test creating book without authentication"""
    book_data = {
        "title": "Test Book",
        "author": "Test Author",
        "year_published": 2023
    }
    
    response = client.post("/v1/books/", json=book_data)
    assert response.status_code == 401

def test_get_books_as_user(client: TestClient, admin_user, regular_user, admin_auth_headers, user_auth_headers):
    """Test getting books as regular user"""
    # First create a book as admin
    book_data = {
        "title": "Test Book",
        "author": "Test Author",
        "year_published": 2023
    }
    
    create_response = client.post("/v1/books/", json=book_data, headers=admin_auth_headers)
    assert create_response.status_code == 201
    
    # Then get books as regular user
    # THE FIX IS HERE: The URL now matches the one used for the POST request above.
    response = client.get("/v1/books/", headers=user_auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["title"] == book_data["title"]

def test_get_book_by_id(client: TestClient, admin_user, regular_user, admin_auth_headers, user_auth_headers):
    """Test getting a specific book by ID"""
    # Create a book first
    book_data = {
        "title": "Test Book",
        "author": "Test Author",
        "year_published": 2023
    }
    
    create_response = client.post("/v1/books/", json=book_data, headers=admin_auth_headers)
    book_id = create_response.json()["id"]
    
    # Get the book by ID
    response = client.get(f"/v1/books/{book_id}", headers=user_auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == book_id
    assert data["title"] == book_data["title"]

def test_get_nonexistent_book(client: TestClient, regular_user, user_auth_headers):
    """Test getting a non-existent book"""
    response = client.get("/v1/books/999", headers=user_auth_headers)
    assert response.status_code == 404

def test_create_book_without_auth(client: TestClient):
    """Test creating book without authentication"""
    book_data = {
        "title": "Test Book",
        "author": "Test Author",
        "year_published": 2023
    }
    
    response = client.post("/v1/books/", json=book_data)
    assert response.status_code == 401

def test_get_books_as_user(client: TestClient, admin_user, regular_user, admin_auth_headers, user_auth_headers):
    """Test getting books as regular user"""
    # First create a book as admin
    book_data = {
        "title": "Test Book",
        "author": "Test Author",
        "year_published": 2023
    }
    
    create_response = client.post("/v1/books/", json=book_data, headers=admin_auth_headers)
    assert create_response.status_code == 201
    
    # Then get books as regular user
    response = client.get("/v1/books/", headers=user_auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["title"] == book_data["title"]


