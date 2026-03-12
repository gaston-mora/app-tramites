"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, clientApiFetch } from "@/lib/api/client";
import { documentLabels } from "@/lib/domain";
import { documentUploadSchema } from "@/lib/validation";

type UploadValues = {
  type: "dni_front" | "dni_back" | "residence_proof" | "affidavit";
  file: FileList;
};

export default function DocumentUploadForm({
  procedureId,
}: {
  procedureId: string;
}) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const form = useForm<UploadValues>({
    resolver: zodResolver(documentUploadSchema),
  });

  return (
    <form
      className="space-y-4"
      onSubmit={form.handleSubmit(async (values) => {
        setError(null);
        try {
          const body = new FormData();
          body.append("type", values.type);
          body.append("file", values.file[0]);
          await clientApiFetch(`/procedures/${procedureId}/documents`, {
            method: "POST",
            body,
          });
          form.reset();
          router.refresh();
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "No se pudo cargar el archivo.");
        }
      })}
    >
      <div className="grid gap-4 md:grid-cols-[1fr_1fr_auto]">
        <select className="form-control" {...form.register("type")}>
          {Object.entries(documentLabels).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
        <input className="form-control" type="file" {...form.register("file")} />
        <button className="btn-primary" disabled={form.formState.isSubmitting} type="submit">
          {form.formState.isSubmitting ? "Subiendo..." : "Adjuntar"}
        </button>
      </div>
      {error ? <p className="text-sm text-danger">{error}</p> : null}
    </form>
  );
}
