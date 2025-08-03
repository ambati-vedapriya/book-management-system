from typing import Any, Dict, Optional
from fastapi.responses import JSONResponse

def create_success_response(
    data: Any = None, 
    message: str = "Success", 
    status_code: int = 200
) -> JSONResponse:
    """Create a standardized success response"""
    response_content = {
        "success": True,
        "message": message
    }
    
    if data is not None:
        response_content["data"] = data
    
    return JSONResponse(
        status_code=status_code,
        content=response_content
    )

def create_error_response(
    error: str, 
    detail: Optional[str] = None, 
    status_code: int = 400
) -> JSONResponse:
    """Create a standardized error response"""
    response_content = {
        "success": False,
        "error": error
    }
    
    if detail:
        response_content["detail"] = detail
    
    return JSONResponse(
        status_code=status_code,
        content=response_content
    ) 