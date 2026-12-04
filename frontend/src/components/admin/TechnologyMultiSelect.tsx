"use client";

import { useMemo, useState } from "react";
import { Search, X } from "lucide-react";
import { canonicalTechnology, normalizeTechnology, TECHNOLOGY_CATALOG } from "@/lib/courses/technology-catalog";
import { TechnologyLogo } from "@/components/courses/TechnologyLogo";

interface TechnologyMultiSelectProps {
  value: string[];
  onChange: (next: string[]) => void;
  inputClassName?: string;
}

export default function TechnologyMultiSelect({
  value,
  onChange,
  inputClassName = "w-full rounded-xl border border-white/[0.09] bg-[#101525] px-4 py-3 text-sm text-white placeholder:text-[#687087] outline-none transition focus:border-[#8B70FF] focus:ring-2 focus:ring-[#7559E8]/15",
}: TechnologyMultiSelectProps) {
  const [query, setQuery] = useState("");
  const [customValue, setCustomValue] = useState("");
  const selected = useMemo(() => new Set(value.map(normalizeTechnology)), [value]);
  const filtered = useMemo(
    () => TECHNOLOGY_CATALOG.filter((item) => item.toLowerCase().includes(query.trim().toLowerCase())),
    [query],
  );

  const toggle = (technology: string) => {
    const key = normalizeTechnology(technology);
    const exists = selected.has(key);
    onChange(exists
      ? value.filter((item) => normalizeTechnology(item) !== key)
      : [...value.filter((item) => normalizeTechnology(item) !== key), canonicalTechnology(technology)]);
  };

  const addCustom = () => {
    const next = canonicalTechnology(customValue);
    if (!next || selected.has(normalizeTechnology(next))) return;
    onChange([...value, next]);
    setCustomValue("");
  };

  return (
    <div className="space-y-3">
      <div>
        <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-[#9299AE]">
          Course technologies
        </label>
        <div className="relative">
          <Search size={15} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-[#7A8199]" />
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search technologies..."
            className={`${inputClassName} pl-9`}
            aria-label="Search available technologies"
          />
        </div>
      </div>

      <div className="max-h-56 overflow-y-auto rounded-xl border border-white/[0.08] bg-[#0B1020]/70 p-3">
        {filtered.length > 0 ? (
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
            {filtered.map((technology) => {
              const checked = selected.has(normalizeTechnology(technology));
              return (
                <label
                  key={technology}
                  className={`flex min-w-0 cursor-pointer items-center gap-2 rounded-lg border px-2.5 py-2 text-xs transition ${checked
                    ? "border-[#7559E8]/50 bg-[#7559E8]/15 text-[#D8CCFF]"
                    : "border-white/[0.06] bg-white/[0.02] text-[#B7BDD0] hover:border-white/20 hover:bg-white/[0.05]"}`}
                >
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => toggle(technology)}
                    className="h-4 w-4 shrink-0 accent-[#8B70FF]"
                  />
                  <TechnologyLogo name={technology} size={22} />
                  <span className="truncate">{technology}</span>
                </label>
              );
            })}
          </div>
        ) : (
          <p className="py-4 text-center text-xs text-[#7A8199]">No matching technologies in the catalog.</p>
        )}
      </div>

      <div className="flex flex-col gap-2 sm:flex-row">
        <input
          value={customValue}
          onChange={(event) => setCustomValue(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") {
              event.preventDefault();
              addCustom();
            }
          }}
          placeholder="Add another technology..."
          className={`${inputClassName} min-w-0 flex-1`}
          aria-label="Add a custom technology"
        />
        <button
          type="button"
          onClick={addCustom}
          disabled={!customValue.trim() || selected.has(normalizeTechnology(customValue))}
          className="rounded-xl border border-white/10 bg-white/[0.05] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-white/10 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Add technology
        </button>
      </div>

      <div aria-live="polite">
        <div className="mb-2 flex items-center justify-between gap-2">
          <p className="text-xs font-medium text-[#B7BDD0]">Selected technologies</p>
          <span className="text-[11px] tabular-nums text-[#7A8199]">{value.length} selected</span>
        </div>
        {value.length > 0 ? (
          <div className="flex flex-wrap gap-2">
            {value.map((technology) => (
              <span key={normalizeTechnology(technology)} className="inline-flex items-center gap-1.5 rounded-full border border-[#7559E8]/30 bg-[#7559E8]/15 py-1 pl-3 pr-1.5 text-xs font-medium text-[#C4B5FD]">
                {technology}
                <button
                  type="button"
                  onClick={() => onChange(value.filter((item) => normalizeTechnology(item) !== normalizeTechnology(technology)))}
                  aria-label={`Remove ${technology}`}
                  className="rounded-full p-0.5 text-[#A78BFA] transition hover:bg-white/10 hover:text-white"
                >
                  <X size={13} />
                </button>
              </span>
            ))}
          </div>
        ) : (
          <p className="text-xs text-[#7A8199]">No technologies selected. Choose one or more above.</p>
        )}
      </div>
      <p className="text-[11px] leading-5 text-[#7A8199]">Select multiple technologies. Students can use these tags to find this course in the Academy. You can also add a technology that is not yet in the catalog.</p>
    </div>
  );
}
