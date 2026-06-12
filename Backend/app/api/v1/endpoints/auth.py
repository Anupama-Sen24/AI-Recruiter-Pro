from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
import jwt
from pydantic import ValidationError

from app.db.session import get_db
from app.schemas.auth_schema import Token, RefreshTokenRequest, TokenPayload
from app.schemas.user_schema import UserCreate, UserResponse
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.core.config import settings
from app.core.security import create_access_token

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user."""
    user_service = UserService(db)
    user = await user_service.get_user_by_email(user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this username already exists in the system.",
        )
    user = await user_service.create_user(user_in)
    return user

@router.post("/login", response_model=Token)
async def login_access_token(
    db: AsyncSession = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()
):
    """OAuth2 compatible token login, get an access token for future requests."""
    auth_service = AuthService(db)
    token = await auth_service.authenticate(email=form_data.username, password=form_data.password)
    return token

@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: RefreshTokenRequest, db: AsyncSession = Depends(get_db)
):
    """Refresh access token using a refresh token."""
    try:
        payload = jwt.decode(request.refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        token_data = TokenPayload(**payload)
        if token_data.type != "refresh":
            raise HTTPException(status_code=403, detail="Not a refresh token")
    except (jwt.PyJWTError, ValidationError):
        raise HTTPException(status_code=403, detail="Could not validate credentials")
        
    user_service = UserService(db)
    # Using raw query here for simplicity, in production add get_user_by_id to service
    from app.models.user import User
    from sqlalchemy.future import select
    stmt = select(User).where(User.id == token_data.sub)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        raise HTTPException(status_code=404, detail="User not found or inactive")
        
    # Generate new access token
    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token, refresh_token=request.refresh_token)
