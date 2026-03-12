import type { NextRequest } from "next/server";
import { NextResponse } from "next/server";

const protectedPrefixes = ["/panel", "/tramites", "/interno", "/admin"];
const authPages = ["/login", "/registro"];
const sessionCookieName = process.env.APP_SESSION_COOKIE_NAME ?? "certdom_session";

export function proxy(request: NextRequest) {
  const hasSession = Boolean(request.cookies.get(sessionCookieName)?.value);
  const { pathname } = request.nextUrl;

  if (protectedPrefixes.some((prefix) => pathname.startsWith(prefix)) && !hasSession) {
    return NextResponse.redirect(new URL("/login", request.url));
  }

  if (authPages.some((page) => pathname.startsWith(page)) && hasSession) {
    return NextResponse.redirect(new URL("/panel", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/panel/:path*", "/tramites/:path*", "/interno/:path*", "/admin/:path*", "/login", "/registro"],
};
