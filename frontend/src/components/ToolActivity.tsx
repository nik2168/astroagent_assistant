import type { ToolEvent } from "../types";

export function ToolActivity({ tools }: { tools: ToolEvent[] }) {
  if (!tools.length) return null;

  return (
    <div className="bg-warm-100/80 rounded-xl p-3 space-y-2 border border-warm-200">
      <p className="text-xs font-medium text-indigo-900 uppercase tracking-wide">
        Cosmic instruments
      </p>
      {tools.map((t, i) => (
        <details key={`${t.name}-${i}`} className="text-sm bg-white rounded-lg p-2 border border-warm-200">
          <summary className="cursor-pointer flex items-center gap-2">
            <span
              className={`w-2 h-2 rounded-full ${
                t.status === "running" ? "bg-saffron-500 animate-pulse" : "bg-green-500"
              }`}
            />
            <span className="font-mono text-xs">{t.name}</span>
            <span className="text-warm-800/50 text-xs">
              {t.status === "running" ? "running…" : "done"}
            </span>
          </summary>
          {t.output && (
            <pre className="mt-2 text-xs overflow-x-auto text-warm-800/80 whitespace-pre-wrap">
              {t.output.slice(0, 300)}
            </pre>
          )}
        </details>
      ))}
    </div>
  );
}
