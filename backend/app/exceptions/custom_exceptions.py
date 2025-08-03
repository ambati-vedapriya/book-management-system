class BookstoreBaseException(Exception):
    """Base exception for bookstore application"""
    pass

class BookNotFoundError(BookstoreBaseException):
    """Raised when a book is not found"""
    def __init__(self, book_id: int):
        self.book_id = book_id
        super().__init__(f"Book with ID {book_id} not found")

class UserNotFoundError(BookstoreBaseException):
    """Raised when a user is not found"""
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(f"User {identifier} not found")

class AuthenticationError(BookstoreBaseException):
    """Raised when authentication fails"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message)

class AuthorizationError(BookstoreBaseException):
    """Raised when user is not authorized for an action"""
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message)

class ValidationError(BookstoreBaseException):
    """Raised when data validation fails"""
    def __init__(self, message: str):
        super().__init__(message)

class DuplicateEntryError(BookstoreBaseException):
    """Raised when trying to create duplicate entries"""
    def __init__(self, field: str, value: str):
        self.field = field
        self.value = value
        super().__init__(f"Duplicate entry for {field}: {value}")

class DatabaseError(BookstoreBaseException):
    """Raised when database operations fail"""
    def __init__(self, message: str = "Database operation failed"):
        super().__init__(message) 