import enum
from sqlalchemy import (
    Column, Enum, Float, Integer, LargeBinary, String, Boolean, ForeignKey,
    DateTime, Text
)
from sqlalchemy.orm import relationship
from datetime import datetime
from connection.base import Base

class StatusEnum(enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    TRASHED = "trashed"

class Directory(Base):
    __tablename__ = "directories"
    id           = Column(Integer, primary_key=True, index=True)
    name         = Column(String, nullable=False)
    mimetype     = Column(String, nullable=True)
    is_directory = Column(Boolean, default=True)
    parent_id    = Column(Integer, ForeignKey("directories.id", ondelete="CASCADE"), nullable=True)
    level        = Column(Integer, default=0)
    path         = Column(String, default="/")
    status       = Column(Enum(StatusEnum), default=StatusEnum.ACTIVE, index=True) 
    archived_at  = Column(DateTime, nullable=True) 
    trashed_at   = Column(DateTime, nullable=True)  
    children     = relationship("Directory", backref="parent", remote_side=[id])
    documents    = relationship("Document", backref="directory")
    

class Document(Base):
    __tablename__ = "documents"
    id             = Column(Integer, primary_key=True, index=True)
    name           = Column(String, nullable=False)
    title_document = Column(String, nullable=True, index=True)
    mimetype       = Column(String, nullable=False, index=True)
    size           = Column(Integer, nullable=False)
    data           = Column(LargeBinary, nullable=False)   
    total_pages    = Column(Integer, default=0)
    directory_id   = Column(Integer, ForeignKey("directories.id", ondelete="SET NULL"), nullable=True)
    status         = Column(Enum(StatusEnum), default=StatusEnum.ACTIVE, index=True)  
    archived_at    = Column(DateTime, nullable=True)  
    trashed_at     = Column(DateTime, nullable=True)   
    created_at     = Column(DateTime, default=datetime.utcnow, index=True)
    contents       = relationship("DocumentContent", backref="document", cascade="all, delete")
    metadatas      = relationship("DocumentMetadata", backref="document", uselist=False, cascade="all, delete")

class DocumentContent(Base):
    __tablename__ = "document_contents"
    id          = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    content     = Column(Text, nullable=True)
    ocr_result  = Column(Text, nullable=True)

class DocumentMetadata(Base):
    __tablename__ = "document_metadatas"
    id          = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    status      = Column(String, default="draft")
    exp_date    = Column(DateTime, nullable=True)
    author      = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    tags        = Column(String, nullable=True)
    
class Organization(Base):
    __tablename__ = "organizations"
    id       = Column(Integer, primary_key=True, index=True)
    name     = Column(String, nullable=False)
    
class Department(Base):
    __tablename__ = "departments"
    id       = Column(Integer, primary_key=True, index=True)
    name     = Column(String, nullable=False)
    org_id   = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"))
    org      = relationship("Organization", backref="departments")    

class User(Base):
    __tablename__ = "users"
    id       = Column(Integer, primary_key=True, index=True)
    name     = Column(String, nullable=False)
    email    = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
class ActivityLog(Base):
    __tablename__ = "activity_logs"
    
    id              = Column(Integer, primary_key=True, index=True)
    timestamp       = Column(DateTime, default=datetime.utcnow, index=True)
    method          = Column(String, index=True)  
    path            = Column(String, index=True)  
    status_code     = Column(Integer)
    duration_ms     = Column(Float)
    client_ip       = Column(String, nullable=True)
    user_id         = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    query_params    = Column(Text, nullable=True) 
    response_status = Column(String)  
    
    user = relationship("User", backref="activity_logs")