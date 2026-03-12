import Link from "next/link";

import AppShell from "@/components/app-shell";
import DocumentUploadForm from "@/components/document-upload-form";
import ObservationForm from "@/components/observation-form";
import ProcedureForm from "@/components/procedure-form";
import StatusBadge from "@/components/status-badge";
import SubmitProcedureButton from "@/components/submit-procedure-button";
import { requireRole } from "@/lib/auth";
import type { components } from "@/lib/api/generated";
import { serverApiFetch } from "@/lib/api/server";
import { documentLabels, formatDate } from "@/lib/domain";

export default async function ProcedureDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const user = await requireRole("citizen");
  const { id } = await params;
  const procedure = await serverApiFetch<components["schemas"]["ProcedureRead"]>(`/procedures/${id}`);
  const procedureTypes = await serverApiFetch<components["schemas"]["ProcedureTypeRead"][]>("/procedure-types");

  return (
    <AppShell
      user={user}
      eyebrow="Seguimiento ciudadano"
      title={procedure.applicant_full_name}
      actions={<StatusBadge status={procedure.status} />}
    >
      <section className="grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
        <div className="space-y-6">
          {procedure.can_edit ? (
            <ProcedureForm mode="edit" procedure={procedure} procedureTypes={procedureTypes} />
          ) : (
            <article className="glass-panel rounded-[28px] p-6">
              <div className="text-xs uppercase tracking-[0.2em] text-muted">Resumen</div>
              <h2 className="mt-2 text-2xl font-semibold text-foreground">{procedure.procedure_type_name}</h2>
              <div className="mt-5 grid gap-3 md:grid-cols-2">
                <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                  Email declarado: <strong className="text-foreground">{procedure.applicant_email}</strong>
                </div>
                <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                  Teléfono: <strong className="text-foreground">{procedure.applicant_phone}</strong>
                </div>
                <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                  Domicilio:{" "}
                  <strong className="text-foreground">
                    {procedure.address_street} {procedure.address_number}
                  </strong>
                </div>
                <div className="rounded-[20px] border border-line bg-white/70 p-4 text-sm text-muted">
                  Referencia: <strong className="text-foreground">{procedure.reference ?? "Sin referencia"}</strong>
                </div>
              </div>
            </article>
          )}

          <article className="glass-panel rounded-[28px] p-6">
            <div className="flex items-center justify-between gap-3">
              <div>
                <div className="text-xs uppercase tracking-[0.2em] text-muted">Documentación</div>
                <h2 className="mt-2 text-2xl font-semibold text-foreground">Archivos adjuntos</h2>
              </div>
            </div>
            {procedure.can_edit ? <div className="mt-5"><DocumentUploadForm procedureId={procedure.id} /></div> : null}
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
                        {document ? `Cargado el ${formatDate(document.uploaded_at)}` : "Pendiente de carga"}
                      </div>
                    </div>
                    {document ? (
                      <Link className="btn-secondary text-sm" href={`/api/procedures/${procedure.id}/documents/${document.id}/download`}>
                        Descargar
                      </Link>
                    ) : null}
                  </div>
                );
              })}
            </div>
            {procedure.can_edit ? (
              <div className="mt-5">
                <SubmitProcedureButton procedureId={procedure.id} />
              </div>
            ) : null}
          </article>
        </div>

        <div className="space-y-6">
          <article className="glass-panel rounded-[28px] p-6">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Observaciones</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Comunicación del trámite</h2>
            {procedure.can_edit ? (
              <div className="mt-5">
                <ObservationForm label="Responder observaciones o agregar contexto" procedureId={procedure.id} />
              </div>
            ) : null}
            <div className="mt-5 space-y-3">
              {procedure.observations.length === 0 ? (
                <div className="rounded-[20px] border border-dashed border-line px-4 py-6 text-sm text-muted">
                  No hay observaciones registradas.
                </div>
              ) : (
                procedure.observations.map((observation) => (
                  <div className="rounded-[20px] border border-line bg-white/70 p-4" key={observation.id}>
                    <div className="flex items-center justify-between gap-2">
                      <div className="text-xs uppercase tracking-[0.2em] text-muted">{observation.author_role}</div>
                      <div className="text-xs text-muted">{formatDate(observation.created_at)}</div>
                    </div>
                    <p className="mt-3 text-sm text-foreground">{observation.comment}</p>
                  </div>
                ))
              )}
            </div>
          </article>

          <article className="glass-panel rounded-[28px] p-6">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Trazabilidad</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Historial de estados</h2>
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
            {procedure.generated_certificate ? (
              <div className="mt-5">
                <Link className="btn-primary inline-flex" href={`/api/procedures/${procedure.id}/certificate`}>
                  Descargar certificado PDF
                </Link>
              </div>
            ) : null}
          </article>
        </div>
      </section>
    </AppShell>
  );
}
