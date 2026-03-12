import Link from "next/link";

import InstitutionalLogo from "@/components/institutional-logo";
import LoginForm from "@/components/login-form";
import { redirectAuthenticated } from "@/lib/auth";

export default async function LoginPage() {
  await redirectAuthenticated();

  return (
    <main className="page-shell">
      <div className="mx-auto grid max-w-5xl gap-6 lg:grid-cols-[0.9fr_1.1fr]">
        <section className="glass-panel rounded-[32px] p-8">
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <div className="rounded-[18px] border border-line bg-white/90 p-2">
                <InstitutionalLogo className="h-12 w-12" title="Logo institucional de acceso" />
              </div>
              <div className="text-xs uppercase tracking-[0.2em] text-muted">Acceso autenticado</div>
            </div>
            <h1 className="font-display text-4xl text-foreground">Volvé al panel del trámite</h1>
            <p className="text-sm text-muted">
              Ingresá con tu cuenta para consultar el expediente, adjuntar respaldo documental o revisar
              actuaciones según tu perfil.
            </p>
          </div>
          <div className="mt-8">
            <LoginForm />
          </div>
        </section>
        <section className="glass-panel rounded-[32px] p-8">
          <div className="space-y-4 text-sm text-muted">
            <div className="text-xs uppercase tracking-[0.2em]">Resguardo operativo</div>
            <p>
              La primera versión conserva autenticación por sesión, historial de cambios y seguimiento de
              observaciones para sostener un circuito controlado.
            </p>
            <Link className="btn-secondary inline-flex" href="/registro">
              Crear una cuenta nueva
            </Link>
          </div>
        </section>
      </div>
    </main>
  );
}
