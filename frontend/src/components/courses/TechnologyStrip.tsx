"use client";

import { useEffect, useMemo, useState } from "react";
import { X } from "lucide-react";
import { cn } from "@/lib/design-system/cn";
import { useCoursesFilter } from "@/lib/context/CoursesFilterContext";
import { canonicalTechnology, normalizeTechnology, TECHNOLOGY_CATALOG } from "@/lib/courses/technology-catalog";
import { API_BASE } from "@/lib/api/client";

interface TechCount { name: string; count: number }
const LOGOS: Record<string, { slug: string; color: string }> = {
  HTML: { slug: "html5", color: "E34F26" }, CSS: { slug: "css3", color: "1572B6" }, JavaScript: { slug: "javascript", color: "F7DF1E" },
  Python: { slug: "python", color: "3776AB" }, Java: { slug: "openjdk", color: "F89820" }, C: { slug: "c", color: "A8B9CC" },
  "C++": { slug: "cplusplus", color: "00599C" }, "C#": { slug: "dotnet", color: "239120" }, PHP: { slug: "php", color: "777BB4" }, SQL: { slug: "postgresql", color: "4169E1" },
  React: { slug: "react", color: "61DAFB" }, "Next.js": { slug: "nextdotjs", color: "FFFFFF" }, "Node.js": { slug: "nodedotjs", color: "339933" }, TypeScript: { slug: "typescript", color: "3178C6" },
  Vue: { slug: "vuedotjs", color: "4FC08D" }, Angular: { slug: "angular", color: "DD0031" }, Laravel: { slug: "laravel", color: "FF2D20" }, Django: { slug: "django", color: "44B78B" },
  Flask: { slug: "flask", color: "FFFFFF" }, FastAPI: { slug: "fastapi", color: "009688" }, Flutter: { slug: "flutter", color: "02569B" }, Kotlin: { slug: "kotlin", color: "7F52FF" },
  Swift: { slug: "swift", color: "F05138" }, Android: { slug: "android", color: "3DDC84" }, R: { slug: "r", color: "276DC3" }, Excel: { slug: "microsoftexcel", color: "217346" },
  "Power BI": { slug: "powerbi", color: "F2C811" }, Tableau: { slug: "tableau", color: "E97627" }, "Machine Learning": { slug: "scikitlearn", color: "F7931E" }, "Deep Learning": { slug: "pytorch", color: "EE4C2C" },
  AI: { slug: "openai", color: "FFFFFF" }, NLP: { slug: "huggingface", color: "FFD21E" }, Robotics: { slug: "ros", color: "FFFFFF" }, IoT: { slug: "arduino", color: "00979D" },
  Cybersecurity: { slug: "owasp", color: "FFFFFF" }, Networking: { slug: "cisco", color: "1BA0D7" }, Linux: { slug: "linux", color: "FCC624" }, Git: { slug: "git", color: "F05032" },
  Docker: { slug: "docker", color: "2496ED" }, Cloud: { slug: "googlecloud", color: "4285F4" }, DevOps: { slug: "githubactions", color: "2088FF" }, Figma: { slug: "figma", color: "F24E1E" },
  Databases: { slug: "postgresql", color: "4169E1" },
};

export function TechnologyStrip() {
  const { activeTech, setActiveTech } = useCoursesFilter();
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [courseTechnologies, setCourseTechnologies] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let alive = true;
    fetch(`${API_BASE}/courses/technologies`, { cache: "no-store" })
      .then((res) => { if (!res.ok) throw new Error("Could not load technology counts"); return res.json(); })
      .then((data: TechCount[]) => {
        if (!alive) return;
        const nextCounts: Record<string, number> = {};
        const dynamicNames = new Map<string, string>();
        if (Array.isArray(data)) {
          for (const item of data) {
            if (!item || typeof item.name !== "string") continue;
            const name = canonicalTechnology(item.name);
            const key = normalizeTechnology(name);
            if (!key) continue;
            nextCounts[key] = (nextCounts[key] ?? 0) + (Number(item.count) || 0);
            if (!TECHNOLOGY_CATALOG.some((catalogName) => normalizeTechnology(catalogName) === key)) {
              dynamicNames.set(key, name);
            }
          }
        }
        setCounts(nextCounts);
        setCourseTechnologies([...dynamicNames.values()]);
      })
      .catch(() => { if (alive) { setCounts({}); setCourseTechnologies([]); } })
      .finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, []);

  const technologies = useMemo(() => [...TECHNOLOGY_CATALOG, ...courseTechnologies], [courseTechnologies]);

  return (
    <nav aria-label="Browse courses by technology" className="flex items-center gap-2 overflow-x-auto py-3 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent">
      <button onClick={() => setActiveTech(null)} aria-pressed={activeTech === null}
        className={cn("inline-flex flex-shrink-0 items-center rounded-full border px-3 py-2 text-xs font-semibold transition", activeTech === null ? "border-[#7559E8] bg-[#7559E8] text-white" : "border-white/10 bg-white/5 text-[#B7BDD0] hover:bg-white/10 hover:text-white")}>All courses</button>
      {technologies.map((name) => {
        const active = normalizeTechnology(activeTech ?? "") === normalizeTechnology(name);
        const logo = LOGOS[name];
        const count = counts[normalizeTechnology(name)] ?? 0;
        return (
          <button key={normalizeTechnology(name)} onClick={() => setActiveTech(active ? null : name)} aria-pressed={active} title={`Show ${name} courses`}
            className={cn("inline-flex flex-shrink-0 items-center gap-2 rounded-full border px-3 py-2 text-xs font-semibold whitespace-nowrap transition", active ? "border-[#7559E8] bg-[#7559E8] text-white" : "border-white/10 bg-white/[0.03] text-[#B7BDD0] hover:border-[#7559E8]/50 hover:bg-white/[0.07] hover:text-white")}>
            {logo ? <img src={`https://cdn.simpleicons.org/${logo.slug}/${logo.color}`} alt="" aria-hidden="true" className="h-4 w-4 object-contain" loading="lazy" onError={(e) => { e.currentTarget.style.display = "none"; }} /> : <span className="flex h-4 w-4 items-center justify-center rounded bg-white/10 text-[9px] font-bold">{name.slice(0, 1)}</span>}
            <span>{name}</span>
            <span className={cn("text-[10px] tabular-nums", active ? "text-white/75" : "text-[#7A8199]")}>{loading ? "·" : count}</span>
            {active && <X size={11} aria-hidden="true" />}
          </button>
        );
      })}
      <span className="sr-only" aria-live="polite">{activeTech ? `Showing ${activeTech} courses` : "Showing all courses"}</span>
    </nav>
  );
}
