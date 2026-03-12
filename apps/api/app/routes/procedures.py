from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db import get_db_session
from app.deps import get_current_user
from app.enums import DocumentType, ProcedureStatus
from app.models import User
from app.schemas.procedures import (
    DocumentRead,
    ObservationCreateRequest,
    ObservationRead,
    ProcedureCreateRequest,
    ProcedureRead,
    ProcedureStatusChangeRequest,
    ProcedureStatusHistoryRead,
    ProcedureUpdateRequest,
)
from app.services.procedures import (
    add_observation,
    add_or_replace_document,
    change_status,
    create_procedure,
    get_procedure_detail,
    list_procedures,
    serialize_procedure,
    submit_procedure,
    update_procedure,
)
from app.services.storage import LocalStorageService

router = APIRouter(prefix="/procedures", tags=["procedures"])


def get_storage() -> LocalStorageService:
    return LocalStorageService()


@router.post("", response_model=ProcedureRead)
def create_new_procedure(
    payload: ProcedureCreateRequest,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ProcedureRead:
    procedure = create_procedure(db, user, payload)
    return serialize_procedure(procedure, user)


@router.get("", response_model=list[ProcedureRead])
def get_procedures(
    status: ProcedureStatus | None = None,
    q: str | None = None,
    assigned_to_me: bool = False,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> list[ProcedureRead]:
    procedures = list_procedures(db, user, status=status, search=q, assigned_to_me=assigned_to_me)
    detailed = [get_procedure_detail(db, user, procedure.id) for procedure in procedures]
    return [serialize_procedure(item, user) for item in detailed]


@router.get("/{procedure_id}", response_model=ProcedureRead)
def get_procedure(
    procedure_id: str,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ProcedureRead:
    procedure = get_procedure_detail(db, user, procedure_id)
    return serialize_procedure(procedure, user)


@router.patch("/{procedure_id}", response_model=ProcedureRead)
def patch_procedure(
    procedure_id: str,
    payload: ProcedureUpdateRequest,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ProcedureRead:
    procedure = update_procedure(db, user, procedure_id, payload)
    return serialize_procedure(procedure, user)


@router.post("/{procedure_id}/submit", response_model=ProcedureRead)
def submit_existing_procedure(
    procedure_id: str,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ProcedureRead:
    procedure = submit_procedure(db, user, procedure_id)
    return serialize_procedure(procedure, user)


@router.post("/{procedure_id}/documents", response_model=DocumentRead)
def upload_document(
    procedure_id: str,
    type: DocumentType = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
    storage: LocalStorageService = Depends(get_storage),
) -> DocumentRead:
    payload = file.file.read()
    document = add_or_replace_document(
        db,
        user,
        procedure_id,
        document_type=type,
        file_name=file.filename or f"{type.value}.bin",
        content_type=file.content_type or "application/octet-stream",
        payload=payload,
        storage=storage,
    )
    return DocumentRead.model_validate(document)


@router.get("/{procedure_id}/documents", response_model=list[DocumentRead])
def get_documents(
    procedure_id: str,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> list[DocumentRead]:
    procedure = get_procedure_detail(db, user, procedure_id)
    return [DocumentRead.model_validate(item) for item in procedure.documents]


@router.get("/{procedure_id}/documents/{document_id}/download")
def download_document(
    procedure_id: str,
    document_id: str,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
    storage: LocalStorageService = Depends(get_storage),
) -> FileResponse:
    procedure = get_procedure_detail(db, user, procedure_id)
    document = next((item for item in procedure.documents if item.id == document_id), None)
    if not document:
        raise FileNotFoundError(document_id)
    absolute_path = storage.read_path(document.file_path)
    return FileResponse(path=absolute_path, filename=document.file_name, media_type=document.content_type)


@router.post("/{procedure_id}/observations", response_model=ObservationRead)
def post_observation(
    procedure_id: str,
    payload: ObservationCreateRequest,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> ObservationRead:
    observation = add_observation(db, user, procedure_id, payload.comment)
    return ObservationRead.model_validate(observation)


@router.get("/{procedure_id}/observations", response_model=list[ObservationRead])
def get_observations(
    procedure_id: str,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> list[ObservationRead]:
    procedure = get_procedure_detail(db, user, procedure_id)
    return [ObservationRead.model_validate(item) for item in procedure.observations]


@router.get("/{procedure_id}/history", response_model=list[ProcedureStatusHistoryRead])
def get_history(
    procedure_id: str,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> list[ProcedureStatusHistoryRead]:
    procedure = get_procedure_detail(db, user, procedure_id)
    return [ProcedureStatusHistoryRead.model_validate(item) for item in procedure.status_history]


@router.post("/{procedure_id}/status", response_model=ProcedureRead)
def update_status(
    procedure_id: str,
    payload: ProcedureStatusChangeRequest,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
    storage: LocalStorageService = Depends(get_storage),
) -> ProcedureRead:
    procedure = change_status(
        db,
        user,
        procedure_id,
        next_status=payload.next_status,
        reason=payload.reason,
        storage=storage,
    )
    return serialize_procedure(procedure, user)


@router.get("/{procedure_id}/certificate")
def get_certificate(
    procedure_id: str,
    db: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
    storage: LocalStorageService = Depends(get_storage),
) -> FileResponse:
    procedure = get_procedure_detail(db, user, procedure_id)
    if not procedure.generated_certificate:
        raise FileNotFoundError(procedure_id)
    absolute_path: Path = storage.read_path(procedure.generated_certificate.file_path)
    return FileResponse(path=absolute_path, filename=procedure.generated_certificate.file_name, media_type="application/pdf")
