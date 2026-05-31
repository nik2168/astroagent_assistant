import type { BirthDetails, ChatMessage, StreamEvent } from "../types";

const API_BASE = import.meta.env.VITE_API_URL || "";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export async function createSession(): Promise<{ id: string }> {
  return request("/api/sessions", { method: "POST" });
}

export async function saveBirthDetails(
  sessionId: string,
  data: { birth_date: string; birth_time?: string; place: string }
): Promise<BirthDetails> {
  return request(`/api/sessions/${sessionId}/birth`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export async function getBirthDetails(
  sessionId: string
): Promise<BirthDetails | null> {
  return request(`/api/sessions/${sessionId}/birth`);
}

export async function getMessages(sessionId: string): Promise<ChatMessage[]> {
  return request(`/api/sessions/${sessionId}/messages`);
}

export function streamChat(
  sessionId: string,
  message: string,
  onEvent: (event: StreamEvent) => void,
  onError: (err: Error) => void
): () => void {
  const controller = new AbortController();

  (async () => {
    try {
      const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/chat/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
        signal: controller.signal,
      });

      if (!res.ok) {
        throw new Error(`Stream failed: ${res.status}`);
      }

      const reader = res.body?.getReader();
      if (!reader) throw new Error("No response body");

      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        let eventType = "";
        for (const line of lines) {
          if (line.startsWith("event:")) {
            eventType = line.slice(6).trim();
          } else if (line.startsWith("data:")) {
            const data = line.slice(5).trim();
            try {
              const parsed = JSON.parse(data);
              onEvent(parsed as StreamEvent);
            } catch {
              if (eventType === "error") {
                onEvent({ type: "error", message: data });
              }
            }
          }
        }
      }
    } catch (e) {
      if ((e as Error).name !== "AbortError") {
        onError(e as Error);
      }
    }
  })();

  return () => controller.abort();
}
