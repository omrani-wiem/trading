from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List

from ..config.database import get_db
from ..config.settings import settings
from ..models.schemas import UserCreate, UserResponse, Token, UserLogin
from ..services.auth_service import AuthService
from ..models.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Dépendance pour obtenir l'utilisateur actuel"""
    user = AuthService.get_current_user(db, token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Inscription d'un nouvel utilisateur"""
    # Vérifier si l'utilisateur existe déjà
    existing_user = db.query(User).filter(
        (User.email == user_data.email) | (User.username == user_data.username)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or username already registered"
        )
    
    # Créer l'utilisateur
    user = AuthService.create_user(db, user_data)
    
    # Créer le token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = AuthService.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, user=UserResponse.from_orm(user))


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Connexion utilisateur"""
    user = AuthService.authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Créer le token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = AuthService.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    # Mettre à jour last_login
    from datetime import datetime
    user.last_login = datetime.utcnow()
    db.commit()
    
    return Token(access_token=access_token, user=UserResponse.from_orm(user))


@router.get("/me", response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    """Récupère les informations de l'utilisateur actuel"""
    return UserResponse.from_orm(current_user)


@router.post("/enable-2fa")
def enable_two_factor(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Active l'authentification à deux facteurs"""
    secret = AuthService.enable_two_factor(current_user, db)
    
    # Générer le QR code URL pour Google Authenticator
    import pyotp
    totp = pyotp.TOTP(secret)
    qr_url = totp.provisioning_uri(
        name=current_user.email,
        issuer_name="Trading Platform"
    )
    
    return {
        "secret": secret,
        "qr_url": qr_url,
        "message": "Scan this QR code with your authenticator app"
    }


@router.post("/verify-2fa")
def verify_two_factor(
    code: str,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Vérifie le code 2FA"""
    is_valid = AuthService.verify_two_factor(current_user, code)
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid 2FA code"
        )
    
    return {"message": "2FA verified successfully"}
