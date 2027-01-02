// Defines typed frontend requests for owner session authentication.
// Public signup is intentionally not included in the first version.

import { apiFetch } from "@/lib/api";

/** Basic identity information returned for a signed-in owner. */
export interface OwnerAccount {
  id: number;
  username: string;
}

/** Credentials submitted to the owner login endpoint. */
export interface LoginCredentials {
  username: string;
  password: string;
}

/** Ask Django whether an owner session is currently active. */
export async function getCurrentUser(): Promise<OwnerAccount> {
  return apiFetch<OwnerAccount>("/auth/me/");
}

/** Sign in the owner and return their account identity. */
export async function loginOwner(
  credentials: LoginCredentials,
): Promise<OwnerAccount> {
  return apiFetch<OwnerAccount>("/auth/login/", {
    method: "POST",
    body: JSON.stringify(credentials),
  });
}

/** End the current owner session in Django. */
export async function logoutOwner(): Promise<{ detail: string }> {
  return apiFetch<{ detail: string }>("/auth/logout/", {
    method: "POST",
  });
}