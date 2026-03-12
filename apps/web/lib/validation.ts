import { z } from "zod";

export const loginSchema = z.object({
  email: z.email("Ingresá un email válido."),
  password: z.string().min(8, "La contraseña debe tener al menos 8 caracteres."),
});

export const registerSchema = z.object({
  full_name: z.string().min(3, "Ingresá tu nombre completo."),
  email: z.email("Ingresá un email válido."),
  dni: z.string().min(7, "Ingresá un DNI válido."),
  password: z.string().min(8, "La contraseña debe tener al menos 8 caracteres."),
});

export const procedureSchema = z.object({
  procedure_type_id: z.string().min(1, "Seleccioná un tipo de trámite."),
  applicant_full_name: z.string().min(3, "Ingresá nombre y apellido."),
  applicant_email: z.email("Ingresá un email válido."),
  applicant_dni: z.string().min(7, "Ingresá un DNI válido."),
  applicant_birth_date: z.string().min(1, "Ingresá la fecha de nacimiento."),
  applicant_phone: z.string().min(8, "Ingresá un teléfono válido."),
  address_street: z.string().min(2, "Ingresá la calle."),
  address_number: z.string().min(1, "Ingresá el número."),
  neighborhood: z.string().min(2, "Ingresá el barrio."),
  city: z.string().min(2, "Ingresá la ciudad."),
  province: z.string().min(2, "Ingresá la provincia."),
  postal_code: z.string().min(2, "Ingresá el código postal."),
  reference: z.string().max(255).optional().or(z.literal("")),
  declaration_truth: z.boolean().refine((value) => value, "Tenés que confirmar la declaración."),
});

export const documentUploadSchema = z.object({
  type: z.enum(["dni_front", "dni_back", "residence_proof", "affidavit"]),
  file: z
    .custom<FileList>()
    .refine((value) => value instanceof FileList && value.length > 0, "Seleccioná un archivo."),
});

export const observationSchema = z.object({
  comment: z.string().min(3, "Escribí un comentario."),
});

export const reviewSchema = z
  .object({
    next_status: z.enum(["in_review", "observed", "approved", "rejected"]),
    reason: z.string().max(1000).optional().or(z.literal("")),
  })
  .superRefine((value, ctx) => {
    if (value.next_status === "rejected" && !value.reason) {
      ctx.addIssue({
        code: "custom",
        message: "El rechazo requiere un motivo.",
        path: ["reason"],
      });
    }
  });

export type LoginValues = z.infer<typeof loginSchema>;
export type RegisterValues = z.infer<typeof registerSchema>;
export type ProcedureValues = z.infer<typeof procedureSchema>;
export type ObservationValues = z.infer<typeof observationSchema>;
export type ReviewValues = z.infer<typeof reviewSchema>;
