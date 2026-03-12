import AppShell from "@/components/app-shell";
import ProcedureForm from "@/components/procedure-form";
import { requireRole } from "@/lib/auth";
import type { components } from "@/lib/api/generated";
import { serverApiFetch } from "@/lib/api/server";

export default async function NewProcedurePage() {
  const user = await requireRole("citizen");
  const procedureTypes = await serverApiFetch<components["schemas"]["ProcedureTypeRead"][]>("/procedure-types");

  return (
    <AppShell user={user} eyebrow="Alta de trámite" title="Nuevo certificado de domicilio">
      <ProcedureForm mode="create" procedureTypes={procedureTypes} />
    </AppShell>
  );
}
