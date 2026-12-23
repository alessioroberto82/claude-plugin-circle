export interface RequestOptions {
  method: "GET" | "POST";
  headers: Record<string, string>;
  body?: string;
  timeoutMs?: number;
  redirect?: "follow" | "manual";
}

export async function httpClient(url: string, options: RequestOptions): Promise<Response> {
  const { timeoutMs, ...init } = options;
  return fetch(url, {
    ...init,
    signal: timeoutMs ? AbortSignal.timeout(timeoutMs) : undefined,
  });
}
