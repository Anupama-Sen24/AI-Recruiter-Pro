from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID

class UserBase(BaseModel):
    email: EmailStr
    role: str = Field(..., description="Must be 'candidate', 'recruiter', or 'admin'")

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    first_name: str
    last_name: str
    
    # Specific to recruiter
    company: Optional[str] = None

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None

class UserResponse(UserBase):
    id: UUID
    is_active: bool

    model_config = {"from_attributes": True}
