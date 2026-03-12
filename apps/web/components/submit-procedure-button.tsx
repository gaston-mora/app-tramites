"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { ApiError, clientApiFetch } from "@/lib/api/client";

export default function SubmitProcedureButton({
  procedureId,
}: {
  procedureId: string;
}) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  return (
    <div className="space-y-3">
      {error ? <p className="text-sm text-danger">{error}</p> : null}
      <button
        className="btn-primary"
        disabled={pending}
        onClick={async () => {
          setPending(true);
          setError(null);
          try {
            await clientApiFetch(`/procedures/${procedureId}/submit`, { method: "POST" });
            router.refresh();
          } catch (err) {
            setError(err instanceof ApiError ? err.message : "No se pudo enviar el trámite.");
          } finally {
            setPending(false);
          }
        }}
        type="button"
      >
        {pending ? "Enviando..." : "Enviar trámite"}
      </button>
    </div>
  );
}
