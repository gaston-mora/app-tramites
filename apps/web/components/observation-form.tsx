"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, clientApiFetch } from "@/lib/api/client";
import { observationSchema, type ObservationValues } from "@/lib/validation";

export default function ObservationForm({
  procedureId,
  label,
}: {
  procedureId: string;
  label: string;
}) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const form = useForm<ObservationValues>({
    resolver: zodResolver(observationSchema),
    defaultValues: {
      comment: "",
    },
  });

  return (
    <form
      className="space-y-3"
      onSubmit={form.handleSubmit(async (values) => {
        setError(null);
        try {
          await clientApiFetch(`/procedures/${procedureId}/observations`, {
            method: "POST",
            body: JSON.stringify(values),
          });
          form.reset();
          router.refresh();
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "No se pudo guardar la observación.");
        }
      })}
    >
      <label className="text-sm font-semibold text-foreground" htmlFor={`observation-${procedureId}`}>
        {label}
      </label>
      <textarea className="form-control min-h-28" id={`observation-${procedureId}`} {...form.register("comment")} />
      {error ? <p className="text-sm text-danger">{error}</p> : null}
      <button className="btn-secondary" disabled={form.formState.isSubmitting} type="submit">
        {form.formState.isSubmitting ? "Guardando..." : "Enviar comentario"}
      </button>
    </form>
  );
}
