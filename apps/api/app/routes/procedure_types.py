from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db_session
from app.deps import get_current_user
from app.models import User
from app.schemas.procedures import ProcedureTypeRead
from app.services.procedures import list_procedure_types

router = APIRouter(prefix="/procedure-types", tags=["procedure-types"])


@router.get("", response_model=list[ProcedureTypeRead])
def get_procedure_types(
    db: Session = Depends(get_db_session),
    _: User = Depends(get_current_user),
) -> list[ProcedureTypeRead]:
    return [ProcedureTypeRead.model_validate(item) for item in list_procedure_types(db)]
