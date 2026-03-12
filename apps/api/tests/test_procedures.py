from io import BytesIO

from app.services.auth import hash_password
from app.models import User
from app.enums import UserRole


def register_citizen(client, *, email: str, dni: str):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Ciudadano Uno",
            "email": email,
            "dni": dni,
            "password": "password123",
        },
    )
    assert response.status_code == 201


def login(client, *, email: str, password: str = "password123"):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200


def logout(client):
    response = client.post("/auth/logout")
    assert response.status_code == 204


def upload_required_documents(client, procedure_id: str):
    for document_type in ["dni_front", "dni_back", "residence_proof", "affidavit"]:
        response = client.post(
            f"/procedures/{procedure_id}/documents",
            data={"type": document_type},
            files={"file": (f"{document_type}.txt", BytesIO(b"contenido"), "text/plain")},
        )
        assert response.status_code == 200


def test_citizen_cannot_access_foreign_procedure(client):
    register_citizen(client, email="uno@example.com", dni="30111223")
    procedure = client.post(
        "/procedures",
        json={
            "procedure_type_id": "certdom-procedure-type",
            "applicant_full_name": "Ciudadano Uno",
            "applicant_email": "uno@example.com",
            "applicant_dni": "30111223",
            "applicant_birth_date": "1991-04-21",
            "applicant_phone": "3884000000",
            "address_street": "Belgrano",
            "address_number": "222",
            "neighborhood": "Centro",
            "city": "San Salvador",
            "province": "Jujuy",
            "postal_code": "4600",
            "reference": "Frente a la plaza",
            "declaration_truth": True,
        },
    )
    assert procedure.status_code == 200
    procedure_id = procedure.json()["id"]
    logout(client)

    register_citizen(client, email="dos@example.com", dni="30111224")
    forbidden = client.get(f"/procedures/{procedure_id}")
    assert forbidden.status_code == 403


def test_full_procedure_flow_generates_certificate(client, db, reviewer_user):
    register_citizen(client, email="ciudadano@example.com", dni="30111225")

    create_response = client.post(
        "/procedures",
        json={
            "procedure_type_id": "certdom-procedure-type",
            "applicant_full_name": "Ciudadano Uno",
            "applicant_email": "ciudadano@example.com",
            "applicant_dni": "30111225",
            "applicant_birth_date": "1990-01-15",
            "applicant_phone": "3884550011",
            "address_street": "Lavalle",
            "address_number": "123",
            "neighborhood": "Centro",
            "city": "San Salvador",
            "province": "Jujuy",
            "postal_code": "4600",
            "reference": "Casa blanca",
            "declaration_truth": True,
        },
    )
    assert create_response.status_code == 200
    procedure_id = create_response.json()["id"]

    missing_docs_submit = client.post(f"/procedures/{procedure_id}/submit")
    assert missing_docs_submit.status_code == 409

    upload_required_documents(client, procedure_id)

    submit_response = client.post(f"/procedures/{procedure_id}/submit")
    assert submit_response.status_code == 200
    assert submit_response.json()["status"] == "submitted"

    logout(client)
    login(client, email=reviewer_user.email)

    observed_response = client.post(
        f"/procedures/{procedure_id}/status",
        json={"next_status": "observed", "reason": "Falta aclarar referencia de domicilio."},
    )
    assert observed_response.status_code == 200
    assert observed_response.json()["status"] == "observed"

    in_review_response = client.post(
        f"/procedures/{procedure_id}/status",
        json={"next_status": "in_review", "reason": "Se retoma revisión con documentación completa."},
    )
    assert in_review_response.status_code == 200
    assert in_review_response.json()["status"] == "in_review"

    approved_response = client.post(
        f"/procedures/{procedure_id}/status",
        json={"next_status": "approved", "reason": "Documentación validada."},
    )
    assert approved_response.status_code == 200
    assert approved_response.json()["generated_certificate"] is not None

    certificate_response = client.get(f"/procedures/{procedure_id}/certificate")
    assert certificate_response.status_code == 200
    assert certificate_response.headers["content-type"] == "application/pdf"


def test_reviewer_needs_reason_to_reject(client, db, reviewer_user):
    citizen = User(
        full_name="Ciudadana Dos",
        email="otra@example.com",
        dni="30111226",
        password_hash=hash_password("password123"),
        role=UserRole.CITIZEN,
    )
    db.add(citizen)
    db.commit()
    db.refresh(citizen)

    login(client, email="otra@example.com")
    create_response = client.post(
        "/procedures",
        json={
            "procedure_type_id": "certdom-procedure-type",
            "applicant_full_name": "Ciudadana Dos",
            "applicant_email": "otra@example.com",
            "applicant_dni": "30111226",
            "applicant_birth_date": "1992-09-21",
            "applicant_phone": "3884550099",
            "address_street": "Patricias Argentinas",
            "address_number": "88",
            "neighborhood": "Gorriti",
            "city": "San Salvador",
            "province": "Jujuy",
            "postal_code": "4600",
            "reference": "",
            "declaration_truth": True,
        },
    )
    procedure_id = create_response.json()["id"]
    upload_required_documents(client, procedure_id)
    client.post(f"/procedures/{procedure_id}/submit")
    logout(client)

    login(client, email=reviewer_user.email)
    rejection = client.post(
        f"/procedures/{procedure_id}/status",
        json={"next_status": "rejected", "reason": ""},
    )
    assert rejection.status_code == 422
