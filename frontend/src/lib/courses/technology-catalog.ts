/** Shared technology vocabulary for course editing and student filtering. */
export const TECHNOLOGY_CATALOG = [
  "HTML", "CSS", "JavaScript", "Python", "Java", "C", "C++", "C#", "PHP", "SQL",
  "React", "Next.js", "Node.js", "TypeScript", "Vue", "Angular", "Laravel", "Django", "Flask", "FastAPI",
  "Flutter", "Kotlin", "Swift", "Android", "R", "Statistics", "Excel", "Power BI", "Tableau", "Data Analysis",
  "Data Science", "Machine Learning", "Deep Learning", "AI", "NLP", "Computer Vision", "Robotics", "IoT", "Cybersecurity", "Networking",
  "Linux", "Git", "GitHub", "Docker", "Cloud", "DevOps", "UI/UX", "Figma", "Algorithms", "Databases", "Software Engineering",
] as const;

export type TechnologyName = (typeof TECHNOLOGY_CATALOG)[number];

const ALIASES: Record<string, string> = {
  html5: "HTML",
  css3: "CSS",
  "python 3": "Python",
  python3: "Python",
  js: "JavaScript",
};

/** Return the shared display name for known aliases and catalog entries. */
export function canonicalTechnology(value: string): string {
  const cleaned = value.trim().replace(/\s+/g, " ");
  if (!cleaned) return "";
  const key = cleaned.toLowerCase();
  if (ALIASES[key]) return ALIASES[key];
  const catalogName = TECHNOLOGY_CATALOG.find((item) => item.toLowerCase() === key);
  return catalogName ?? cleaned;
}

/** Stable comparison key shared by admin, Academy and My Courses filters. */
export function normalizeTechnology(value: string): string {
  return canonicalTechnology(value).toLowerCase();
}

/** Canonicalize and de-duplicate technology tags without losing custom names. */
export function normalizeTechnologies(values: unknown): string[] {
  if (!Array.isArray(values)) return [];
  const seen = new Set<string>();
  const result: string[] = [];
  for (const value of values) {
    if (typeof value !== "string") continue;
    const canonical = canonicalTechnology(value);
    const key = normalizeTechnology(canonical);
    if (!key || seen.has(key)) continue;
    seen.add(key);
    result.push(canonical);
  }
  return result;
}
