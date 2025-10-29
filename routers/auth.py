import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from datetime import timedelta
from connection import schemas
from connection.database import SessionLocal  
from models.models import User
from utils import security

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=schemas.UserOut)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    # cek email unique
    if db.query(User).filter(User.email == user_in.email).first():
        raise HTTPException(status_code=400, detail="Email sudah terdaftar")
    user = User(
        name=user_in.name,
        email=user_in.email,
        hashed_password=security.hash_password(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/login", response_model=schemas.Token)
def login(form: schemas.UserLogin, db: Session = Depends(get_db)):
    logger.info(f"Attempting login for email: {form.email}")

    # Cari user
    user = db.query(User).filter(User.email == form.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Email atau password salah")

    # Verifikasi password
    if not security.verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Email atau password salah")

    # Buat token
    access_token = security.create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(hours=24),
    )
    logger.info(f"Login successful for user: {form.email}")
    return {"access_token": access_token, "token_type": "bearer"}


# OAuth2 scheme
oauth2_scheme = HTTPBearer()

def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = security.decode_access_token(creds.credentials)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token tidak valid"
            )
        
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token tidak valid"
            )
        
        user = db.query(User).get(int(user_id))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User tidak ditemukan"
            )
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid"
        )

# Endpoint untuk test authentication
@router.get("/me", response_model=schemas.UserOut)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user