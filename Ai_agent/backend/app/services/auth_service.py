from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from sqlalchemy.orm import Session
from ..models.models import User
from ..models.schemas import UserCreate, TokenData
from ..config.settings import settings


class AuthService:
    """Service d'authentification avec sécurité renforcée"""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Vérifie le mot de passe"""
        # Tronquer le mot de passe à 72 bytes pour bcrypt
        password_bytes = plain_password.encode('utf-8')[:72]
        return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hache le mot de passe"""
        # Tronquer le mot de passe à 72 bytes pour bcrypt
        password_bytes = password.encode('utf-8')[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Crée un JWT token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[TokenData]:
        """Vérifie et décode le token"""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            username: str = payload.get("sub")
            if username is None:
                return None
            return TokenData(username=username)
        except JWTError:
            return None
    
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        """Authentifie un utilisateur"""
        # Accept username or email in the same login field for better UX.
        user = db.query(User).filter(
            (User.username == username) | (User.email == username)
        ).first()
        if not user:
            return None
        if not AuthService.verify_password(password, user.hashed_password):
            return None
        return user
    
    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """Crée un nouvel utilisateur"""
        hashed_password = AuthService.get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            is_active=True,
            is_verified=False,  # Nécessite vérification email
            kyc_verified=False,  # Nécessite vérification KYC
            regulated_account=True  # Compte réglementé par défaut
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def get_current_user(db: Session, token: str) -> Optional[User]:
        """Récupère l'utilisateur actuel depuis le token"""
        token_data = AuthService.verify_token(token)
        if not token_data:
            return None
        user = db.query(User).filter(User.username == token_data.username).first()
        return user
    
    @staticmethod
    def enable_two_factor(user: User, db: Session) -> str:
        """Active l'authentification à deux facteurs"""
        import pyotp
        secret = pyotp.random_base32()
        user.two_factor_secret = secret
        user.two_factor_enabled = True
        db.commit()
        return secret
    
    @staticmethod
    def verify_two_factor(user: User, code: str) -> bool:
        """Vérifie le code 2FA"""
        if not user.two_factor_enabled or not user.two_factor_secret:
            return False
        import pyotp
        totp = pyotp.TOTP(user.two_factor_secret)
        return totp.verify(code)
