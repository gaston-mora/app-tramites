from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db_session
from app.main import app
from app.routes.procedures import get_storage
from app.services.auth import hash_password
from app.services.storage import LocalStorageService
from app.models import ProcedureType, User
from app.enums import UserRole


@pytest.fixture()
def session_factory() -> Iterator[sessionmaker[Session]]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    with factory() as session:
        session.add(
            ProcedureType(
                id="certdom-procedure-type",
                name="Solicitud de Certificado de Domicilio",
                description="Trámite de prueba",
                requirements=["DNI frente", "DNI dorso", "Comprobante", "Declaración"],
                required_document_types=["dni_front", "dni_back", "residence_proof", "affidavit"],
            )
        )
        session.commit()

    try:
        yield factory
    finally:
        Base.metadata.drop_all(engine)


@pytest.fixture()
def client(session_factory: sessionmaker[Session], tmp_path) -> Iterator[TestClient]:
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db_session] = override_get_db
    app.dependency_overrides[get_storage] = lambda: LocalStorageService(tmp_path)

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture()
def db(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    with session_factory() as session:
        yield session


@pytest.fixture()
def reviewer_user(db: Session) -> User:
    reviewer = User(
        full_name="Rocio Revisora",
        email="revisor@example.com",
        dni="30999888",
        password_hash=hash_password("password123"),
        role=UserRole.REVIEWER,
    )
    db.add(reviewer)
    db.commit()
    db.refresh(reviewer)
    return reviewer
