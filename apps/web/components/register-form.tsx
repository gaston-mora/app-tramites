"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, clientApiFetch } from "@/lib/api/client";
import type { components } from "@/lib/api/generated";
import { registerSchema, type RegisterValues } from "@/lib/validation";

export default function RegisterForm() {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const form = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      full_name: "",
      email: "",
      dni: "",
      password: "",
    },
  });

  return (
    <form
      className="space-y-4"
      onSubmit={form.handleSubmit(async (values) => {
        setError(null);
        try {
          await clientApiFetch<components["schemas"]["AuthenticatedUserResponse"]>("/auth/register", {
            method: "POST",
            body: JSON.stringify(values),
          });
          router.push("/panel");
          router.refresh();
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "No se pudo crear la cuenta.");
        }
      })}
    >
      <div className="grid gap-4 md:grid-cols-2">
        <div className="space-y-2">
          <label className="text-sm font-semibold text-foreground" htmlFor="full_name">
            Nombre completo
          </label>
          <input className="form-control" id="full_name" {...form.register("full_name")} />
          <p className="text-sm text-danger">{form.formState.errors.full_name?.message}</p>
        </div>
        <div className="space-y-2">
          <label className="text-sm font-semibold text-foreground" htmlFor="dni">
            DNI
          </label>
          <input className="form-control" id="dni" {...form.register("dni")} />
          <p className="text-sm text-danger">{form.formState.errors.dni?.message}</p>
        </div>
      </div>
      <div className="space-y-2">
        <label className="text-sm font-semibold text-foreground" htmlFor="email">
          Email
        </label>
        <input className="form-control" id="email" type="email" {...form.register("email")} />
        <p className="text-sm text-danger">{form.formState.errors.email?.message}</p>
      </div>
      <div className="space-y-2">
        <label className="text-sm font-semibold text-foreground" htmlFor="password">
          Contraseña
        </label>
        <input className="form-control" id="password" type="password" {...form.register("password")} />
        <p className="text-sm text-danger">{form.formState.errors.password?.message}</p>
      </div>
      {error ? <p className="rounded-2xl bg-[var(--danger-soft)] px-4 py-3 text-sm text-danger">{error}</p> : null}
      <button className="btn-primary w-full" disabled={form.formState.isSubmitting} type="submit">
        {form.formState.isSubmitting ? "Creando cuenta..." : "Crear cuenta"}
      </button>
    </form>
  );
}
