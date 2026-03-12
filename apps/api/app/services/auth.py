import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import AuthSession, User
from app.schemas.auth import RegisterRequest
from app.services.errors import ServiceError

password_hasher = PasswordHasher()


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def token_to_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_user(db: Session, payload: RegisterRequest) -> User:
    existing_email = db.scalar(select(User).where(User.email == payload.email))
    if existing_email:
        raise ServiceError(409, "Ya existe un usuario con ese email.")

    existing_dni = db.scalar(select(User).where(User.dni == payload.dni))
    if existing_dni:
        raise ServiceError(409, "Ya existe un usuario con ese DNI.")

    user = User(
        full_name=payload.full_name,
        email=str(payload.email),
        dni=payload.dni,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email, User.is_active.is_(True)))
    if not user or not verify_password(password, user.password_hash):
        raise ServiceError(401, "Credenciales inválidas.")
    return user


def create_session(db: Session, user: User) -> str:
    settings = get_settings()
    token = secrets.token_urlsafe(48)
    session = AuthSession(
        user_id=user.id,
        token_hash=token_to_hash(token),
        expires_at=utc_now() + timedelta(hours=settings.session_ttl_hours),
    )
    db.add(session)
    db.commit()
    return token


def get_user_from_session_token(db: Session, token: str) -> User | None:
    if not token:
        return None

    session = db.scalar(
        select(AuthSession)
        .where(AuthSession.token_hash == token_to_hash(token))
        .where(AuthSession.expires_at > utc_now())
    )
    if not session:
        return None

    session.last_seen_at = utc_now()
    db.add(session)
    db.commit()
    return session.user


def delete_session(db: Session, token: str | None) -> None:
    if not token:
        return

    session = db.scalar(select(AuthSession).where(AuthSession.token_hash == token_to_hash(token)))
    if session:
        db.delete(session)
        db.commit()
