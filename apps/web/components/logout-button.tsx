"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { clientApiFetch } from "@/lib/api/client";

export default function LogoutButton() {
  const router = useRouter();
  const [pending, setPending] = useState(false);

  return (
    <button
      className="btn-secondary text-sm"
      disabled={pending}
      onClick={async () => {
        setPending(true);
        try {
          await clientApiFetch("/auth/logout", { method: "POST" });
          router.push("/login");
          router.refresh();
        } finally {
          setPending(false);
        }
      }}
      type="button"
    >
      {pending ? "Cerrando..." : "Cerrar sesión"}
    </button>
  );
}
