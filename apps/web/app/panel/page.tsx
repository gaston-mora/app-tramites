import Link from "next/link";

import AppShell from "@/components/app-shell";
import StatusBadge from "@/components/status-badge";
import { requireUser } from "@/lib/auth";
import type { components } from "@/lib/api/generated";
import { serverApiFetch } from "@/lib/api/server";
import { formatDate } from "@/lib/domain";

export default async function PanelPage() {
  const user = await requireUser();
  const procedures = await serverApiFetch<components["schemas"]["ProcedureRead"][]>("/procedures");

  const metrics = {
    total: procedures.length,
    observed: procedures.filter((item) => item.status === "observed").length,
    approved: procedures.filter((item) => item.status === "approved").length,
    active: procedures.filter((item) => !["approved", "rejected"].includes(item.status)).length,
  };

  return (
    <AppShell
      user={user}
      eyebrow={user.role === "citizen" ? "Portal ciudadano" : "Operación interna"}
      title={user.role === "citizen" ? "Tus trámites activos" : "Monitoreo de solicitudes"}
      actions={
        user.role === "citizen" ? (
          <Link className="btn-primary inline-flex" href="/tramites/nuevo">
            Nuevo trámite
          </Link>
        ) : null
      }
    >
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {[
          { label: "Total", value: metrics.total },
          { label: "Activos", value: metrics.active },
          { label: "Observados", value: metrics.observed },
          { label: "Aprobados", value: metrics.approved },
        ].map((metric) => (
          <article className="glass-panel rounded-[24px] p-5" key={metric.label}>
            <div className="text-xs uppercase tracking-[0.2em] text-muted">{metric.label}</div>
            <div className="mt-3 text-4xl font-semibold text-foreground">{metric.value}</div>
          </article>
        ))}
      </section>

      <section className="glass-panel rounded-[28px] p-6">
        <div className="mb-5 flex items-center justify-between gap-3">
          <div>
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Actividad reciente</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Listado de solicitudes</h2>
          </div>
          {user.role !== "citizen" ? (
            <Link className="btn-secondary" href="/interno/solicitudes">
              Ver bandeja completa
            </Link>
          ) : null}
        </div>
        <div className="space-y-4">
          {procedures.length === 0 ? (
            <div className="rounded-[24px] border border-dashed border-line px-6 py-10 text-sm text-muted">
              Todavía no hay solicitudes registradas.
            </div>
          ) : (
            procedures.map((procedure) => (
              <Link
                className="flex flex-col gap-3 rounded-[24px] border border-line bg-white/70 px-5 py-5 transition hover:-translate-y-0.5"
                href={
                  user.role === "citizen"
                    ? `/tramites/${procedure.id}`
                    : `/interno/solicitudes/${procedure.id}`
                }
                key={procedure.id}
              >
                <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
                  <div>
                    <div className="text-xs uppercase tracking-[0.2em] text-muted">
                      {procedure.procedure_type_name}
                    </div>
                    <div className="mt-2 text-xl font-semibold text-foreground">
                      {procedure.applicant_full_name}
                    </div>
                    <div className="mt-1 text-sm text-muted">
                      {procedure.city}, {procedure.province}
                    </div>
                  </div>
                  <StatusBadge status={procedure.status} />
                </div>
                <div className="flex flex-wrap gap-4 text-sm text-muted">
                  <span>DNI {procedure.applicant_dni}</span>
                  <span>Actualizado {formatDate(procedure.updated_at)}</span>
                  <span>{procedure.documents.length} documentos</span>
                </div>
              </Link>
            ))
          )}
        </div>
      </section>
    </AppShell>
  );
}
