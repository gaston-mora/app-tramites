from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.enums import DocumentType, ProcedureStatus, UserRole


class ProcedureTypeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    requirements: list[str]
    required_document_types: list[DocumentType]
    is_active: bool


class ProcedurePayloadBase(BaseModel):
    applicant_full_name: str = Field(min_length=3, max_length=160)
    applicant_email: EmailStr
    applicant_dni: str = Field(min_length=7, max_length=32)
    applicant_birth_date: date
    applicant_phone: str = Field(min_length=8, max_length=40)
    address_street: str = Field(min_length=2, max_length=160)
    address_number: str = Field(min_length=1, max_length=40)
    neighborhood: str = Field(min_length=2, max_length=120)
    city: str = Field(min_length=2, max_length=120)
    province: str = Field(min_length=2, max_length=120)
    postal_code: str = Field(min_length=2, max_length=32)
    reference: str | None = Field(default=None, max_length=255)
    declaration_truth: bool


class ProcedureCreateRequest(ProcedurePayloadBase):
    procedure_type_id: str


class ProcedureUpdateRequest(BaseModel):
    applicant_full_name: str | None = Field(default=None, min_length=3, max_length=160)
    applicant_email: EmailStr | None = None
    applicant_dni: str | None = Field(default=None, min_length=7, max_length=32)
    applicant_birth_date: date | None = None
    applicant_phone: str | None = Field(default=None, min_length=8, max_length=40)
    address_street: str | None = Field(default=None, min_length=2, max_length=160)
    address_number: str | None = Field(default=None, min_length=1, max_length=40)
    neighborhood: str | None = Field(default=None, min_length=2, max_length=120)
    city: str | None = Field(default=None, min_length=2, max_length=120)
    province: str | None = Field(default=None, min_length=2, max_length=120)
    postal_code: str | None = Field(default=None, min_length=2, max_length=32)
    reference: str | None = Field(default=None, max_length=255)
    declaration_truth: bool | None = None


class ProcedureStatusChangeRequest(BaseModel):
    next_status: ProcedureStatus
    reason: str | None = Field(default=None, max_length=1_000)


class ObservationCreateRequest(BaseModel):
    comment: str = Field(min_length=3, max_length=1_000)


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    type: DocumentType
    file_name: str
    content_type: str
    uploaded_at: datetime


class ObservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_by: str
    author_role: UserRole
    comment: str
    created_at: datetime


class ProcedureStatusHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    previous_status: ProcedureStatus | None
    new_status: ProcedureStatus
    reason: str | None
    changed_by: str
    changed_at: datetime


class GeneratedCertificateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    file_name: str
    generated_at: datetime


class ProcedureListItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    procedure_type_id: str
    procedure_type_name: str
    applicant_full_name: str
    applicant_email: EmailStr
    applicant_dni: str
    status: ProcedureStatus
    city: str
    province: str
    reviewer_id: str | None
    created_at: datetime
    updated_at: datetime


class ProcedureRead(ProcedureListItemRead):
    applicant_birth_date: date
    applicant_phone: str
    address_street: str
    address_number: str
    neighborhood: str
    postal_code: str
    reference: str | None
    declaration_truth: bool
    rejection_reason: str | None
    submitted_at: datetime | None
    procedure_type: ProcedureTypeRead
    documents: list[DocumentRead]
    observations: list[ObservationRead]
    status_history: list[ProcedureStatusHistoryRead]
    generated_certificate: GeneratedCertificateRead | None
    required_document_types: list[DocumentType]
    can_edit: bool
    can_review: bool
