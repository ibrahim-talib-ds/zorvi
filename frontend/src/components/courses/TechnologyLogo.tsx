/* eslint-disable @next/next/no-img-element */
const LOGOS: Record<string, { slug: string; color: string }> = {
  html: { slug: "html5", color: "E34F26" }, html5: { slug: "html5", color: "E34F26" },
  css: { slug: "css3", color: "1572B6" }, css3: { slug: "css3", color: "1572B6" },
  javascript: { slug: "javascript", color: "F7DF1E" }, js: { slug: "javascript", color: "F7DF1E" },
  python: { slug: "python", color: "3776AB" }, java: { slug: "openjdk", color: "F89820" },
  c: { slug: "c", color: "A8B9CC" }, "c++": { slug: "cplusplus", color: "00599C" },
  "c#": { slug: "dotnet", color: "239120" }, php: { slug: "php", color: "777BB4" },
  sql: { slug: "postgresql", color: "4169E1" }, react: { slug: "react", color: "61DAFB" },
  "next.js": { slug: "nextdotjs", color: "FFFFFF" }, "node.js": { slug: "nodedotjs", color: "339933" },
  typescript: { slug: "typescript", color: "3178C6" }, vue: { slug: "vuedotjs", color: "4FC08D" },
  angular: { slug: "angular", color: "DD0031" }, kotlin: { slug: "kotlin", color: "7F52FF" },
  swift: { slug: "swift", color: "F05138" }, r: { slug: "r", color: "276DC3" },
  git: { slug: "git", color: "F05032" }, linux: { slug: "linux", color: "FCC624" },
  flutter: { slug: "flutter", color: "02569B" }, dart: { slug: "dart", color: "0175C2" },
  go: { slug: "go", color: "00ADD8" }, rust: { slug: "rust", color: "FFFFFF" },
  ruby: { slug: "ruby", color: "CC342D" }, mysql: { slug: "mysql", color: "4479A1" },
  mongodb: { slug: "mongodb", color: "47A248" }, docker: { slug: "docker", color: "2496ED" },
  excel: { slug: "microsoftexcel", color: "217346" }, "power bi": { slug: "powerbi", color: "F2C811" },
  tableau: { slug: "tableau", color: "E97627" },
};
export function TechnologyLogo({ name }: { name: string }) {
  const logo = LOGOS[name.trim().toLowerCase()];
  return (
    <span className="ibrant-language-logo" aria-hidden="true">
      <span>{name.trim().slice(0, 1).toUpperCase()}</span>
      {logo && <img src={"https://cdn.simpleicons.org/" + logo.slug + "/" + logo.color} alt="" loading="lazy"
        onError={(event) => { event.currentTarget.style.display = "none"; }} />}
    </span>
  );
}
