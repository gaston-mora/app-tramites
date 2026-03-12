import Link from "next/link";

import InstitutionalLogo from "@/components/institutional-logo";
import RegisterForm from "@/components/register-form";
import { redirectAuthenticated } from "@/lib/auth";

export default async function RegisterPage() {
  await redirectAuthenticated();

  return (
    <main className="page-shell">
      <div className="mx-auto grid max-w-5xl gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <section className="glass-panel rounded-[32px] p-8">
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <div className="rounded-[18px] border border-line bg-white/90 p-2">
                <InstitutionalLogo className="h-12 w-12" title="Logo institucional de registro" />
              </div>
              <div className="text-xs uppercase tracking-[0.2em] text-muted">Registro de usuario</div>
            </div>
            <h1 className="font-display text-4xl text-foreground">Creá tu cuenta para iniciar el trámite</h1>
            <p className="text-sm text-muted">
              El alta genera una sesión autenticada para guardar un borrador, adjuntar documentación y
              continuar el expediente sin perder seguimiento.
            </p>
          </div>
          <div className="mt-8">
            <RegisterForm />
          </div>
        </section>
        <section className="glass-panel rounded-[32px] p-8">
          <div className="space-y-4 text-sm text-muted">
            <div className="text-xs uppercase tracking-[0.2em]">Requisitos de presentación</div>
            <ul className="space-y-3">
              <li>DNI</li>
              <li>Comprobante del domicilio</li>
              <li>Una declaración jurada simple</li>
            </ul>
            <Link className="btn-secondary inline-flex" href="/login">
              Ya tengo cuenta
            </Link>
          </div>
        </section>
      </div>
    </main>
  );
}
