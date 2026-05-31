import type { ChatMessage as Msg } from "../types";

export function ChatMessageBubble({ message }: { message: Msg }) {
  const isUser = message.role === "user";
  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? "bg-indigo-700 text-white rounded-br-md"
            : "bg-white border border-warm-200 text-warm-900 rounded-bl-md shadow-sm"
        }`}
      >
        <p className="whitespace-pre-wrap">{message.content}</p>
        {message.tool_metadata?.tools_called?.length ? (
          <p className="text-xs mt-2 opacity-60">
            Tools: {message.tool_metadata.tools_called.join(", ")}
          </p>
        ) : null}
      </div>
    </div>
  );
}
