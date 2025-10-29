from enum import Enum
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class StatusEnum(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    TRASHED = "trashed"
    
class DirectoryBase(BaseModel):
    name: str
    parent_id: Optional[int] = None
    is_directory: bool = True


class DirectoryCreate(DirectoryBase):
    pass


class DirectoryOut(DirectoryBase):
    id: int
    level: int
    path: str
    status: StatusEnum = StatusEnum.ACTIVE 
    archived_at: Optional[datetime] = None  
    trashed_at: Optional[datetime] = None   

    class Config:
        orm_mode = True


class DocumentBase(BaseModel):
    name: str
    title_document: Optional[str] = None
    directory_id: Optional[int] = None


class DocumentCreate(BaseModel):
    title_document: Optional[str] = None
    directory_id: Optional[int]    = None

class DocumentOut(BaseModel):
    id: int
    name: str
    title_document: Optional[str]
    mimetype: str
    size: int
    total_pages: int
    created_at: datetime
    directory_id: Optional[int]
    status: StatusEnum = StatusEnum.ACTIVE  
    archived_at: Optional[datetime] = None   
    trashed_at: Optional[datetime] = None    

    class Config:
        orm_mode = True


class ContentBase(BaseModel):
    content: Optional[str]
    ocr_result: Optional[str]


class ContentCreate(ContentBase):
    document_id: int


class ContentOut(ContentBase):
    id: int

    class Config:
        orm_mode = True


class MetadataBase(BaseModel):
    status: Optional[str]
    author: Optional[str]
    description: Optional[str]
    tags: Optional[str]


class MetadataCreate(MetadataBase):
    document_id: int


class MetadataOut(MetadataBase):
    id: int

    class Config:
        orm_mode = True

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str  # "bearer"


class OrganizationBase(BaseModel):
    name: str

class OrganizationCreate(OrganizationBase):
    pass

class OrganizationOut(OrganizationBase):
    id: int
    
    
    class Config:
        orm_mode = True

class DepartmentBase(BaseModel):
    name: str
    org_id: int

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentOut(DepartmentBase):
    id: int
    org: Optional[OrganizationOut] = None

    class Config:
        orm_mode = True
        
class BulkActionRequest(BaseModel):
    item_ids: List[int]
    item_type: str 

class StatusUpdateResponse(BaseModel):
    success: bool
    message: str
    affected_items: int
    
class ActivityLogOut(BaseModel):
    id: int
    timestamp: datetime
    method: str
    path: str
    status_code: int
    duration_ms: float
    client_ip: Optional[str] = None
    user_id: Optional[int] = None
    response_status: str

    class Config:
        orm_mode = True