"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, clientApiFetch } from "@/lib/api/client";
import type { components } from "@/lib/api/generated";
import { procedureSchema, type ProcedureValues } from "@/lib/validation";

type ProcedureType = components["schemas"]["ProcedureTypeRead"];
type Procedure = components["schemas"]["ProcedureRead"];

type ProcedureFormProps = {
  mode: "create" | "edit";
  procedureTypes: ProcedureType[];
  procedure?: Procedure;
};

export default function ProcedureForm({ mode, procedureTypes, procedure }: ProcedureFormProps) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);

  const form = useForm<ProcedureValues>({
    resolver: zodResolver(procedureSchema),
    defaultValues: {
      procedure_type_id: procedure?.procedure_type_id ?? procedureTypes[0]?.id ?? "",
      applicant_full_name: procedure?.applicant_full_name ?? "",
      applicant_email: procedure?.applicant_email ?? "",
      applicant_dni: procedure?.applicant_dni ?? "",
      applicant_birth_date: procedure?.applicant_birth_date ?? "",
      applicant_phone: procedure?.applicant_phone ?? "",
      address_street: procedure?.address_street ?? "",
      address_number: procedure?.address_number ?? "",
      neighborhood: procedure?.neighborhood ?? "",
      city: procedure?.city ?? "",
      province: procedure?.province ?? "",
      postal_code: procedure?.postal_code ?? "",
      reference: procedure?.reference ?? "",
      declaration_truth: procedure?.declaration_truth ?? false,
    },
  });

  return (
    <form
      className="space-y-6"
      onSubmit={form.handleSubmit(async (values) => {
        setError(null);
        try {
          const payload = await clientApiFetch<Procedure>(mode === "create" ? "/procedures" : `/procedures/${procedure?.id}`, {
            method: mode === "create" ? "POST" : "PATCH",
            body: JSON.stringify(values),
          });

          router.push(`/tramites/${payload.id}`);
          router.refresh();
        } catch (err) {
          setError(err instanceof ApiError ? err.message : "No se pudo guardar el trámite.");
        }
      })}
    >
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="glass-panel rounded-[24px] p-5">
          <div className="mb-4">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Formulario ciudadano</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Datos personales</h2>
          </div>
          <div className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-semibold" htmlFor="procedure_type_id">
                Tipo de trámite
              </label>
              <select className="form-control" disabled={mode === "edit"} id="procedure_type_id" {...form.register("procedure_type_id")}>
                {procedureTypes.map((type) => (
                  <option key={type.id} value={type.id}>
                    {type.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-semibold" htmlFor="applicant_full_name">
                Nombre y apellido
              </label>
              <input className="form-control" id="applicant_full_name" {...form.register("applicant_full_name")} />
            </div>
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="applicant_email">
                  Email
                </label>
                <input className="form-control" id="applicant_email" type="email" {...form.register("applicant_email")} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="applicant_dni">
                  DNI
                </label>
                <input className="form-control" id="applicant_dni" {...form.register("applicant_dni")} />
              </div>
            </div>
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="applicant_birth_date">
                  Fecha de nacimiento
                </label>
                <input className="form-control" id="applicant_birth_date" type="date" {...form.register("applicant_birth_date")} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="applicant_phone">
                  Teléfono
                </label>
                <input className="form-control" id="applicant_phone" {...form.register("applicant_phone")} />
              </div>
            </div>
          </div>
        </section>
        <section className="glass-panel rounded-[24px] p-5">
          <div className="mb-4">
            <div className="text-xs uppercase tracking-[0.2em] text-muted">Domicilio declarado</div>
            <h2 className="mt-2 text-2xl font-semibold text-foreground">Datos del domicilio</h2>
          </div>
          <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="address_street">
                  Calle
                </label>
                <input className="form-control" id="address_street" {...form.register("address_street")} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="address_number">
                  Número
                </label>
                <input className="form-control" id="address_number" {...form.register("address_number")} />
              </div>
            </div>
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="neighborhood">
                  Barrio
                </label>
                <input className="form-control" id="neighborhood" {...form.register("neighborhood")} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="city">
                  Ciudad
                </label>
                <input className="form-control" id="city" {...form.register("city")} />
              </div>
            </div>
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="province">
                  Provincia
                </label>
                <input className="form-control" id="province" {...form.register("province")} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-semibold" htmlFor="postal_code">
                  Código postal
                </label>
                <input className="form-control" id="postal_code" {...form.register("postal_code")} />
              </div>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-semibold" htmlFor="reference">
                Referencia adicional
              </label>
              <textarea className="form-control min-h-24" id="reference" {...form.register("reference")} />
            </div>
            <label className="flex items-start gap-3 rounded-[20px] border border-line bg-white/70 px-4 py-4 text-sm text-muted">
              <input className="mt-1 h-4 w-4" type="checkbox" {...form.register("declaration_truth")} />
              <span>
                Declaro que la información consignada es verdadera y autorizo su validación para el trámite.
              </span>
            </label>
          </div>
        </section>
      </div>

      {error ? <p className="rounded-2xl bg-[var(--danger-soft)] px-4 py-3 text-sm text-danger">{error}</p> : null}
      <div className="flex flex-wrap gap-3">
        <button className="btn-primary" disabled={form.formState.isSubmitting} type="submit">
          {form.formState.isSubmitting ? "Guardando..." : mode === "create" ? "Crear borrador" : "Guardar cambios"}
        </button>
      </div>
    </form>
  );
}
