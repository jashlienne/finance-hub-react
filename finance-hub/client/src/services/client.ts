export class ApiError extends Error {
  constructor(public status: number, public code: string, message: string) { super(message); }
}

const getCookie = (name: string) =>
  typeof document === "undefined" ? "" : (document.cookie.split("; ").find((c) => c.startsWith(name + "="))?.split("=")[1] ?? "");

export async function api<T>(path: string, init: RequestInit & { json?: unknown } = {}): Promise<T> {
  const method = (init.method ?? "GET").toUpperCase();
  const headers: Record<string, string> = { Accept: "application/json" };
  if (init.json !== undefined) headers["Content-Type"] = "application/json";
  if (method !== "GET") headers["X-CSRFToken"] = getCookie("csrftoken");
  const res = await fetch(`/api/v1${path}`, {
    ...init, method, headers: { ...headers, ...(init.headers as Record<string, string>) },
    body: init.json !== undefined ? JSON.stringify(init.json) : init.body, credentials: "same-origin",
  });
  if (res.status === 204) return undefined as T;
  const text = await res.text();
  const body = text && res.headers.get("content-type")?.includes("json") ? JSON.parse(text) : text;
  if (!res.ok) throw new ApiError(res.status, body?.code ?? "error", body?.detail ?? body?.message ?? "Something went wrong.");
  return body as T;
}
