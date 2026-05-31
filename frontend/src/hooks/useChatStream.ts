import { useCallback, useState } from "react";
import { streamChat } from "../api/client";
import type { ChatMessage, ToolEvent, StreamEvent } from "../types";

export function useChatStream(sessionId: string | null) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [tools, setTools] = useState<ToolEvent[]>([]);
  const [draft, setDraft] = useState("");

  const sendMessage = useCallback(
    (text: string) => {
      if (!sessionId || !text.trim() || streaming) return;

      setError(null);
      setStreaming(true);
      setTools([]);

      const userMsg: ChatMessage = { role: "user", content: text.trim() };
      setMessages((prev) => [...prev, userMsg]);
      setDraft("");

      let assistantContent = "";

      const abort = streamChat(
        sessionId,
        text.trim(),
        (event: StreamEvent) => {
          if (event.type === "token") {
            assistantContent += event.content;
            setMessages((prev) => {
              const copy = [...prev];
              const last = copy[copy.length - 1];
              if (last?.role === "assistant") {
                copy[copy.length - 1] = { ...last, content: assistantContent };
              } else {
                copy.push({ role: "assistant", content: assistantContent });
              }
              return copy;
            });
          } else if (event.type === "tool_start") {
            setTools((prev) => [
              ...prev,
              { name: event.name, status: "running", input: event.input },
            ]);
          } else if (event.type === "tool_end") {
            setTools((prev) =>
              prev.map((t) =>
                t.name === event.name
                  ? { ...t, status: "done", output: event.output }
                  : t
              )
            );
          } else if (event.type === "done") {
            if (event.content && !assistantContent) {
              assistantContent = event.content;
              setMessages((prev) => {
                const copy = [...prev];
                const last = copy[copy.length - 1];
                if (last?.role === "assistant") {
                  copy[copy.length - 1] = { ...last, content: assistantContent };
                } else {
                  copy.push({ role: "assistant", content: assistantContent });
                }
                return copy;
              });
            }
            setStreaming(false);
          } else if (event.type === "error") {
            setError(event.message);
            setStreaming(false);
          }
        },
        (err) => {
          setError(err.message);
          setStreaming(false);
        }
      );

      return abort;
    },
    [sessionId, streaming]
  );

  return {
    messages,
    setMessages,
    streaming,
    error,
    setError,
    tools,
    draft,
    setDraft,
    sendMessage,
  };
}
