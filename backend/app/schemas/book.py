from pydantic import BaseModel, Field, validator
from typing import Optional
from .base import BaseResponse

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Book title")
    author: str = Field(..., min_length=1, max_length=255, description="Book author")
    description: Optional[str] = Field(None, description="Book description")
    year_published: int = Field(..., ge=1000, le=2024, description="Year the book was published")
    
    @validator('year_published')
    def validate_year(cls, v):
        if v < 1000 or v > 2024:
            raise ValueError('Year must be between 1000 and 2024')
        return v

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    author: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    year_published: Optional[int] = Field(None, ge=1000, le=2024)
    
    @validator('year_published')
    def validate_year(cls, v):
        if v is not None and (v < 1000 or v > 2024):
            raise ValueError('Year must be between 1000 and 2024')
        return v

class BookResponse(BaseResponse):
    title: str
    author: str
    description: Optional[str]
    year_published: int 