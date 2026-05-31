import type { ReactNode } from "react";

export function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-warm-200 bg-white/80 backdrop-blur sticky top-0 z-10">
        <div className="max-w-3xl mx-auto px-4 py-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-saffron-200 to-indigo-100 flex items-center justify-center text-indigo-900 font-semibold text-lg">
            ✦
          </div>
          <div>
            <h1 className="text-xl font-semibold text-indigo-900">AstroAgent</h1>
            <p className="text-sm text-warm-800/70">Aradhana — your daily spiritual companion</p>
          </div>
        </div>
      </header>
      <main className="flex-1 max-w-3xl w-full mx-auto px-4 py-6 flex flex-col">
        {children}
      </main>
      <footer className="border-t border-warm-200 py-4 text-center text-sm text-warm-800/60">
        For reflection and guidance, not professional advice.
      </footer>
    </div>
  );
}
