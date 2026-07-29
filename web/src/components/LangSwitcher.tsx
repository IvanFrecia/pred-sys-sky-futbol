"use client";

import { Lang, LANGS, t } from "@/lib/i18n";
import { cn } from "@/lib/cn";

export function LangSwitcher({
  value,
  onChange,
}: {
  value: Lang;
  onChange: (v: Lang) => void;
}) {
  return (
    <div
      className="inline-flex rounded-full border border-white/15 bg-black/30 p-0.5"
      role="group"
      aria-label={t(value, "a11yLang")}
    >
      {LANGS.map((l) => (
        <button
          key={l.id}
          type="button"
          onClick={() => onChange(l.id)}
          aria-pressed={value === l.id}
          className={cn(
            "rounded-full px-2.5 py-1 text-xs font-semibold transition focus:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400",
            value === l.id
              ? "bg-white text-slate-900"
              : "text-slate-300 hover:text-white",
          )}
        >
          {l.native}
        </button>
      ))}
    </div>
  );
}
