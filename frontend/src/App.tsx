import { useCallback, useEffect, useState } from "react";
import {
  createSession,
  getBirthDetails,
  getMessages,
  saveBirthDetails,
} from "./api/client";
import { BirthDetailsForm } from "./components/BirthDetailsForm";
import { ChatInput } from "./components/ChatInput";
import { ChatMessageBubble } from "./components/ChatMessage";
import { Layout } from "./components/Layout";
import { ToolActivity } from "./components/ToolActivity";
import { useChatStream } from "./hooks/useChatStream";
import type { BirthDetails } from "./types";

const SESSION_KEY = "astroagent_session_id";

export default function App() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [birth, setBirth] = useState<BirthDetails | null>(null);
  const [birthLoading, setBirthLoading] = useState(false);
  const [initError, setInitError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  const {
    messages,
    setMessages,
    streaming,
    error,
    setError,
    tools,
    draft,
    setDraft,
    sendMessage,
  } = useChatStream(sessionId);

  useEffect(() => {
    async function init() {
      try {
        let sid = localStorage.getItem(SESSION_KEY);
        if (!sid) {
          const { id } = await createSession();
          sid = id;
          localStorage.setItem(SESSION_KEY, sid);
        }
        setSessionId(sid);
        const bd = await getBirthDetails(sid);
        if (bd) setBirth(bd);
        const hist = await getMessages(sid);
        if (hist.length) setMessages(hist);
      } catch (e) {
        setInitError((e as Error).message);
      } finally {
        setReady(true);
      }
    }
    init();
  }, [setMessages]);

  const handleBirthSubmit = useCallback(
    async (data: { birth_date: string; birth_time?: string; place: string }) => {
      if (!sessionId) return;
      setBirthLoading(true);
      setError(null);
      try {
        const saved = await saveBirthDetails(sessionId, data);
        setBirth(saved);
      } catch (e) {
        setError((e as Error).message);
      } finally {
        setBirthLoading(false);
      }
    },
    [sessionId, setError]
  );

  if (!ready) {
    return (
      <Layout>
        <div className="flex-1 flex items-center justify-center text-warm-800/60">
          Awakening the stars…
        </div>
      </Layout>
    );
  }

  if (initError) {
    return (
      <Layout>
        <div className="bg-red-50 text-red-800 rounded-xl p-4">{initError}</div>
      </Layout>
    );
  }

  if (!birth) {
    return (
      <Layout>
        <BirthDetailsForm onSubmit={handleBirthSubmit} loading={birthLoading} />
        {error && (
          <p className="mt-4 text-red-600 text-sm text-center">{error}</p>
        )}
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="flex-1 flex flex-col min-h-0 gap-4">
        <div className="text-xs text-warm-800/60 text-center">
          Born {birth.birth_date}
          {birth.birth_time ? ` at ${birth.birth_time}` : ""} · {birth.place}
        </div>

        <div className="flex-1 overflow-y-auto space-y-4 min-h-[300px]">
          {messages.length === 0 && (
            <p className="text-center text-warm-800/50 text-sm py-8">
              Welcome. Ask about your chart, career, relationships, or today's cosmic
              energy.
            </p>
          )}
          {messages.map((m, i) => (
            <ChatMessageBubble key={i} message={m} />
          ))}
          {streaming && !messages.some((m) => m.role === "assistant" && m.content) && (
            <div className="flex justify-start">
              <div className="bg-white border border-warm-200 rounded-2xl px-4 py-3 text-sm text-warm-800/50 animate-pulse">
                Reading the sky…
              </div>
            </div>
          )}
        </div>

        <ToolActivity tools={tools} />

        {error && (
          <div className="bg-red-50 text-red-800 rounded-lg px-4 py-2 text-sm flex justify-between items-center">
            <span>{error}</span>
            <button
              type="button"
              className="underline text-xs"
              onClick={() => setError(null)}
            >
              Dismiss
            </button>
          </div>
        )}

        <ChatInput
          value={draft}
          onChange={setDraft}
          onSend={() => sendMessage(draft)}
          disabled={streaming}
        />
      </div>
    </Layout>
  );
}
