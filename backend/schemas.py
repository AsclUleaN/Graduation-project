from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    password: str
    name: str
    user_id: str
    phone: Optional[str] = None

class UserOut(BaseModel):
    id: int
    username: str
    name: str
    user_id: str
    phone: Optional[str]
    status: str
    created_at: datetime
    class Config: from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class UserStatusUpdate(BaseModel):
    status: str

class ItemCreate(BaseModel):
    name: str
    size: Optional[str] = "M"
    locker_id: Optional[int] = None
    user_id: int

class ItemOut(BaseModel):
    id: int
    name: str
    size: Optional[str]
    locker_id: int
    user_id: int
    stored_at: datetime
    retrieved_at: Optional[datetime]
    status: str
    class Config: from_attributes = True

class LockerOut(BaseModel):
    id: int
    code: str
    size_type: str
    status: str
    class Config: from_attributes = True

class ItemImportRow(BaseModel):
    name: str
    size: Optional[str] = "M"
    user_id: str

class ItemImportResult(BaseModel):
    total: int
    success: int
    failed: int
    failed_rows: list

class MessageCreate(BaseModel):
    user_id: int
    title: str
    content: str

class MessageOut(BaseModel):
    id: int
    user_id: int
    title: str
    content: str
    sent_at: datetime
    is_read: bool
    class Config: from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user_type: str
    user_id: int

class CSVImportResult(BaseModel):
    total: int
    success: int
    failed: int
    failed_rows: list
