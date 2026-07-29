"use client";

import { AudienceLevel, Lang, levelMeta, t } from "@/lib/i18n";
import { cn } from "@/lib/cn";

export function LevelSwitcher({
  lang,
  value,
  onChange,
}: {
  lang: Lang;
  value: AudienceLevel;
  onChange: (v: AudienceLevel) => void;
}) {
  const levels = levelMeta(lang);
  return (
    <div
      className="flex flex-wrap gap-2"
      role="group"
      aria-label={t(lang, "a11yLevels")}
    >
      <span className="sr-only">{t(lang, "levelHelp")}</span>
      {levels.map((l) => (
        <button
          key={l.id}
          type="button"
          onClick={() => onChange(l.id)}
          aria-pressed={value === l.id}
          className={cn(
            "rounded-full border px-3 py-1.5 text-sm transition focus:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400",
            value === l.id
              ? "border-cyan-400 bg-cyan-500/20 text-cyan-100"
              : "border-white/10 bg-white/5 text-slate-300 hover:border-white/25",
          )}
          title={l.description}
        >
          <span className="font-medium">{l.label}</span>
          <span className="ml-1 text-xs opacity-60">{l.ageHint}</span>
        </button>
      ))}
    </div>
  );
}
