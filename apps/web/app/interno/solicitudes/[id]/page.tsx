import Link from "next/link";

import AppShell from "@/components/app-shell";
import ObservationForm from "@/components/observation-form";
import ReviewActions from "@/components/review-actions";
import StatusBadge from "@/components/status-badge";
import { requireRole } from "@/lib/auth";
import type { components } from "@/lib/api/generated";
import { serverApiFetch } from "@/lib/api/server";
import { documentLabels, formatDate } from "@/lib/domain";

export default async function InternalProcedurePage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const user = await requireRole("reviewer", "admin");
  const { id } = await params;
  const procedure = await serverApiFetch<components["schemas"]["ProcedureRead"]>(`/procedures/${id}`);

  return (
    <AppShell
      user={user}
      eyebrow="Detalle para revisión"
      title={procedure.applicant_full_name}
      actions={<StatusBadge status={procedure.status} />}
    >
      <section className="grid gap-6 xl:grid-cols-[1.05fr_0.95fr]">
        <div className="space-y-6">
          <article className="glass-panel rounded-[28px] p-6">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Ficha del solicitante</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">{procedure.procedure_type_name}</h2>
            <div className="mt-5 grid gap-3 md:grid-cols-2">
              <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                DNI: <strong className="text-foreground">{procedure.applicant_dni}</strong>
              </div>
              <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                Email: <strong className="text-foreground">{procedure.applicant_email}</strong>
              </div>
              <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                Teléfono: <strong className="text-foreground">{procedure.applicant_phone}</strong>
              </div>
              <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                Fecha de nacimiento:{" "}
                <strong className="text-foreground">{formatDate(procedure.applicant_birth_date)}</strong>
              </div>
            </div>
            <div className="mt-4 rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
              Domicilio declarado:{" "}
              <strong className="text-foreground">
                {procedure.address_street} {procedure.address_number}, {procedure.neighborhood}, {procedure.city},{" "}
                {procedure.province}, CP {procedure.postal_code}
              </strong>
            </div>
            {procedure.reference ? (
              <div className="mt-4 rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                Referencia adicional: <strong className="text-foreground">{procedure.reference}</strong>
              </div>
            ) : null}
          </article>

          <article className="glass-panel rounded-[28px] p-6">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Revisión documental</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Documentos adjuntos</h2>
            <div className="mt-5 space-y-3">
              {procedure.required_document_types.map((documentType) => {
                const document = procedure.documents.find((item) => item.type === documentType);
                return (
                  <div
                    className="flex flex-col gap-3 rounded-[20px] border border-line bg-white/70 px-4 py-4 md:flex-row md:items-center md:justify-between"
                    key={documentType}
                  >
                    <div>
                      <div className="text-sm font-semibold text-foreground">{documentLabels[documentType]}</div>
                      <div className="text-sm text-muted">
                        {document ? `Cargado el ${formatDate(document.uploaded_at)}` : "Falta adjuntar"}
                      </div>
                    </div>
                    {document ? (
                      <Link className="btn-secondary text-sm" href={`/api/procedures/${procedure.id}/documents/${document.id}/download`}>
                        Abrir archivo
                      </Link>
                    ) : null}
                  </div>
                );
              })}
            </div>
          </article>
        </div>

        <div className="space-y-6">
          <article className="glass-panel rounded-[28px] p-6">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Decisión</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Cambios de estado</h2>
            <div className="mt-5">
              <ReviewActions procedureId={procedure.id} />
            </div>
            {procedure.generated_certificate ? (
              <div className="mt-5">
                <Link className="btn-primary inline-flex" href={`/api/procedures/${procedure.id}/certificate`}>
                  Descargar certificado emitido
                </Link>
              </div>
            ) : null}
          </article>

          <article className="glass-panel rounded-[28px] p-6">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Interacción con ciudadanía</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Observaciones</h2>
            <div className="mt-5">
              <ObservationForm label="Agregar observación interna o comentario al expediente" procedureId={procedure.id} />
            </div>
            <div className="mt-5 space-y-3">
              {procedure.observations.map((observation) => (
                <div className="rounded-[20px] border border-line bg-white/70 p-4" key={observation.id}>
                  <div className="flex items-center justify-between gap-2">
                    <div className="text-xs uppercase tracking-[0.2em] text-muted">{observation.author_role}</div>
                    <div className="text-xs text-muted">{formatDate(observation.created_at)}</div>
                  </div>
                  <p className="mt-3 text-sm text-foreground">{observation.comment}</p>
                </div>
              ))}
            </div>
          </article>

          <article className="glass-panel rounded-[28px] p-6">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Auditoría</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Historial</h2>
            <div className="mt-5 space-y-3">
              {procedure.status_history.map((historyItem) => (
                <div className="rounded-[20px] border border-line bg-white/70 p-4" key={historyItem.id}>
                  <div className="flex items-center justify-between gap-3">
                    <StatusBadge status={historyItem.new_status} />
                    <div className="text-xs text-muted">{formatDate(historyItem.changed_at)}</div>
                  </div>
                  {historyItem.reason ? <p className="mt-3 text-sm text-muted">{historyItem.reason}</p> : null}
                </div>
              ))}
            </div>
          </article>
        </div>
      </section>
    </AppShell>
  );
}
