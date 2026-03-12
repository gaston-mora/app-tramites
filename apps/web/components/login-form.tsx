"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, clientApiFetch } from "@/lib/api/client";
import type { components } from "@/lib/api/generated";
import { loginSchema, type LoginValues } from "@/lib/validation";

export default function LoginForm() {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const form = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  });

  return (
    <form
      className="space-y-4"
      onSubmit={form.handleSubmit(async (values) => {
        setError(null);
        try {
          await clientApiFetch<components["schemas"]["AuthenticatedUserResponse"]>("/auth/login", {
            method: "POST",
            body: JSON.stringify(values),
          });
          router.push("/panel");
          router.refresh();
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "No se pudo iniciar sesión.");
        }
      })}
    >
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
        {form.formState.isSubmitting ? "Ingresando..." : "Ingresar"}
      </button>
    </form>
  );
}
