import { useState } from "react";
import { z } from "zod";
import type { BirthDetails } from "../types";

const schema = z.object({
  birth_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Use YYYY-MM-DD"),
  birth_time: z.string().optional(),
  place: z.string().min(2, "Place is required"),
});

interface Props {
  onSubmit: (data: {
    birth_date: string;
    birth_time?: string;
    place: string;
  }) => Promise<void>;
  initial?: BirthDetails | null;
  loading?: boolean;
}

export function BirthDetailsForm({ onSubmit, initial, loading }: Props) {
  const [birthDate, setBirthDate] = useState(initial?.birth_date ?? "");
  const [birthTime, setBirthTime] = useState(initial?.birth_time ?? "");
  const [place, setPlace] = useState(initial?.place ?? "");
  const [errors, setErrors] = useState<Record<string, string>>({});

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = schema.safeParse({
      birth_date: birthDate,
      birth_time: birthTime || undefined,
      place,
    });
    if (!parsed.success) {
      const fieldErrors: Record<string, string> = {};
      parsed.error.issues.forEach((i) => {
        fieldErrors[i.path[0] as string] = i.message;
      });
      setErrors(fieldErrors);
      return;
    }
    setErrors({});
    await onSubmit({
      birth_date: parsed.data.birth_date,
      birth_time: parsed.data.birth_time,
      place: parsed.data.place,
    });
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white rounded-2xl border border-warm-200 p-6 shadow-sm space-y-4"
    >
      <h2 className="text-lg font-semibold text-indigo-900">Your birth details</h2>
      <p className="text-sm text-warm-800/70">
        Share when and where you were born so we can read the sky that welcomed you.
      </p>

      <div>
        <label className="block text-sm font-medium mb-1">Date of birth</label>
        <input
          type="date"
          value={birthDate}
          onChange={(e) => setBirthDate(e.target.value)}
          className="w-full rounded-lg border border-warm-200 px-3 py-2 focus:ring-2 focus:ring-indigo-100 focus:border-indigo-700 outline-none"
          required
        />
        {errors.birth_date && (
          <p className="text-red-600 text-sm mt-1">{errors.birth_date}</p>
        )}
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">
          Time of birth <span className="text-warm-800/50">(optional)</span>
        </label>
        <input
          type="time"
          value={birthTime}
          onChange={(e) => setBirthTime(e.target.value)}
          className="w-full rounded-lg border border-warm-200 px-3 py-2 focus:ring-2 focus:ring-indigo-100 focus:border-indigo-700 outline-none"
        />
        <p className="text-xs text-warm-800/50 mt-1">
          Without time, we use a noon chart — houses may be approximate.
        </p>
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Place of birth</label>
        <input
          type="text"
          value={place}
          onChange={(e) => setPlace(e.target.value)}
          placeholder="e.g. Mumbai, India"
          className="w-full rounded-lg border border-warm-200 px-3 py-2 focus:ring-2 focus:ring-indigo-100 focus:border-indigo-700 outline-none"
          required
        />
        {errors.place && <p className="text-red-600 text-sm mt-1">{errors.place}</p>}
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full py-2.5 rounded-lg bg-indigo-700 text-white font-medium hover:bg-indigo-900 disabled:opacity-50 transition-colors"
      >
        {loading ? "Saving…" : "Begin your journey"}
      </button>
    </form>
  );
}
