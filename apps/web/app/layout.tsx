import type { Metadata } from "next";
import { Public_Sans, Source_Serif_4 } from "next/font/google";
import "./globals.css";

const displayFont = Source_Serif_4({
  variable: "--font-display",
  subsets: ["latin"],
});

const sansFont = Public_Sans({
  variable: "--font-sans",
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "Certificado de Domicilio",
  description: "Sistema online para solicitar, revisar y emitir certificados de domicilio.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es">
      <body className={`${displayFont.variable} ${sansFont.variable}`}>{children}</body>
    </html>
  );
}
