/** Fetch wrapper for the FastAPI backend (`/api/v1`, same origin via the Vite/Nginx proxy). */

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

type Query = Record<string, string | number | boolean | null | undefined | string[]>;
export interface RequestOptions {
  method?: "GET" | "POST" | "PUT" | "DELETE";
  body?: unknown;
  query?: Query;
  /** send the admin bearer token */
  admin?: boolean;
}

let adminToken: () => string | null = () => null;
let onAdminUnauthorized: () => void = () => {};

/** Wired by the admin store, so this module stays free of UI/state imports. */
export function configureAdminAuth(getToken: () => string | null, onUnauthorized: () => void) {
  adminToken = getToken;
  onAdminUnauthorized = onUnauthorized;
}

export const API_BASE = "/api/v1";

export function queryString(query: Query = {}) {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(query)) {
    if (Array.isArray(v)) {
      if (v.length) p.set(k, v.join(","));
    } else if (v !== undefined && v !== null && v !== "" && v !== false) p.set(k, String(v));
  }
  const s = p.toString();
  return s ? `?${s}` : "";
}

function messageOf(status: number, data: unknown): string {
  const detail = (data as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail[0]) {
    const d = detail[0] as { loc?: (string | number)[]; msg?: string };
    const field = d.loc?.at(-1);
    const msg = (d.msg ?? "invalid value").replace(/^Value error, /, "");
    return field && field !== "body" ? `${field}: ${msg}` : msg;
  }
  return `Something went wrong (${status}).`;
}

export async function request<T = unknown>(path: string, opts: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = {};
  if (opts.body !== undefined) headers["Content-Type"] = "application/json";
  if (opts.admin) {
    const token = adminToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}${queryString(opts.query)}`, {
    method: opts.method ?? (opts.body !== undefined ? "POST" : "GET"),
    headers,
    body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
  });
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    if (res.status === 401 && opts.admin) onAdminUnauthorized();
    throw new ApiError(res.status, messageOf(res.status, data));
  }
  return data as T;
}

export const errMsg = (e: unknown) => (e instanceof Error ? e.message : "Something went wrong.");
