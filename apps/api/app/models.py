from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy import JSON, Boolean, Date, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.enums import DocumentType, ProcedureStatus, UserRole


def generate_id() -> str:
    return str(uuid4())


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


enum_user_role = Enum(UserRole, native_enum=False, length=32)
enum_procedure_status = Enum(ProcedureStatus, native_enum=False, length=32)
enum_document_type = Enum(DocumentType, native_enum=False, length=32)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, onupdate=utc_now)


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    full_name: Mapped[str] = mapped_column(String(160))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    dni: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(enum_user_role, default=UserRole.CITIZEN)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    procedures: Mapped[list["Procedure"]] = relationship(
        back_populates="user", foreign_keys="Procedure.user_id", cascade="all, delete-orphan"
    )
    sessions: Mapped[list["AuthSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class AuthSession(Base):
    __tablename__ = "auth_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    user: Mapped[User] = relationship(back_populates="sessions")


class ProcedureType(Base, TimestampMixin):
    __tablename__ = "procedure_types"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    name: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text)
    requirements: Mapped[list[str]] = mapped_column(JSON, default=list)
    required_document_types: Mapped[list[str]] = mapped_column(JSON, default=list)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    procedures: Mapped[list["Procedure"]] = relationship(back_populates="procedure_type")


class Procedure(Base, TimestampMixin):
    __tablename__ = "procedures"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    procedure_type_id: Mapped[str] = mapped_column(ForeignKey("procedure_types.id", ondelete="RESTRICT"), index=True)
    applicant_full_name: Mapped[str] = mapped_column(String(160))
    applicant_email: Mapped[str] = mapped_column(String(255))
    applicant_dni: Mapped[str] = mapped_column(String(32))
    applicant_birth_date: Mapped[date] = mapped_column(Date)
    applicant_phone: Mapped[str] = mapped_column(String(40))
    address_street: Mapped[str] = mapped_column(String(160))
    address_number: Mapped[str] = mapped_column(String(40))
    neighborhood: Mapped[str] = mapped_column(String(120))
    city: Mapped[str] = mapped_column(String(120))
    province: Mapped[str] = mapped_column(String(120))
    postal_code: Mapped[str] = mapped_column(String(32))
    reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    declaration_truth: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[ProcedureStatus] = mapped_column(enum_procedure_status, default=ProcedureStatus.DRAFT, index=True)
    reviewer_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    user: Mapped[User] = relationship(back_populates="procedures", foreign_keys=[user_id])
    reviewer: Mapped[User | None] = relationship(foreign_keys=[reviewer_id])
    procedure_type: Mapped[ProcedureType] = relationship(back_populates="procedures")
    documents: Mapped[list["Document"]] = relationship(back_populates="procedure", cascade="all, delete-orphan")
    observations: Mapped[list["Observation"]] = relationship(back_populates="procedure", cascade="all, delete-orphan")
    status_history: Mapped[list["ProcedureStatusHistory"]] = relationship(
        back_populates="procedure", cascade="all, delete-orphan"
    )
    generated_certificate: Mapped["GeneratedCertificate | None"] = relationship(
        back_populates="procedure", cascade="all, delete-orphan", uselist=False
    )


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    procedure_id: Mapped[str] = mapped_column(ForeignKey("procedures.id", ondelete="CASCADE"), index=True)
    type: Mapped[DocumentType] = mapped_column(enum_document_type, index=True)
    file_name: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(128))
    file_path: Mapped[str] = mapped_column(String(512))
    uploaded_by: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    procedure: Mapped[Procedure] = relationship(back_populates="documents")


class Observation(Base):
    __tablename__ = "observations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    procedure_id: Mapped[str] = mapped_column(ForeignKey("procedures.id", ondelete="CASCADE"), index=True)
    created_by: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    author_role: Mapped[UserRole] = mapped_column(enum_user_role)
    comment: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    procedure: Mapped[Procedure] = relationship(back_populates="observations")


class ProcedureStatusHistory(Base):
    __tablename__ = "procedure_status_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    procedure_id: Mapped[str] = mapped_column(ForeignKey("procedures.id", ondelete="CASCADE"), index=True)
    previous_status: Mapped[ProcedureStatus | None] = mapped_column(enum_procedure_status, nullable=True)
    new_status: Mapped[ProcedureStatus] = mapped_column(enum_procedure_status)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    changed_by: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    changed_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    procedure: Mapped[Procedure] = relationship(back_populates="status_history")


class GeneratedCertificate(Base):
    __tablename__ = "generated_certificates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    procedure_id: Mapped[str] = mapped_column(
        ForeignKey("procedures.id", ondelete="CASCADE"), unique=True, index=True
    )
    file_name: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(512))
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    procedure: Mapped[Procedure] = relationship(back_populates="generated_certificate")
