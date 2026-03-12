"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm, useWatch } from "react-hook-form";

import { ApiError, clientApiFetch } from "@/lib/api/client";
import { reviewSchema, type ReviewValues } from "@/lib/validation";

export default function ReviewActions({
  procedureId,
}: {
  procedureId: string;
}) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const form = useForm<ReviewValues>({
    resolver: zodResolver(reviewSchema),
    defaultValues: {
      next_status: "in_review",
      reason: "",
    },
  });

  const nextStatus = useWatch({
    control: form.control,
    name: "next_status",
  });

  return (
    <form
      className="space-y-4"
      onSubmit={form.handleSubmit(async (values) => {
        setError(null);
        try {
          await clientApiFetch(`/procedures/${procedureId}/status`, {
            method: "POST",
            body: JSON.stringify(values),
          });
          router.refresh();
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "No se pudo actualizar el estado.");
        }
      })}
    >
      <div className="grid gap-4 md:grid-cols-[1fr_2fr]">
        <select className="form-control" {...form.register("next_status")}>
          <option value="in_review">Marcar en revisión</option>
          <option value="observed">Observar</option>
          <option value="approved">Aprobar</option>
          <option value="rejected">Rechazar</option>
        </select>
        <textarea
          className="form-control min-h-24"
          placeholder={
            nextStatus === "approved"
              ? "Comentario opcional"
              : nextStatus === "in_review"
                ? "Comentario opcional para el equipo"
                : "Motivo o indicaciones para el ciudadano"
          }
          {...form.register("reason")}
        />
      </div>
      {form.formState.errors.reason?.message ? (
        <p className="text-sm text-danger">{form.formState.errors.reason.message}</p>
      ) : null}
      {error ? <p className="text-sm text-danger">{error}</p> : null}
      <button className="btn-primary" disabled={form.formState.isSubmitting} type="submit">
        {form.formState.isSubmitting ? "Actualizando..." : "Aplicar cambio"}
      </button>
    </form>
  );
}
