"use client";


import { useEffect, useMemo, useState } from "react";
import { cn } from "@/lib/design-system/cn";
import { useCoursesFilter } from "@/lib/context/CoursesFilterContext";
import { canonicalTechnology, normalizeTechnology, TECHNOLOGY_CATALOG } from "@/lib/courses/technology-catalog";
import { API_BASE } from "@/lib/api/client";
import { TechnologyLogo } from "@/components/courses/TechnologyLogo";

interface TechCount { name: string; count?: number }


export function TechnologyStrip() {
  const { activeTech, setActiveTech } = useCoursesFilter();
  const [courseTechnologies, setCourseTechnologies] = useState<string[]>([]);

  useEffect(() => {
    let alive = true;
    fetch(`${API_BASE}/courses/technologies`, { cache: "no-store" })
      .then((res) => { if (!res.ok) throw new Error("Could not load technology counts"); return res.json(); })
      .then((data: TechCount[]) => {
        if (!alive) return;
        const dynamicNames = new Map<string, string>();
        if (Array.isArray(data)) {
          for (const item of data) {
            if (!item || typeof item.name !== "string") continue;
            const name = canonicalTechnology(item.name);
            const key = normalizeTechnology(name);
            if (!key) continue;
            if (!TECHNOLOGY_CATALOG.some((catalogName) => normalizeTechnology(catalogName) === key)) {
              dynamicNames.set(key, name);
            }
          }
        }
        setCourseTechnologies([...dynamicNames.values()]);
      })
      .catch(() => { if (alive) setCourseTechnologies([]); });
    return () => { alive = false; };
  }, []);

  const technologies = useMemo(() => [...TECHNOLOGY_CATALOG, ...courseTechnologies], [courseTechnologies]);

  return (
    <nav aria-label="Browse courses by technology" className="flex items-center gap-2 overflow-x-auto py-2.5 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent">
      {technologies.map((name) => {
        const active = normalizeTechnology(activeTech ?? "") === normalizeTechnology(name);
        return (
          <button key={normalizeTechnology(name)} onClick={() => setActiveTech(active ? null : name)} aria-pressed={active} title={`Show ${name} courses`}
            className={cn("inline-flex flex-shrink-0 items-center gap-2 rounded-lg border px-3 py-2 text-xs font-semibold whitespace-nowrap transition", active ? "border-[#7559E8] bg-[#7559E8]/20 text-white" : "border-white/10 bg-white/[0.025] text-[#B7BDD0] hover:border-[#7559E8]/50 hover:bg-white/[0.07] hover:text-white")}>
            <TechnologyLogo name={name} size={18} />
            <span>{name}</span>
          </button>
        );
      })}
      <span className="sr-only" aria-live="polite">{activeTech ? `Showing ${activeTech} courses` : "Showing all courses"}</span>
    </nav>
  );
}
