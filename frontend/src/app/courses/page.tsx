"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { AlertCircle, RefreshCw, Search } from "lucide-react";
import { TechnologyLogo } from "@/components/courses/TechnologyLogo";
import { useCoursesFilter } from "@/lib/context/CoursesFilterContext";
import { normalizeTechnology } from "@/lib/courses/technology-catalog";

type Course = Record<string, unknown>;
type LoadState = "loading" | "ready" | "error";

function textValue(value: unknown): string {
  return typeof value === "string" ? value.trim() : "";
}

function getCourses(payload: unknown): Course[] {
  if (Array.isArray(payload)) return payload as Course[];
  if (!payload || typeof payload !== "object") return [];
  const record = payload as Record<string, unknown>;
  for (const key of ["courses", "items", "results", "data"]) {
    if (Array.isArray(record[key])) return record[key] as Course[];
  }
  return [];
}

function courseName(course: Course): string {
  const technologies = Array.isArray(course.technologies)
    ? course.technologies.filter((item): item is string => typeof item === "string" && item.trim().length > 0)
    : [];
  return technologies[0]?.trim() || textValue(course.title) || textValue(course.name) || "Course";
}

function courseUrl(course: Course): string {
  const slug = textValue(course.slug) || textValue(course.course_slug) || textValue(course.id);
  return "/courses/" + encodeURIComponent(slug);
}

async function loadCourses(): Promise<Course[]> {
  const response = await fetch("/api/public-courses", {
    headers: { "Content-Type": "application/json" },
    cache: "no-store",
  });
  if (!response.ok) throw new Error("Courses request failed: " + response.status);
  return getCourses(await response.json());
}

function CourseTile({ course }: { course: Course }) {
  const name = courseName(course);
  return (
    <Link href={courseUrl(course)} className="ibrant-language-card" aria-label={"Open " + name + " course"} title={name}>
      <TechnologyLogo name={name} />
      <span className="ibrant-language-name">{name}</span>
    </Link>
  );
}

function CourseSkeleton() {
  return (
    <div className="ibrant-language-card animate-pulse" aria-hidden="true">
      <span className="ibrant-language-logo rounded-lg bg-white/10" />
      <span className="h-3 w-20 rounded bg-white/10" />
    </div>
  );
}

export default function AcademyPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [status, setStatus] = useState<LoadState>("loading");
  const [query, setQuery] = useState("");
  const { activeTech } = useCoursesFilter();

  const refresh = useCallback(async () => {
    setStatus("loading");
    try {
      setCourses(await loadCourses());
      setStatus("ready");
    } catch {
      setStatus("error");
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const visibleCourses = useMemo(() => {
    const term = query.trim().toLowerCase();
    return courses.filter((course) => {
      const technologies = Array.isArray(course.technologies) ? course.technologies.filter((item): item is string => typeof item === "string") : [];
      if (activeTech && !technologies.some((technology) => normalizeTechnology(technology) === normalizeTechnology(activeTech))) return false;
      if (!term) return true;
      const name = courseName(course).toLowerCase();
      const title = (textValue(course.title) || textValue(course.name)).toLowerCase();
      const description = (textValue(course.short_description) || textValue(course.description)).toLowerCase();
      return name.includes(term) || title.includes(term) || description.includes(term);
    });
  }, [courses, query, activeTech]);

  return (
    <main className="mx-auto min-h-[calc(100vh-72px)] w-full max-w-7xl px-4 py-7 sm:px-6 sm:py-9">
      <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#8B70FF]">ibrant Academy</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-[var(--text-primary)] sm:text-3xl">Explore tutorials</h1>
        </div>
        <label className="flex h-10 w-full items-center gap-2 rounded-md border border-[var(--bg-border)] bg-[var(--bg-surface)] px-3 sm:max-w-[250px]">
          <Search size={15} className="shrink-0 text-[var(--text-muted)]" />
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Filter..."
            aria-label="Filter courses"
            className="min-w-0 flex-1 bg-transparent text-sm text-[var(--text-primary)] outline-none placeholder:text-[var(--text-muted)]"
          />
        </label>
      </div>

      <div className="ibrant-language-grid">
        {status === "loading" && Array.from({ length: 12 }).map((_, index) => <CourseSkeleton key={index} />)}
        {status === "error" && (
          <div className="col-span-full flex flex-col items-center gap-3 rounded-xl border border-[var(--bg-border)] p-8 text-center">
            <AlertCircle size={22} className="text-[#F05D70]" />
            <p className="text-sm text-[var(--text-secondary)]">Courses could not be loaded.</p>
            <button onClick={() => void refresh()} className="inline-flex items-center gap-2 rounded-md border border-[var(--bg-border)] px-3 py-2 text-sm text-[var(--text-primary)] hover:bg-white/5">
              <RefreshCw size={14} /> Try again
            </button>
          </div>
        )}
        {status === "ready" && visibleCourses.map((course, index) => (
          <CourseTile key={textValue(course.id) || courseUrl(course) || String(index)} course={course} />
        ))}
      </div>

      {status === "ready" && visibleCourses.length === 0 && (
        <p className="py-12 text-center text-sm text-[var(--text-muted)]">No matching courses found.</p>
      )}
    </main>
  );
}
