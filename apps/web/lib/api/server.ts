import { cookies } from "next/headers";

import { ApiError } from "@/lib/api/client";

const clientApiBase = process.env.NEXT_PUBLIC_API_BASE_PATH ?? "/api";
const appOrigin = process.env.APP_ORIGIN ?? "http://127.0.0.1:3000";

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail = "Ocurrió un error inesperado.";

    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload.detail) {
        detail = payload.detail;
      }
    } catch {
      detail = response.statusText || detail;
    }

    throw new ApiError(response.status, detail);
  }

  if (response.status === 204) {
    return null as T;
  }

  return (await response.json()) as T;
}

export async function serverApiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const cookieStore = await cookies();
  const response = await fetch(`${appOrigin}${clientApiBase}${path}`, {
    ...init,
    cache: "no-store",
    headers: {
      cookie: cookieStore.toString(),
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...init?.headers,
    },
  });

  return parseResponse<T>(response);
}
