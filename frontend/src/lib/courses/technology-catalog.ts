/** Canonical technology navigation used by the student academy and admin course form. */
export const TECHNOLOGY_CATALOG = [
  "HTML", "CSS", "JavaScript", "Python", "Java", "C", "C++", "C#", "PHP", "SQL",
  "React", "Next.js", "Node.js", "TypeScript", "Vue", "Angular", "Laravel", "Django", "Flask", "FastAPI",
  "Flutter", "Kotlin", "Swift", "Android", "R", "Statistics", "Excel", "Power BI", "Tableau", "Data Analysis",
  "Data Science", "Machine Learning", "Deep Learning", "AI", "NLP", "Computer Vision", "Robotics", "IoT", "Cybersecurity", "Networking",
  "Linux", "Git", "GitHub", "Docker", "Cloud", "DevOps", "UI/UX", "Figma", "Algorithms", "Databases", "Software Engineering",
] as const;

export type TechnologyName = (typeof TECHNOLOGY_CATALOG)[number];

export function normalizeTechnology(value: string): string {
  return value.trim().toLowerCase().replace(/\.js$/i, '.js').replace(/\s+/g, ' ');
}
