from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from xhtml2pdf import pisa

from app.models import Procedure
from app.services.errors import ServiceError

templates_path = Path(__file__).resolve().parent.parent / "templates"
template_env = Environment(
    loader=FileSystemLoader(templates_path),
    autoescape=select_autoescape(enabled_extensions=("html",)),
)


def build_certificate_pdf(procedure: Procedure) -> tuple[str, bytes]:
    template = template_env.get_template("certificate.html")
    html = template.render(
        procedure=procedure,
        issued_at=datetime.now(UTC),
    )

    pdf_buffer = BytesIO()
    status = pisa.CreatePDF(html, dest=pdf_buffer)
    if status.err:
        raise ServiceError(500, "No se pudo generar el certificado PDF.")

    file_name = f"certificado-domicilio-{procedure.id[:8]}.pdf"
    return file_name, pdf_buffer.getvalue()
