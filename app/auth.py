from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.utils import decode_access_token
from typing import Optional

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """
    Get the currently authenticated user from the JWT token.
    Supports both Authorization headers and HTTP cookies.
    """
    token: Optional[str] = None
    
    # 1. Try to check cookies (preferred for browser sessions)
    token_cookie = request.cookies.get("access_token")
    if token_cookie:
        token = token_cookie
        # Strip "Bearer " prefix if it was included in the cookie
        if token.startswith("Bearer "):
            token = token.replace("Bearer ", "")
            
    # 2. Check Authorization header (standard API clients)
    if not token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials not found or invalid",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    user_id: Optional[int] = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token payload is missing user ID",
        )
        
    user = db.query(User).filter(User.user_id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
        
    return user

def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Get the current authenticated user and assert they are an administrator.
    """
    if current_user.is_admin != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Privileged access required",
        )
    return current_user
