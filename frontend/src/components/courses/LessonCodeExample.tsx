"use client";

import { useMemo, useState } from "react";
import { CodeBlock } from "@/components/courses/CodeBlock";
import { parseLessonCodeExample } from "@/components/courses/lessonCodeExample";

interface Props {
  code: string;
  language?: string;
  title?: string;
}

export function LessonCodeExample({ code, language = "text", title = "Code example" }: Props) {
  const parsed = useMemo(() => parseLessonCodeExample(code, language), [code, language]);
  const files = useMemo(() => [
    { filename: parsed.mainFilename, language, code: parsed.mainCode },
    ...parsed.files,
  ], [parsed, language]);
  const [activeIndex, setActiveIndex] = useState(0);
  const activeFile = files[Math.min(activeIndex, files.length - 1)] || files[0];

  return (
    <section className="overflow-hidden rounded-2xl border border-white/10 bg-[#0B0F1D]">
      <div className="border-b border-white/10 bg-white/[0.025] px-4 pt-3">
        <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-[#9299AE]">{title}</div>
        {files.length > 1 && (
          <div className="flex flex-wrap gap-1" role="tablist" aria-label="Code files">
            {files.map((file, index) => (
              <button
                key={file.filename + index}
                type="button"
                role="tab"
                aria-selected={activeIndex === index}
                onClick={() => setActiveIndex(index)}
                className={`rounded-t-lg border-x border-t px-3 py-2 text-xs font-mono transition ${activeIndex === index ? "border-white/10 bg-[#0B0F1D] text-white" : "border-transparent text-[#9299AE] hover:text-white"}`}
              >
                {file.filename}
              </button>
            ))}
          </div>
        )}
        {files.length === 1 && <div className="pb-3 text-xs font-mono text-[#B7BDD0]">{activeFile.filename}</div>}
      </div>
      <CodeBlock code={activeFile.code} language={activeFile.language || "text"} />
    </section>
  );
}
