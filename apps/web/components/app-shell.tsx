import Link from "next/link";

import type { ApiUser } from "@/lib/auth";
import InstitutionalLogo from "@/components/institutional-logo";
import LogoutButton from "@/components/logout-button";

export default function AppShell({
  user,
  title,
  eyebrow,
  children,
  actions,
}: {
  user: ApiUser;
  title: string;
  eyebrow: string;
  children: React.ReactNode;
  actions?: React.ReactNode;
}) {
  return (
    <main className="page-shell">
      <div className="mx-auto flex max-w-7xl flex-col gap-6">
        <section className="glass-panel overflow-hidden rounded-[24px]">
          <div className="bg-[linear-gradient(180deg,var(--accent-strong),#234f79)] px-6 py-5 text-white">
            <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
              <div className="flex items-center gap-4">
                <div className="rounded-[16px] border border-white/10 bg-white/96 p-2 shadow-[0_10px_20px_rgba(23,60,93,0.16)]">
                  <InstitutionalLogo className="h-14 w-14" title="Logo del sistema de certificado de domicilio" />
                </div>
                <div className="space-y-2">
                  <div className="text-[11px] uppercase tracking-[0.28em] text-sky-100">
                    Plataforma institucional
                  </div>
                  <div className="text-lg font-semibold">Sistema de Certificado de Domicilio</div>
                </div>
              </div>
              <div className="rounded-[12px] border border-white/10 bg-white/7 px-4 py-3 text-sm text-sky-50">
                Usuario activo: <span className="font-semibold text-white">{user.full_name}</span>
              </div>
            </div>
          </div>
          <div className="p-6">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div className="space-y-3">
                <div className="text-xs uppercase tracking-[0.22em] text-muted">{eyebrow}</div>
                <h1 className="font-display text-4xl leading-none text-foreground">{title}</h1>
                <p className="max-w-2xl text-sm text-muted">
                  Sesión autenticada con permisos de{" "}
                  <span className="font-semibold capitalize text-foreground">{user.role}</span>.
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-3">
                <Link className="btn-secondary text-sm" href="/panel">
                  Panel
                </Link>
                {user.role !== "citizen" ? (
                  <Link className="btn-secondary text-sm" href="/interno/solicitudes">
                    Solicitudes
                  </Link>
                ) : null}
                {user.role === "admin" ? (
                  <Link className="btn-secondary text-sm" href="/admin/tipos-tramite">
                    Tipos de trámite
                  </Link>
                ) : null}
                <LogoutButton />
              </div>
            </div>
            {actions ? <div className="mt-5 border-t border-line pt-5">{actions}</div> : null}
          </div>
        </section>
        {children}
      </div>
    </main>
  );
}
