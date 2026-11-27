import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import jwt

from app.database.connection import get_db
from app.models import User
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse
)
from app.services.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

router = APIRouter(prefix="/auth", tags=["Authentification"])
bearer_scheme = HTTPBearer()

def user_response(user):
    return UserResponse(
        id=str(user.id),
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        email_verified=user.email_verified
    )

@router.post("/register", response_model=TokenResponse)
def register(data: RegisterRequest, db: Session = Depends(get_db)):

    email = str(data.email).lower().strip()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Cette adresse email est déjà utilisée."
        )

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    user = User(
        id=uuid.uuid4(),
        full_name=data.full_name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        role="user",
        is_active=True,
        email_verified=False,
        created_at=now,
        updated_at=now
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Impossible de créer ce compte. Vérifiez votre email."
        )

    token = create_access_token(str(user.id))

    return TokenResponse(
        access_token=token,
        user=user_response(user)
    )

@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):

    email = str(data.email).lower().strip()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user or not user.password_hash:
        raise HTTPException(
            status_code=401,
            detail="Email ou mot de passe incorrect."
        )

    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Email ou mot de passe incorrect."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Ce compte est désactivé."
        )

    token = create_access_token(str(user.id))

    return TokenResponse(
        access_token=token,
        user=user_response(user)
    )

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = uuid.UUID(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session invalide ou expirée."
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Utilisateur introuvable ou compte désactivé."
        )

    return user

@router.get("/me", response_model=UserResponse)
def get_me(user: User = Depends(get_current_user)):
    return user_response(user)