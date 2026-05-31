interface Props {
  value: string;
  onChange: (v: string) => void;
  onSend: () => void;
  disabled?: boolean;
  placeholder?: string;
}

export function ChatInput({ value, onChange, onSend, disabled, placeholder }: Props) {
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <div className="flex gap-2 items-end border-t border-warm-200 pt-4">
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={disabled}
        rows={2}
        placeholder={placeholder ?? "Ask about your chart, career, or today's energy…"}
        className="flex-1 resize-none rounded-xl border border-warm-200 px-4 py-3 text-sm focus:ring-2 focus:ring-indigo-100 focus:border-indigo-700 outline-none disabled:opacity-50"
      />
      <button
        type="button"
        onClick={onSend}
        disabled={disabled || !value.trim()}
        className="px-5 py-3 rounded-xl bg-saffron-500 text-white font-medium hover:bg-saffron-600 disabled:opacity-50 transition-colors"
      >
        Send
      </button>
    </div>
  );
}
