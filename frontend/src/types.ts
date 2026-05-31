export interface BirthDetails {
  birth_date: string;
  birth_time: string | null;
  place: string;
  latitude: number;
  longitude: number;
  timezone: string;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  tool_metadata?: { tools_called?: string[] };
}

export interface ToolEvent {
  name: string;
  status: "running" | "done";
  input?: unknown;
  output?: string;
}

export type StreamEvent =
  | { type: "token"; content: string }
  | { type: "tool_start"; name: string; input?: unknown }
  | { type: "tool_end"; name: string; output?: string }
  | { type: "done"; content: string }
  | { type: "error"; message: string };
