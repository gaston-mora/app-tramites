from enum import StrEnum


class UserRole(StrEnum):
    CITIZEN = "citizen"
    REVIEWER = "reviewer"
    ADMIN = "admin"


class ProcedureStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    IN_REVIEW = "in_review"
    OBSERVED = "observed"
    APPROVED = "approved"
    REJECTED = "rejected"


class DocumentType(StrEnum):
    DNI_FRONT = "dni_front"
    DNI_BACK = "dni_back"
    RESIDENCE_PROOF = "residence_proof"
    AFFIDAVIT = "affidavit"
