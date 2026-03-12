from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db import get_db_session
from app.deps import get_current_user
from app.models import User
from app.schemas.auth import AuthenticatedUserResponse, LoginRequest, RegisterRequest
from app.services.auth import authenticate_user, create_session, create_user, delete_session

router = APIRouter(prefix="/auth", tags=["auth"])


def set_auth_cookie(response: Response, settings: Settings, session_token: str) -> None:
    response.set_cookie(
        settings.session_cookie_name,
        session_token,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        max_age=settings.session_ttl_hours * 3600,
        path="/",
    )


@router.post("/register", response_model=AuthenticatedUserResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> AuthenticatedUserResponse:
    user = create_user(db, payload)
    set_auth_cookie(response, settings, create_session(db, user))
    return AuthenticatedUserResponse(user=user)


@router.post("/login", response_model=AuthenticatedUserResponse)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> AuthenticatedUserResponse:
    user = authenticate_user(db, str(payload.email), payload.password)
    set_auth_cookie(response, settings, create_session(db, user))
    return AuthenticatedUserResponse(user=user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> Response:
    session_token = request.cookies.get(settings.session_cookie_name)
    delete_session(db, session_token)
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(settings.session_cookie_name, path="/")
    return response


@router.get("/me", response_model=AuthenticatedUserResponse)
def me(user: User = Depends(get_current_user)) -> AuthenticatedUserResponse:
    return AuthenticatedUserResponse(user=user)
