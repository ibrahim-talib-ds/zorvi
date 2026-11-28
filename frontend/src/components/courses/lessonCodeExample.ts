export interface LessonCodeFile {
  filename: string;
  language: string;
  code: string;
}

export interface ParsedLessonCodeExample {
  mainFilename: string;
  mainCode: string;
  files: LessonCodeFile[];
}

const STORAGE_MARKER = "__ZORVI_LESSON_CODE_FILES_V1__\n";

export function parseLessonCodeExample(raw: string | null | undefined, language = "text"): ParsedLessonCodeExample {
  const source = raw || "";
  if (source.startsWith(STORAGE_MARKER)) {
    try {
      const parsed = JSON.parse(source.slice(STORAGE_MARKER.length));
      if (parsed && typeof parsed.mainCode === "string" && Array.isArray(parsed.files)) {
        return {
          mainFilename: typeof parsed.mainFilename === "string" ? parsed.mainFilename : defaultFilename(language),
          mainCode: parsed.mainCode,
          files: parsed.files.filter((file: unknown) => {
            if (!file || typeof file !== "object") return false;
            const item = file as Record<string, unknown>;
            return typeof item.filename === "string" && typeof item.language === "string" && typeof item.code === "string";
          }),
        };
      }
    } catch {
      // Fall through and display malformed or legacy content as a normal code block.
    }
  }
  return { mainFilename: defaultFilename(language), mainCode: source, files: [] };
}

export function serializeLessonCodeExample(mainCode: string, mainFilename: string, files: LessonCodeFile[]): string | null {
  const cleanFiles = files
    .map((file) => ({ filename: file.filename.trim(), language: file.language, code: file.code }))
    .filter((file) => file.filename && file.code.trim());
  if (!cleanFiles.length) return mainCode.trim() || null;
  return STORAGE_MARKER + JSON.stringify({
    mainFilename: mainFilename.trim() || "index.html",
    mainCode,
    files: cleanFiles,
  });
}

export function defaultFilename(language: string): string {
  const extensions: Record<string, string> = {
    html: "html", css: "css", javascript: "js", typescript: "ts", jsx: "jsx",
    tsx: "tsx", python: "py", sql: "sql", bash: "sh", json: "json",
    yaml: "yml", xml: "xml", markdown: "md", java: "java", php: "php",
    c: "c", cpp: "cpp", csharp: "cs", go: "go", rust: "rs", ruby: "rb",
  };
  const extension = extensions[language] || "txt";
  const base = language === "html" ? "index" : language === "css" ? "styles" : language === "javascript" ? "script" : "main";
  return base + "." + extension;
}
