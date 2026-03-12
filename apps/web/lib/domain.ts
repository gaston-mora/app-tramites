import type { components } from "@/lib/api/generated";

export const statusLabels: Record<components["schemas"]["ProcedureStatus"], string> = {
  draft: "Borrador",
  submitted: "Enviado",
  in_review: "En revisión",
  observed: "Observado",
  approved: "Aprobado",
  rejected: "Rechazado",
};

export const statusTone: Record<components["schemas"]["ProcedureStatus"], string> = {
  draft: "bg-[var(--panel-subtle)] text-slate-700",
  submitted: "bg-[var(--accent-soft)] text-[var(--accent-strong)]",
  in_review: "bg-[var(--sky-soft)] text-[var(--accent)]",
  observed: "bg-[var(--warning-soft)] text-[var(--warning)]",
  approved: "bg-[var(--success-soft)] text-[var(--success)]",
  rejected: "bg-[var(--danger-soft)] text-[var(--danger)]",
};

export const documentLabels: Record<components["schemas"]["DocumentType"], string> = {
  dni_front: "DNI frente",
  dni_back: "DNI dorso",
  residence_proof: "Comprobante de domicilio",
  affidavit: "Declaración jurada",
};

export function formatDate(value: string | null | undefined) {
  if (!value) {
    return "Sin fecha";
  }

  return new Intl.DateTimeFormat("es-AR", {
    dateStyle: "medium",
    timeStyle: value.includes("T") ? "short" : undefined,
  }).format(new Date(value));
}
