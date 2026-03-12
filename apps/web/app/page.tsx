import Link from "next/link";

import InstitutionalLogo from "@/components/institutional-logo";
import { getSessionUser } from "@/lib/auth";

export default async function HomePage() {
  const user = await getSessionUser();

  return (
    <main className="page-shell">
      <div className="mx-auto grid max-w-7xl gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <section className="glass-panel rounded-[30px] p-8 lg:p-12">
          <div className="hero-grid">
            <div className="flex items-center gap-4">
              <div className="rounded-[20px] border border-line bg-white/96 p-3 shadow-[0_12px_24px_rgba(29,49,69,0.08)]">
                <InstitutionalLogo className="h-[4.5rem] w-[4.5rem] sm:h-20 sm:w-20" title="Logo institucional del trámite" />
              </div>
              <div className="text-sm uppercase tracking-[0.26em] text-[var(--accent-strong)]">
                Certificado de domicilio
              </div>
            </div>
            <div className="inline-flex w-fit items-center rounded-[10px] border border-line bg-[var(--accent-soft)] px-4 py-2 text-xs font-semibold uppercase tracking-[0.22em] text-[var(--accent-strong)]">
              Servicio oficial · gestión documentada
            </div>
            <h1 className="max-w-3xl font-display text-5xl leading-[0.95] text-foreground sm:text-6xl">
              Solicitud oficial del certificado de domicilio con validación documental y trazabilidad administrativa.
            </h1>
            <p className="max-w-2xl text-lg text-muted">
              La plataforma ordena la presentación ciudadana, la revisión de respaldo y la emisión final
              dentro de un circuito sobrio, verificable y preparado para atención pública.
            </p>
            <div className="security-strip grid gap-3 rounded-[16px] p-4 md:grid-cols-3">
              {[
                ["Institucionalidad", "Interfaz formal, lenguaje administrativo y criterios uniformes."],
                ["Seguridad", "Sesión autenticada, resguardo documental y seguimiento de acciones."],
                ["Sobriedad", "Diseño contenido, jerarquías claras y foco en la gestión del trámite."],
              ].map(([title, description]) => (
                <div key={title}>
                  <div className="text-sm font-semibold text-foreground">{title}</div>
                  <div className="mt-1 text-sm text-muted">{description}</div>
                </div>
              ))}
            </div>
            <div className="flex flex-wrap gap-3">
              <Link className="btn-primary" href={user ? "/panel" : "/registro"}>
                {user ? "Ir al panel" : "Crear cuenta"}
              </Link>
              <Link className="btn-secondary" href={user ? "/tramites/nuevo" : "/login"}>
                {user ? "Nuevo trámite" : "Ya tengo cuenta"}
              </Link>
            </div>
            <div className="grid gap-3 pt-4 md:grid-cols-3">
              {[
                ["Ingreso documentado", "Formulario estructurado y requisitos visibles."],
                ["Control interno", "Observaciones, decisiones y trazabilidad registradas."],
                ["Emisión oficial", "Certificado PDF disponible tras aprobación administrativa."],
              ].map(([title, description]) => (
                <div className="rounded-[18px] border border-line bg-[var(--panel-subtle)] px-4 py-4" key={title}>
                  <div className="text-sm font-semibold text-foreground">{title}</div>
                  <div className="mt-2 text-sm text-muted">{description}</div>
                </div>
              ))}
            </div>
          </div>
        </section>
        <section className="glass-panel rounded-[30px] p-8">
          <div className="space-y-5">
            <div>
              <div className="text-xs uppercase tracking-[0.22em] text-muted">Garantías operativas</div>
              <h2 className="mt-2 text-3xl font-semibold text-foreground">Un entorno claro, seguro y orientado a expediente</h2>
            </div>
            <div className="rounded-[20px] border border-line bg-[linear-gradient(180deg,rgba(255,255,255,0.98),rgba(237,244,250,0.96))] p-4">
              <div className="flex items-center gap-4">
                <InstitutionalLogo className="h-16 w-16 shrink-0" title="Identidad visual institucional" />
                <p className="text-sm text-muted">
                  Identidad visual integrada para reforzar lectura institucional, continuidad del servicio
                  y reconocimiento de la operatoria oficial.
                </p>
              </div>
            </div>
            <ul className="space-y-4 text-sm text-muted">
              <li className="rounded-[22px] border border-line bg-white/70 p-4">
                Presentación estructurada de datos personales, domicilio y declaración de veracidad.
              </li>
              <li className="rounded-[22px] border border-line bg-white/70 p-4">
                Admisión documental con requisitos explícitos y validación previa al envío.
              </li>
              <li className="rounded-[22px] border border-line bg-white/70 p-4">
                Seguimiento interno con observaciones, aprobación o rechazo fundado y registrado.
              </li>
              <li className="rounded-[22px] border border-line bg-white/70 p-4">
                Emisión institucional del certificado aprobado en formato PDF con disponibilidad de descarga.
              </li>
            </ul>
          </div>
        </section>
      </div>
    </main>
  );
}
