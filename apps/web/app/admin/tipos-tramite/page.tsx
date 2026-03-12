import AppShell from "@/components/app-shell";
import { requireRole } from "@/lib/auth";
import type { components } from "@/lib/api/generated";
import { serverApiFetch } from "@/lib/api/server";
import { documentLabels } from "@/lib/domain";

export default async function ProcedureTypesAdminPage() {
  const user = await requireRole("admin");
  const procedureTypes = await serverApiFetch<components["schemas"]["ProcedureTypeRead"][]>("/procedure-types");

  return (
    <AppShell user={user} eyebrow="Administración" title="Tipos de trámite activos">
      <section className="grid gap-5">
        {procedureTypes.map((type) => (
          <article className="glass-panel rounded-[28px] p-6" key={type.id}>
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Configuración vigente</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">{type.name}</h2>
            <p className="mt-3 max-w-3xl text-sm text-muted">{type.description}</p>
            <div className="mt-5 grid gap-4 lg:grid-cols-2">
              <div className="rounded-[20px] border border-line bg-white/70 p-4">
                <div className="text-sm font-semibold text-foreground">Requisitos funcionales</div>
                <ul className="mt-3 space-y-2 text-sm text-muted">
                  {type.requirements.map((requirement) => (
                    <li key={requirement}>{requirement}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-[20px] border border-line bg-white/70 p-4">
                <div className="text-sm font-semibold text-foreground">Documentos obligatorios</div>
                <ul className="mt-3 space-y-2 text-sm text-muted">
                  {type.required_document_types.map((documentType) => (
                    <li key={documentType}>{documentLabels[documentType]}</li>
                  ))}
                </ul>
              </div>
            </div>
          </article>
        ))}
      </section>
    </AppShell>
  );
}
