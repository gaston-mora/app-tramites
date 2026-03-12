"""Initial schema."""

from alembic import op
import sqlalchemy as sa
from datetime import datetime


revision = "20260310_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("full_name", sa.String(length=160), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("dni", sa.String(length=32), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False, server_default="citizen"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("email"),
        sa.UniqueConstraint("dni"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)
    op.create_index(op.f("ix_users_dni"), "users", ["dni"], unique=False)

    op.create_table(
        "procedure_types",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("requirements", sa.JSON(), nullable=False),
        sa.Column("required_document_types", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "auth_sessions",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index(op.f("ix_auth_sessions_user_id"), "auth_sessions", ["user_id"], unique=False)
    op.create_index(op.f("ix_auth_sessions_token_hash"), "auth_sessions", ["token_hash"], unique=False)
    op.create_index(op.f("ix_auth_sessions_expires_at"), "auth_sessions", ["expires_at"], unique=False)

    op.create_table(
        "procedures",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "procedure_type_id",
            sa.String(length=36),
            sa.ForeignKey("procedure_types.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("applicant_full_name", sa.String(length=160), nullable=False),
        sa.Column("applicant_email", sa.String(length=255), nullable=False),
        sa.Column("applicant_dni", sa.String(length=32), nullable=False),
        sa.Column("applicant_birth_date", sa.Date(), nullable=False),
        sa.Column("applicant_phone", sa.String(length=40), nullable=False),
        sa.Column("address_street", sa.String(length=160), nullable=False),
        sa.Column("address_number", sa.String(length=40), nullable=False),
        sa.Column("neighborhood", sa.String(length=120), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("province", sa.String(length=120), nullable=False),
        sa.Column("postal_code", sa.String(length=32), nullable=False),
        sa.Column("reference", sa.String(length=255), nullable=True),
        sa.Column("declaration_truth", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="draft"),
        sa.Column("reviewer_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("submitted_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_procedures_user_id"), "procedures", ["user_id"], unique=False)
    op.create_index(op.f("ix_procedures_procedure_type_id"), "procedures", ["procedure_type_id"], unique=False)
    op.create_index(op.f("ix_procedures_status"), "procedures", ["status"], unique=False)
    op.create_index(op.f("ix_procedures_reviewer_id"), "procedures", ["reviewer_id"], unique=False)

    op.create_table(
        "documents",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("procedure_id", sa.String(length=36), sa.ForeignKey("procedures.id", ondelete="CASCADE"), nullable=False),
        sa.Column("type", sa.String(length=32), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=128), nullable=False),
        sa.Column("file_path", sa.String(length=512), nullable=False),
        sa.Column("uploaded_by", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_documents_procedure_id"), "documents", ["procedure_id"], unique=False)
    op.create_index(op.f("ix_documents_type"), "documents", ["type"], unique=False)

    op.create_table(
        "observations",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("procedure_id", sa.String(length=36), sa.ForeignKey("procedures.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_by", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=False),
        sa.Column("author_role", sa.String(length=32), nullable=False),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_observations_procedure_id"), "observations", ["procedure_id"], unique=False)

    op.create_table(
        "procedure_status_history",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("procedure_id", sa.String(length=36), sa.ForeignKey("procedures.id", ondelete="CASCADE"), nullable=False),
        sa.Column("previous_status", sa.String(length=32), nullable=True),
        sa.Column("new_status", sa.String(length=32), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("changed_by", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=False),
        sa.Column("changed_at", sa.DateTime(), nullable=False),
    )
    op.create_index(
        op.f("ix_procedure_status_history_procedure_id"),
        "procedure_status_history",
        ["procedure_id"],
        unique=False,
    )

    op.create_table(
        "generated_certificates",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("procedure_id", sa.String(length=36), sa.ForeignKey("procedures.id", ondelete="CASCADE"), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("file_path", sa.String(length=512), nullable=False),
        sa.Column("generated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("procedure_id"),
    )
    op.create_index(
        op.f("ix_generated_certificates_procedure_id"),
        "generated_certificates",
        ["procedure_id"],
        unique=False,
    )

    procedure_types_table = sa.table(
        "procedure_types",
        sa.column("id", sa.String(length=36)),
        sa.column("name", sa.String(length=160)),
        sa.column("description", sa.Text()),
        sa.column("requirements", sa.JSON()),
        sa.column("required_document_types", sa.JSON()),
        sa.column("is_active", sa.Boolean()),
        sa.column("created_at", sa.DateTime()),
        sa.column("updated_at", sa.DateTime()),
    )
    now = datetime.utcnow()
    op.bulk_insert(
        procedure_types_table,
        [
            {
                "id": "certdom-procedure-type",
                "name": "Solicitud de Certificado de Domicilio",
                "description": "Trámite online para solicitar el certificado de domicilio.",
                "requirements": [
                    "Foto del DNI frente",
                    "Foto del DNI dorso",
                    "Factura o comprobante de domicilio",
                    "Declaración jurada simple",
                ],
                "required_document_types": ["dni_front", "dni_back", "residence_proof", "affidavit"],
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            }
        ],
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_generated_certificates_procedure_id"), table_name="generated_certificates")
    op.drop_table("generated_certificates")
    op.drop_index(op.f("ix_procedure_status_history_procedure_id"), table_name="procedure_status_history")
    op.drop_table("procedure_status_history")
    op.drop_index(op.f("ix_observations_procedure_id"), table_name="observations")
    op.drop_table("observations")
    op.drop_index(op.f("ix_documents_type"), table_name="documents")
    op.drop_index(op.f("ix_documents_procedure_id"), table_name="documents")
    op.drop_table("documents")
    op.drop_index(op.f("ix_procedures_reviewer_id"), table_name="procedures")
    op.drop_index(op.f("ix_procedures_status"), table_name="procedures")
    op.drop_index(op.f("ix_procedures_procedure_type_id"), table_name="procedures")
    op.drop_index(op.f("ix_procedures_user_id"), table_name="procedures")
    op.drop_table("procedures")
    op.drop_index(op.f("ix_auth_sessions_expires_at"), table_name="auth_sessions")
    op.drop_index(op.f("ix_auth_sessions_token_hash"), table_name="auth_sessions")
    op.drop_index(op.f("ix_auth_sessions_user_id"), table_name="auth_sessions")
    op.drop_table("auth_sessions")
    op.drop_table("procedure_types")
    op.drop_index(op.f("ix_users_dni"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
