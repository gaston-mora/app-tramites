from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.enums import DocumentType, ProcedureStatus, UserRole
from app.models import (
    Document,
    GeneratedCertificate,
    Observation,
    Procedure,
    ProcedureStatusHistory,
    ProcedureType,
    User,
)
from app.schemas.procedures import ProcedureCreateRequest, ProcedureRead, ProcedureUpdateRequest
from app.services.certificates import build_certificate_pdf
from app.services.errors import ServiceError
from app.services.storage import LocalStorageService

REQUIRED_DOCUMENTS_DEFAULT = [
    DocumentType.DNI_FRONT,
    DocumentType.DNI_BACK,
    DocumentType.RESIDENCE_PROOF,
    DocumentType.AFFIDAVIT,
]


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def serialize_procedure(procedure: Procedure, actor: User) -> ProcedureRead:
    return ProcedureRead.model_validate(
        {
            "id": procedure.id,
            "procedure_type_id": procedure.procedure_type_id,
            "procedure_type_name": procedure.procedure_type.name,
            "applicant_full_name": procedure.applicant_full_name,
            "applicant_email": procedure.applicant_email,
            "applicant_dni": procedure.applicant_dni,
            "applicant_birth_date": procedure.applicant_birth_date,
            "applicant_phone": procedure.applicant_phone,
            "address_street": procedure.address_street,
            "address_number": procedure.address_number,
            "neighborhood": procedure.neighborhood,
            "city": procedure.city,
            "province": procedure.province,
            "postal_code": procedure.postal_code,
            "reference": procedure.reference,
            "declaration_truth": procedure.declaration_truth,
            "status": procedure.status,
            "reviewer_id": procedure.reviewer_id,
            "rejection_reason": procedure.rejection_reason,
            "submitted_at": procedure.submitted_at,
            "created_at": procedure.created_at,
            "updated_at": procedure.updated_at,
            "procedure_type": procedure.procedure_type,
            "documents": sorted(procedure.documents, key=lambda item: item.uploaded_at, reverse=True),
            "observations": sorted(procedure.observations, key=lambda item: item.created_at, reverse=True),
            "status_history": sorted(procedure.status_history, key=lambda item: item.changed_at, reverse=True),
            "generated_certificate": procedure.generated_certificate,
            "required_document_types": [
                DocumentType(value) for value in procedure.procedure_type.required_document_types or REQUIRED_DOCUMENTS_DEFAULT
            ],
            "can_edit": can_edit_procedure(procedure, actor),
            "can_review": actor.role in {UserRole.REVIEWER, UserRole.ADMIN},
        }
    )


def can_edit_procedure(procedure: Procedure, actor: User) -> bool:
    return (
        actor.role == UserRole.CITIZEN
        and procedure.user_id == actor.id
        and procedure.status in {ProcedureStatus.DRAFT, ProcedureStatus.OBSERVED}
    )


def ensure_actor_can_access(procedure: Procedure, actor: User) -> None:
    if actor.role == UserRole.CITIZEN and procedure.user_id != actor.id:
        raise ServiceError(403, "No podés acceder a trámites de otros usuarios.")


def get_required_document_types(procedure_type: ProcedureType) -> list[DocumentType]:
    configured = procedure_type.required_document_types or [item.value for item in REQUIRED_DOCUMENTS_DEFAULT]
    return [DocumentType(value) for value in configured]


def get_procedure_type(db: Session, procedure_type_id: str) -> ProcedureType:
    procedure_type = db.scalar(
        select(ProcedureType).where(ProcedureType.id == procedure_type_id, ProcedureType.is_active.is_(True))
    )
    if not procedure_type:
        raise ServiceError(404, "Tipo de trámite no encontrado.")
    return procedure_type


def list_procedure_types(db: Session) -> list[ProcedureType]:
    return list(db.scalars(select(ProcedureType).where(ProcedureType.is_active.is_(True)).order_by(ProcedureType.name)))


def create_procedure(db: Session, actor: User, payload: ProcedureCreateRequest) -> Procedure:
    procedure_type = get_procedure_type(db, payload.procedure_type_id)
    procedure = Procedure(
        user_id=actor.id,
        procedure_type_id=procedure_type.id,
        applicant_full_name=payload.applicant_full_name,
        applicant_email=str(payload.applicant_email),
        applicant_dni=payload.applicant_dni,
        applicant_birth_date=payload.applicant_birth_date,
        applicant_phone=payload.applicant_phone,
        address_street=payload.address_street,
        address_number=payload.address_number,
        neighborhood=payload.neighborhood,
        city=payload.city,
        province=payload.province,
        postal_code=payload.postal_code,
        reference=payload.reference,
        declaration_truth=payload.declaration_truth,
    )
    db.add(procedure)
    db.flush()
    db.add(
        ProcedureStatusHistory(
            procedure_id=procedure.id,
            previous_status=None,
            new_status=ProcedureStatus.DRAFT,
            reason="Trámite creado en borrador.",
            changed_by=actor.id,
        )
    )
    db.commit()
    return get_procedure_detail(db, actor, procedure.id)


def list_procedures(
    db: Session,
    actor: User,
    *,
    status: ProcedureStatus | None = None,
    search: str | None = None,
    assigned_to_me: bool = False,
) -> list[Procedure]:
    query = select(Procedure).options(selectinload(Procedure.procedure_type)).order_by(Procedure.created_at.desc())

    if actor.role == UserRole.CITIZEN:
        query = query.where(Procedure.user_id == actor.id)
    elif assigned_to_me:
        query = query.where(Procedure.reviewer_id == actor.id)

    if status:
        query = query.where(Procedure.status == status)

    if search:
        pattern = f"%{search.lower()}%"
        query = query.where(
            or_(
                Procedure.applicant_full_name.ilike(pattern),
                Procedure.applicant_dni.ilike(pattern),
                Procedure.city.ilike(pattern),
            )
        )

    return list(db.scalars(query))


def get_procedure_detail(db: Session, actor: User, procedure_id: str) -> Procedure:
    procedure = db.scalar(
        select(Procedure)
        .where(Procedure.id == procedure_id)
        .options(
            selectinload(Procedure.procedure_type),
            selectinload(Procedure.documents),
            selectinload(Procedure.observations),
            selectinload(Procedure.status_history),
            selectinload(Procedure.generated_certificate),
        )
    )
    if not procedure:
        raise ServiceError(404, "Trámite no encontrado.")

    ensure_actor_can_access(procedure, actor)
    return procedure


def update_procedure(db: Session, actor: User, procedure_id: str, payload: ProcedureUpdateRequest) -> Procedure:
    procedure = get_procedure_detail(db, actor, procedure_id)
    if not can_edit_procedure(procedure, actor):
        raise ServiceError(409, "Solo se pueden editar trámites en borrador u observados.")

    for field_name, value in payload.model_dump(exclude_unset=True).items():
        setattr(procedure, field_name, value)

    db.add(procedure)
    db.commit()
    return get_procedure_detail(db, actor, procedure_id)


def ensure_required_documents(procedure: Procedure) -> None:
    existing_types = {document.type for document in procedure.documents}
    required = set(get_required_document_types(procedure.procedure_type))
    missing = required - existing_types
    if missing:
        missing_labels = ", ".join(item.value for item in sorted(missing, key=lambda doc_type: doc_type.value))
        raise ServiceError(409, f"Faltan documentos obligatorios: {missing_labels}.")


def submit_procedure(db: Session, actor: User, procedure_id: str) -> Procedure:
    procedure = get_procedure_detail(db, actor, procedure_id)
    if not can_edit_procedure(procedure, actor):
        raise ServiceError(409, "Solo se pueden enviar trámites en borrador u observados.")

    ensure_required_documents(procedure)
    previous_status = procedure.status
    procedure.status = ProcedureStatus.SUBMITTED
    procedure.submitted_at = utc_now()
    procedure.rejection_reason = None
    db.add(procedure)
    db.add(
        ProcedureStatusHistory(
            procedure_id=procedure.id,
            previous_status=previous_status,
            new_status=ProcedureStatus.SUBMITTED,
            reason="El ciudadano envió el trámite para revisión.",
            changed_by=actor.id,
        )
    )
    db.commit()
    return get_procedure_detail(db, actor, procedure_id)


def add_or_replace_document(
    db: Session,
    actor: User,
    procedure_id: str,
    *,
    document_type: DocumentType,
    file_name: str,
    content_type: str,
    payload: bytes,
    storage: LocalStorageService,
) -> Document:
    procedure = get_procedure_detail(db, actor, procedure_id)
    if actor.role == UserRole.CITIZEN and not can_edit_procedure(procedure, actor):
        raise ServiceError(409, "Solo podés adjuntar documentos en trámites editables.")

    stored = storage.save_bytes(
        namespace=f"procedures/{procedure.id}/documents",
        original_name=file_name,
        payload=payload,
    )
    document = db.scalar(
        select(Document).where(Document.procedure_id == procedure.id, Document.type == document_type)
    )
    if document:
        storage.delete(document.file_path)
        document.file_name = stored.file_name
        document.file_path = stored.relative_path
        document.content_type = content_type
        document.uploaded_at = utc_now()
        document.uploaded_by = actor.id
    else:
        document = Document(
            procedure_id=procedure.id,
            type=document_type,
            file_name=stored.file_name,
            content_type=content_type,
            file_path=stored.relative_path,
            uploaded_by=actor.id,
        )
        db.add(document)

    db.commit()
    db.refresh(document)
    return document


def add_observation(db: Session, actor: User, procedure_id: str, comment: str) -> Observation:
    procedure = get_procedure_detail(db, actor, procedure_id)
    if actor.role == UserRole.CITIZEN and procedure.status not in {ProcedureStatus.DRAFT, ProcedureStatus.OBSERVED}:
        raise ServiceError(409, "Solo podés comentar trámites en borrador u observados.")

    observation = Observation(
        procedure_id=procedure.id,
        created_by=actor.id,
        author_role=actor.role,
        comment=comment,
    )
    db.add(observation)
    db.commit()
    db.refresh(observation)
    return observation


def change_status(
    db: Session,
    actor: User,
    procedure_id: str,
    *,
    next_status: ProcedureStatus,
    reason: str | None,
    storage: LocalStorageService,
) -> Procedure:
    if actor.role not in {UserRole.REVIEWER, UserRole.ADMIN}:
        raise ServiceError(403, "Solo revisores o administradores pueden cambiar el estado.")

    procedure = get_procedure_detail(db, actor, procedure_id)
    previous_status = procedure.status

    allowed_transitions = {
        ProcedureStatus.SUBMITTED: {ProcedureStatus.IN_REVIEW, ProcedureStatus.OBSERVED, ProcedureStatus.REJECTED, ProcedureStatus.APPROVED},
        ProcedureStatus.IN_REVIEW: {ProcedureStatus.OBSERVED, ProcedureStatus.REJECTED, ProcedureStatus.APPROVED},
        ProcedureStatus.OBSERVED: {ProcedureStatus.IN_REVIEW, ProcedureStatus.REJECTED, ProcedureStatus.APPROVED},
    }
    if next_status not in allowed_transitions.get(previous_status, set()):
        raise ServiceError(409, f"No se puede pasar de {previous_status} a {next_status}.")

    if next_status == ProcedureStatus.REJECTED and not reason:
        raise ServiceError(422, "El rechazo requiere un motivo.")

    if next_status == ProcedureStatus.APPROVED:
        ensure_required_documents(procedure)

    procedure.status = next_status
    procedure.reviewer_id = procedure.reviewer_id or actor.id
    procedure.rejection_reason = reason if next_status == ProcedureStatus.REJECTED else None
    db.add(procedure)

    db.add(
        ProcedureStatusHistory(
            procedure_id=procedure.id,
            previous_status=previous_status,
            new_status=next_status,
            reason=reason,
            changed_by=actor.id,
        )
    )

    if reason:
        db.add(
            Observation(
                procedure_id=procedure.id,
                created_by=actor.id,
                author_role=actor.role,
                comment=reason,
            )
        )

    if next_status == ProcedureStatus.APPROVED:
        file_name, pdf_bytes = build_certificate_pdf(procedure)
        stored = storage.save_bytes(
            namespace=f"procedures/{procedure.id}/certificate",
            original_name=file_name,
            payload=pdf_bytes,
        )
        certificate = procedure.generated_certificate
        if certificate:
            storage.delete(certificate.file_path)
            certificate.file_name = stored.file_name
            certificate.file_path = stored.relative_path
            certificate.generated_at = utc_now()
        else:
            certificate = GeneratedCertificate(
                procedure_id=procedure.id,
                file_name=stored.file_name,
                file_path=stored.relative_path,
            )
            db.add(certificate)

    db.commit()
    return get_procedure_detail(db, actor, procedure_id)
