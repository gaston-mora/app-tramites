import Link from "next/link";

import AppShell from "@/components/app-shell";
import StatusBadge from "@/components/status-badge";
import { requireRole } from "@/lib/auth";
import type { components } from "@/lib/api/generated";
import { serverApiFetch } from "@/lib/api/server";
import { formatDate } from "@/lib/domain";

export default async function InternalQueuePage({
  searchParams,
}: {
  searchParams?: Promise<{ status?: string; q?: string }>;
}) {
  const user = await requireRole("reviewer", "admin");
  const params = (await searchParams) ?? {};
  const query = new URLSearchParams();
  if (params.status) query.set("status", params.status);
  if (params.q) query.set("q", params.q);
  const procedures = await serverApiFetch<components["schemas"]["ProcedureRead"][]>(
    `/procedures${query.size ? `?${query.toString()}` : ""}`,
  );

  return (
    <AppShell user={user} eyebrow="Bandeja interna" title="Solicitudes para revisión">
      <section className="glass-panel rounded-[28px] p-6">
        <div className="mb-5">
          <div className="text-xs uppercase tracking-[0.2em] text-muted">Listado operativo</div>
          <h2 className="mt-2 text-2xl font-semibold text-foreground">Todos los expedientes accesibles</h2>
        </div>
        <div className="space-y-4">
          {procedures.length === 0 ? (
            <div className="rounded-[24px] border border-dashed border-line px-6 py-10 text-sm text-muted">
              No hay solicitudes en la bandeja.
            </div>
          ) : (
            procedures.map((procedure) => (
              <Link
                className="flex flex-col gap-3 rounded-[24px] border border-line bg-white/70 px-5 py-5 transition hover:-translate-y-0.5"
                href={`/interno/solicitudes/${procedure.id}`}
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
                      DNI {procedure.applicant_dni} · {procedure.city}, {procedure.province}
                    </div>
                  </div>
                  <StatusBadge status={procedure.status} />
                </div>
                <div className="flex flex-wrap gap-4 text-sm text-muted">
                  <span>Actualizado {formatDate(procedure.updated_at)}</span>
                  <span>{procedure.documents.length} documentos</span>
                  <span>{procedure.observations.length} observaciones</span>
                </div>
              </Link>
            ))
          )}
        </div>
      </section>
    </AppShell>
  );
}
