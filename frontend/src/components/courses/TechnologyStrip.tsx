"use client";


import { useEffect, useMemo, useState } from "react";
import { cn } from "@/lib/design-system/cn";
import { useCoursesFilter } from "@/lib/context/CoursesFilterContext";
import { canonicalTechnology, normalizeTechnology, TECHNOLOGY_CATALOG } from "@/lib/courses/technology-catalog";
import { TechnologyLogo } from "@/components/courses/TechnologyLogo";

interface PublicCourseTechnology { technologies?: unknown }


export function TechnologyStrip() {
  const { activeTech, setActiveTech } = useCoursesFilter();
  const [courseTechnologies, setCourseTechnologies] = useState<string[]>([]);

  useEffect(() => {
    let alive = true;
    fetch("/api/public-courses", { cache: "no-store" })
      .then((res) => { if (!res.ok) throw new Error("Could not load published courses"); return res.json(); })
      .then((payload: unknown) => {
        if (!alive) return;
        const data = Array.isArray(payload) ? payload as PublicCourseTechnology[] : [];
        const dynamicNames = new Map<string, string>();
        for (const course of data) {
          const tags = Array.isArray(course?.technologies) ? course.technologies : [];
          for (const tag of tags) {
            if (typeof tag !== "string") continue;
            const name = canonicalTechnology(tag);
            const key = normalizeTechnology(name);
            if (key && !TECHNOLOGY_CATALOG.some((catalogName) => normalizeTechnology(catalogName) === key)) dynamicNames.set(key, name);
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
