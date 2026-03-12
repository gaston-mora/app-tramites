import { redirect } from "next/navigation";

import { ApiError } from "@/lib/api/client";
import type { components } from "@/lib/api/generated";
import { serverApiFetch } from "@/lib/api/server";

export type ApiUser = components["schemas"]["UserRead"];

export async function getSessionUser(): Promise<ApiUser | null> {
  try {
    const payload = await serverApiFetch<components["schemas"]["AuthenticatedUserResponse"]>("/auth/me");
    return payload.user;
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      return null;
    }
    throw error;
  }
}

export async function requireUser() {
  const user = await getSessionUser();
  if (!user) {
    redirect("/login");
  }
  return user;
}

export async function redirectAuthenticated() {
  const user = await getSessionUser();
  if (user) {
    redirect("/panel");
  }
}

export async function requireRole(...roles: components["schemas"]["UserRole"][]) {
  const user = await requireUser();
  if (!roles.includes(user.role)) {
    redirect("/panel");
  }
  return user;
}
