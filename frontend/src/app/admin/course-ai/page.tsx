"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowLeft, BrainCircuit, CheckCircle2, Loader2, WandSparkles,
  FileText, FileUp, X, BookOpen, Layers3, Code2, Eye, Pencil, ClipboardList,
} from "lucide-react";
import { fetchWithAuth, useAuth } from "@/lib/auth/AuthContext";
import { API_BASE } from "@/lib/api/client";
import { TECHNOLOGY_CATALOG } from "@/lib/courses/technology-catalog";
import { COURSE_LEVEL_OPTIONS } from "@/lib/courses/course-level";
import { LessonMarkdown } from "@/components/courses/LessonMarkdown";
import { CodeBlock } from "@/components/courses/CodeBlock";
import { PracticalExamples } from "@/components/courses/StructuredLessonActivities";

type Category = { id: string; name: string };
type Lesson = {
  title: string; description: string; duration_minutes: number;
  is_free_preview: boolean; content_markdown: string; code_example: unknown;
  exercise: unknown; practical_examples: unknown[]; practice_questions: unknown[];
};
type Module = { title: string; description: string; lessons: Lesson[] };
type Parsed = {
  course_title: string; course_short_description: string;
  course_long_description: string; warnings: string[]; modules: Module[];
};
async function errorText(response: Response) {
  const body = await response.json().catch(() => null);
  return typeof body?.detail === "string" ? body.detail : response.statusText || "Request failed";
}

type JobPartialProgress = { completed_lessons: number; total_lessons: number; retryable: boolean };

class CourseJobFailedError extends Error {
  constructor(message: string, readonly jobId: string, readonly partialProgress: JobPartialProgress | null) {
    super(message);
    this.name = "CourseJobFailedError";
  }
}

export default function AdminCourseAIImporterPage() {
  const router = useRouter();
  const { token, isLoading, isAuthenticated } = useAuth();
  const [categories, setCategories] = useState<Category[]>([]);
  const [categoryId, setCategoryId] = useState("");
  const [difficulty, setDifficulty] = useState("beginner");
  const [technologies, setTechnologies] = useState<string[]>([]);
  const [source, setSource] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [inputMode, setInputMode] = useState<"paste" | "file">("file");
  const [parsed, setParsed] = useState<Parsed | null>(null);
  const [json, setJson] = useState("");
  const [advanced, setAdvanced] = useState(false);
  const [editingMarkdown, setEditingMarkdown] = useState<Record<string, boolean>>({});
  const [busy, setBusy] = useState(false);
  const [saving, setSaving] = useState(false);
  const [jobProgress, setJobProgress] = useState("");
  const [failedJobId, setFailedJobId] = useState("");
  const [partialProgress, setPartialProgress] = useState<JobPartialProgress | null>(null);
  const [qualityReport, setQualityReport] = useState<{ passed: boolean; modules: number; lessons: number; worked_examples: number; assessment_questions: number; minimum_markdown_characters: number; question_prompts_complete: boolean } | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    if (!isLoading && !isAuthenticated) router.replace("/login?return=/admin/course-ai");
  }, [isLoading, isAuthenticated, router]);

  useEffect(() => {
    if (!token) return;
    fetchWithAuth(`${API_BASE}/admin/categories`)
      .then(async (r) => {
        if (!r.ok) throw new Error(await errorText(r));
        return r.json();
      })
      .then((data) => setCategories(Array.isArray(data) ? data : []))
      .catch(() => setCategories([]));
  }, [token]);

  const lessonCount = useMemo(
    () => parsed?.modules.reduce((n, module) => n + module.lessons.length, 0) || 0,
    [parsed],
  );

  function updateParsed<K extends keyof Parsed>(key: K, value: Parsed[K]) {
    if (!parsed) return;
    const next = { ...parsed, [key]: value };
    setParsed(next);
    setJson(JSON.stringify(next, null, 2));
  }

  function updateLesson(moduleIndex: number, lessonIndex: number, patch: Partial<Lesson>) {
    if (!parsed) return;
    const next: Parsed = {
      ...parsed,
      modules: parsed.modules.map((module, mi) => mi !== moduleIndex ? module : {
        ...module,
        lessons: module.lessons.map((lesson, li) => li !== lessonIndex ? lesson : { ...lesson, ...patch }),
      }),
    };
    setParsed(next);
    setJson(JSON.stringify(next, null, 2));
  }

  function toggleTechnology(value: string) {
    setTechnologies((current) =>
      current.some((item) => item.toLowerCase() === value.toLowerCase())
        ? current.filter((item) => item.toLowerCase() !== value.toLowerCase())
        : [...current, value],
    );
  }

  async function waitForCourseJob(jobId: string) {
    for (let attempt = 0; attempt < 1800; attempt += 1) {
      const response = await fetchWithAuth(`${API_BASE}/admin/course-ai/jobs/${jobId}`);
      if (!response.ok) throw new Error(await errorText(response));
      const job = await response.json();
      if (job.status === "completed" && job.result) {
        const data = job.result as Parsed;
        setParsed(data);
        setJson(JSON.stringify(data, null, 2));
        setQualityReport(job.quality_report || null);
        setFailedJobId("");
        setPartialProgress(null);
        window.localStorage.removeItem("zorvi-admin-course-ai-job");
        const courseText = `${data.course_title} ${data.course_short_description} ${data.course_long_description}`.toLowerCase();
        if (courseText.includes("git") && courseText.includes("github")) setTechnologies(["Git", "GitHub"]);
        setJobProgress("");
        return;
      }
      if (job.status === "failed") throw new CourseJobFailedError(job.error || "Course generation failed.", job.job_id || jobId, job.partial_progress || null);
      const progress = job.total_steps > 0 ? ` · ${job.progress}/${job.total_steps} lessons` : "";
      setJobProgress(`${job.stage || "Preparing course"}${progress}`);
      await new Promise((resolve) => setTimeout(resolve, 2000));
    }
    throw new Error("Course generation is taking longer than expected. Your job remains saved; refresh and retry viewing its status.");
  }

  async function parseDocument() {
    setError("");
    setSuccess("");
    window.localStorage.removeItem("zorvi-admin-course-ai-job");
    setFailedJobId("");
    setPartialProgress(null);
    setParsed(null);
    setQualityReport(null);
    if (source.trim().length < 30) {
      setError("Paste at least 30 characters of course material.");
      return;
    }
    setBusy(true);
    setJobProgress("Submitting source material...");
    try {
      const response = await fetchWithAuth(`${API_BASE}/admin/course-ai/prepare`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ source_text: source }),
      });
      if (!response.ok) throw new Error(await errorText(response));
      const job = await response.json();
      window.localStorage.setItem("zorvi-admin-course-ai-job", job.job_id);
      await waitForCourseJob(job.job_id);
    } catch (e) {
      if (e instanceof CourseJobFailedError) {
        setFailedJobId(e.jobId);
        setPartialProgress(e.partialProgress);
        if (e.partialProgress?.retryable) window.localStorage.setItem("zorvi-admin-course-ai-job", e.jobId);
        else window.localStorage.removeItem("zorvi-admin-course-ai-job");
      } else {
        window.localStorage.removeItem("zorvi-admin-course-ai-job");
      }
      setError(e instanceof Error ? e.message : "AI parsing failed.");
      setJobProgress("");
    } finally {
      setBusy(false);
    }
  }

  async function parseFile() {
    setError("");
    setSuccess("");
    window.localStorage.removeItem("zorvi-admin-course-ai-job");
    setFailedJobId("");
    setPartialProgress(null);
    setParsed(null);
    setQualityReport(null);
    if (!selectedFile) {
      setError("Choose a document to upload first.");
      return;
    }
    setBusy(true);
    setJobProgress("Uploading and extracting document text...");
    try {
      const form = new FormData();
      form.append("file", selectedFile);
      const response = await fetchWithAuth(`${API_BASE}/admin/course-ai/prepare-file`, {
        method: "POST",
        body: form,
      });
      if (!response.ok) throw new Error(await errorText(response));
      const job = await response.json();
      window.localStorage.setItem("zorvi-admin-course-ai-job", job.job_id);
      await waitForCourseJob(job.job_id);
    } catch (e) {
      if (e instanceof CourseJobFailedError) {
        setFailedJobId(e.jobId);
        setPartialProgress(e.partialProgress);
        if (e.partialProgress?.retryable) window.localStorage.setItem("zorvi-admin-course-ai-job", e.jobId);
        else window.localStorage.removeItem("zorvi-admin-course-ai-job");
      } else {
        window.localStorage.removeItem("zorvi-admin-course-ai-job");
      }
      setError(e instanceof Error ? e.message : "Document parsing failed.");
      setJobProgress("");
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    if (!token) return;
    const pendingJobId = window.localStorage.getItem("zorvi-admin-course-ai-job");
    if (!pendingJobId) return;
    setBusy(true);
    setJobProgress("Resuming your saved course-generation job...");
    waitForCourseJob(pendingJobId)
      .catch((reason) => {
        if (reason instanceof CourseJobFailedError) {
          setFailedJobId(reason.jobId);
          setPartialProgress(reason.partialProgress);
          if (reason.partialProgress?.retryable) window.localStorage.setItem("zorvi-admin-course-ai-job", reason.jobId);
          else window.localStorage.removeItem("zorvi-admin-course-ai-job");
        } else {
          window.localStorage.removeItem("zorvi-admin-course-ai-job");
        }
        setError(reason instanceof Error ? reason.message : "Unable to resume course generation.");
        setJobProgress("");
      })
      .finally(() => setBusy(false));
  }, [token]);

  async function retryFailedCourseJob() {
    if (!failedJobId || !partialProgress?.retryable) return;
    setError("");
    setSuccess("");
    setBusy(true);
    setJobProgress("Retrying the unfinished lessons using saved progress...");
    try {
      const response = await fetchWithAuth(`${API_BASE}/admin/course-ai/jobs/${failedJobId}/retry`, {
        method: "POST",
      });
      if (!response.ok) throw new Error(await errorText(response));
      await waitForCourseJob(failedJobId);
    } catch (e) {
      if (e instanceof CourseJobFailedError) {
        setFailedJobId(e.jobId);
        setPartialProgress(e.partialProgress);
        if (e.partialProgress?.retryable) window.localStorage.setItem("zorvi-admin-course-ai-job", e.jobId);
        else window.localStorage.removeItem("zorvi-admin-course-ai-job");
      }
      setError(e instanceof Error ? e.message : "Course retry failed.");
      setJobProgress("");
    } finally {
      setBusy(false);
    }
  }

  async function createCourse() {
    setError("");
    setSuccess("");
    let data: Parsed;
    try {
      data = JSON.parse(advanced ? json : JSON.stringify(parsed));
    } catch {
      setError("The edited JSON is invalid.");
      return;
    }
    if (!data.course_title?.trim() || data.course_title.trim().length < 3) {
      setError("Add a valid course title before saving.");
      return;
    }
    if (!data.modules?.some((module) => module.lessons?.length)) {
      setError("The generated course must contain at least one lesson.");
      return;
    }
    if (technologies.length === 0) {
      setError("Select at least one technology. This connects the course to the matching student technology filter.");
      return;
    }
    setSaving(true);
    try {
      const response = await fetchWithAuth(`${API_BASE}/admin/course-ai/create-course`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          course: data,
          technologies,
          category_id: categoryId || null,
          difficulty,
        }),
      });
      if (!response.ok) throw new Error(await errorText(response));
      const result = await response.json();
      setSuccess(`Created “${result.course_title}” with ${result.modules_created} modules and ${result.lessons_created} lessons. Saved as a draft.`);
      router.push(`/admin/courses/${result.course_id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Course creation failed.");
    } finally {
      setSaving(false);
    }
  }

  if (isLoading || !isAuthenticated) {
    return <div className="flex min-h-[50vh] items-center justify-center"><Loader2 className="animate-spin text-violet-400" /></div>;
  }

  return (
    <main className="mx-auto w-full max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <Link href="/admin/courses" className="mb-7 inline-flex items-center gap-2 text-sm text-[#9299AE] hover:text-white">
        <ArrowLeft size={15} /> Back to courses
      </Link>

      <header className="mb-8 flex items-start gap-4">
        <div className="rounded-2xl border border-violet-400/30 bg-violet-400/10 p-3 text-violet-300"><BrainCircuit size={25} /></div>
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-violet-300">Admin workspace · AI curriculum builder</p>
          <h1 className="mt-1 text-3xl font-extrabold text-white">Create a course from a PDF</h1>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-[#9299AE]">
            Upload a textbook, handbook or learning document. AI builds a brand-new course with 4–6 modules, 4–6 lessons per module, complete teaching content, 5 worked examples and 10–15 assessment questions per lesson. Review the curriculum and technology tags before creating the draft course.
          </p>
        </div>
      </header>

      {error && <div role="alert" className="mb-5 rounded-xl border border-red-400/30 bg-red-400/10 p-4 text-sm text-red-200">{error}</div>}
      {failedJobId && partialProgress?.retryable && (
        <div className="mb-5 flex flex-col gap-3 rounded-xl border border-amber-400/25 bg-amber-400/[.06] p-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm font-semibold text-amber-100">Saved course progress: {partialProgress.completed_lessons} of {partialProgress.total_lessons} lessons completed.</p>
            <p className="mt-1 text-xs text-amber-100/70">Retry will reuse completed lessons and generate only the unfinished ones.</p>
          </div>
          <button type="button" onClick={retryFailedCourseJob} disabled={busy} className="inline-flex shrink-0 items-center justify-center gap-2 rounded-lg bg-amber-500/20 px-4 py-2.5 text-sm font-bold text-amber-100 disabled:opacity-50">
            {busy ? <Loader2 size={15} className="animate-spin" /> : <WandSparkles size={15} />} Retry incomplete lessons
          </button>
        </div>
      )}
      {failedJobId && partialProgress && !partialProgress.retryable && (
        <p className="mb-5 rounded-xl border border-amber-400/25 bg-amber-400/[.06] p-4 text-sm text-amber-100">This older failed job does not have its original source text available. Upload the PDF again to restart generation.</p>
      )}
      {success && <div role="status" className="mb-5 rounded-xl border border-emerald-400/30 bg-emerald-400/10 p-4 text-sm text-emerald-200"><CheckCircle2 className="mr-2 inline" size={17} />{success}</div>}

      <section className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div><h2 className="font-bold text-white">1. Upload your source material</h2><p className="mt-1 text-sm text-[#9299AE]">Best for textbooks and course books: upload the complete PDF.</p></div>
          <div className="flex rounded-xl border border-white/10 bg-[#0B0F1D] p-1">
            <button type="button" onClick={() => setInputMode("file")} className={`rounded-lg px-4 py-2 text-sm font-semibold ${inputMode === "file" ? "bg-violet-500/20 text-violet-200" : "text-[#9299AE]"}`}><FileUp className="mr-2 inline" size={15} />Upload PDF</button>
            <button type="button" onClick={() => setInputMode("paste")} className={`rounded-lg px-4 py-2 text-sm font-semibold ${inputMode === "paste" ? "bg-violet-500/20 text-violet-200" : "text-[#9299AE]"}`}><FileText className="mr-2 inline" size={15} />Paste text</button>
          </div>
        </div>
        {inputMode === "file" ? (
          <div className="rounded-xl border-2 border-dashed border-violet-400/30 bg-[#0B0F1D] p-8 text-center">
            <FileUp className="mx-auto mb-3 text-violet-300" size={34} />
            <p className="font-semibold text-white">Choose your PDF or document</p>
            <p className="mt-1 text-sm text-[#9299AE]">PDF, DOCX, TXT, Markdown or CSV</p>
            <input type="file" accept=".pdf,.docx,.txt,.md,.markdown,.csv,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain,text/markdown,text/csv" onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)} className="mx-auto mt-5 block max-w-full text-sm text-[#B7BDD0] file:mr-3 file:rounded-lg file:border-0 file:bg-violet-500/20 file:px-4 file:py-2 file:font-semibold file:text-violet-200" />
            {selectedFile && <div className="mx-auto mt-4 flex max-w-xl items-center justify-between gap-3 rounded-lg border border-white/10 bg-white/[.04] px-3 py-2 text-left"><span className="min-w-0 truncate text-sm text-white">{selectedFile.name} · {(selectedFile.size / 1024 / 1024).toFixed(2)} MB</span><button type="button" onClick={() => setSelectedFile(null)} aria-label="Remove selected file" className="text-[#9299AE] hover:text-white"><X size={17} /></button></div>}
            <p className="mt-4 text-xs leading-5 text-[#7A8199]">Long PDFs are processed in sections. Text-based PDFs are supported; scanned image-only books require OCR before upload.</p>
          </div>
        ) : (
          <><textarea value={source} onChange={(e) => setSource(e.target.value)} rows={16} placeholder="Paste your textbook or learning material here..." className="w-full resize-y rounded-xl border border-white/10 bg-[#0B0F1D] p-4 font-mono text-sm leading-6 text-white placeholder:text-[#687087] focus:border-violet-400 focus:outline-none" /><p className="mt-2 text-xs text-[#7A8199]">{source.length.toLocaleString()} characters · long documents are processed in sections</p></>
        )}
        <button onClick={inputMode === "file" ? parseFile : parseDocument} disabled={busy || (inputMode === "file" ? !selectedFile : source.trim().length < 30)} className="mt-5 inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-[#7559E8] to-[#8B70FF] px-5 py-3 text-sm font-bold text-white disabled:opacity-50">
          {busy ? <Loader2 size={16} className="animate-spin" /> : <WandSparkles size={16} />}{busy ? "Building and quality-checking the full course..." : "Generate complete course with AI"}
        </button>
        {busy && <div role="status" aria-live="polite" className="mt-4 rounded-xl border border-violet-400/20 bg-violet-400/[.06] p-4"><div className="flex items-center gap-3"><Loader2 size={17} className="animate-spin text-violet-300"/><p className="text-sm font-medium text-violet-100">{jobProgress || "Preparing your course..."}</p></div><p className="mt-2 text-xs text-[#9299AE]">ZORVI designs the full course blueprint, writes every lesson, repairs incomplete assessments and checks the curriculum before showing it for review. You can leave this page open while the saved generation job runs.</p></div>}
      </section>

      {parsed && <section className="mt-6 space-y-5">
        <div className="rounded-2xl border border-emerald-400/25 bg-[#111827] p-5 sm:p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div><p className="text-xs font-bold uppercase text-emerald-300">AI curriculum generated</p><h2 className="mt-1 text-xl font-bold text-white">2. Review the new course</h2></div>
            <span className="text-sm text-[#B7BDD0]">{parsed.modules.length} modules · {lessonCount} lessons</span>
          </div>
          <div className="mt-4 space-y-4">
            <label className="block"><span className="mb-1 block text-xs font-semibold uppercase text-[#9299AE]">Course title</span><input value={parsed.course_title} onChange={(e) => updateParsed("course_title", e.target.value)} className="w-full rounded-lg border border-white/10 bg-[#0B0F1D] px-3 py-3 font-semibold text-white focus:border-violet-400 focus:outline-none" /></label>
            <label className="block"><span className="mb-1 block text-xs font-semibold uppercase text-[#9299AE]">Short course description</span><textarea rows={2} value={parsed.course_short_description} onChange={(e) => updateParsed("course_short_description", e.target.value)} className="w-full rounded-lg border border-white/10 bg-[#0B0F1D] px-3 py-3 text-sm text-white focus:border-violet-400 focus:outline-none" /></label>
            <label className="block"><span className="mb-1 block text-xs font-semibold uppercase text-[#9299AE]">Full course description</span><textarea rows={5} value={parsed.course_long_description} onChange={(e) => updateParsed("course_long_description", e.target.value)} className="w-full rounded-lg border border-white/10 bg-[#0B0F1D] px-3 py-3 text-sm leading-6 text-white focus:border-violet-400 focus:outline-none" /></label>
          </div>
          {qualityReport && <div className="mt-5 rounded-xl border border-emerald-400/25 bg-emerald-400/[.05] p-4"><div className="flex items-center gap-2 text-emerald-200"><CheckCircle2 size={17}/><p className="font-semibold">Automated curriculum quality checks passed</p></div><div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4"><div><p className="text-xl font-bold text-white">{qualityReport.modules}</p><p className="text-xs text-[#9299AE]">Modules</p></div><div><p className="text-xl font-bold text-white">{qualityReport.lessons}</p><p className="text-xs text-[#9299AE]">Lessons</p></div><div><p className="text-xl font-bold text-white">{qualityReport.worked_examples}</p><p className="text-xs text-[#9299AE]">Worked examples</p></div><div><p className="text-xl font-bold text-white">{qualityReport.assessment_questions}</p><p className="text-xs text-[#9299AE]">Questions</p></div></div><p className="mt-3 text-xs text-[#9299AE]">Question prompts verified: {qualityReport.question_prompts_complete ? "Yes" : "No"} · Shortest lesson: {qualityReport.minimum_markdown_characters.toLocaleString()} characters</p></div>}
          {!!parsed.warnings?.length && <div className="mt-4 rounded-xl border border-amber-400/25 bg-amber-400/[.07] p-4"><p className="mb-2 text-sm font-semibold text-amber-200">Review these notes</p><ul className="list-disc space-y-1 pl-5 text-sm text-amber-100/80">{parsed.warnings.map((warning, i) => <li key={i}>{warning}</li>)}</ul></div>}
          <div className="mt-6 space-y-6">
            {parsed.modules.map((module, i) => (
              <article key={i} className="overflow-hidden rounded-2xl border border-white/10 bg-[#0B0F1D]">
                <header className="border-b border-white/10 bg-white/[.025] p-5">
                  <div className="flex flex-wrap items-center justify-between gap-2"><p className="text-xs font-bold uppercase tracking-widest text-violet-300">Module {i + 1}</p><span className="rounded-full border border-white/10 px-3 py-1 text-xs text-[#B7BDD0]">{module.lessons.length} lessons</span></div>
                  <h3 className="mt-2 text-xl font-bold text-white">{module.title}</h3>
                  <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-[#AEB9CA]">{module.description || "No module description provided."}</p>
                </header>
                <div className="space-y-5 p-4 sm:p-5">
                  {module.lessons.map((lesson, j) => {
                    const lessonKey = `${i}-${j}`;
                    const code = lesson.code_example && typeof lesson.code_example === "object" ? lesson.code_example as { language?: string; filename?: string; code?: string; supporting_files?: { filename?: string; language?: string; code?: string }[] } : null;
                    const exercise = lesson.exercise && typeof lesson.exercise === "object" ? lesson.exercise as Record<string, unknown> : null;
                    return <section key={j} className="overflow-hidden rounded-xl border border-white/10 bg-[#111827]">
                      <div className="border-b border-white/10 p-4 sm:p-5">
                        <div className="flex flex-wrap items-center justify-between gap-2"><p className="text-xs font-bold uppercase tracking-wider text-violet-300">Lesson {j + 1}.{j + 1}</p><span className="text-xs text-[#9299AE]">{lesson.duration_minutes} min · {lesson.content_markdown.length.toLocaleString()} characters</span></div>
                        <h4 className="mt-2 text-lg font-bold text-white">{lesson.title}</h4>
                        <p className="mt-2 text-sm leading-6 text-[#AEB9CA]">{lesson.description || "No lesson description provided."}</p>
                        <div className="mt-3 flex flex-wrap gap-2 text-xs">
                          <span className="rounded-md bg-white/[.06] px-2.5 py-1 text-[#C5CCDA]">{code?.code ? "Code example included" : "No standalone code example"}</span>
                          <span className="rounded-md bg-white/[.06] px-2.5 py-1 text-[#C5CCDA]">{lesson.practical_examples.length} worked examples</span>
                          <span className="rounded-md bg-white/[.06] px-2.5 py-1 text-[#C5CCDA]">{lesson.practice_questions.length} questions</span>
                          <span className="rounded-md bg-white/[.06] px-2.5 py-1 text-[#C5CCDA]">{exercise ? "Exercise included" : "No exercise"}</span>
                        </div>
                      </div>

                      <div className="space-y-5 p-4 sm:p-5">
                        <section>
                          <div className="mb-3 flex flex-wrap items-center justify-between gap-2"><div className="flex items-center gap-2"><BookOpen size={16} className="text-violet-300"/><h5 className="font-semibold text-white">Full lesson content</h5></div><button type="button" onClick={() => setEditingMarkdown(old => ({ ...old, [lessonKey]: !old[lessonKey] }))} className="inline-flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-xs font-semibold text-violet-200 hover:bg-white/[.04]">{editingMarkdown[lessonKey] ? <Eye size={14}/> : <Pencil size={14}/>} {editingMarkdown[lessonKey] ? "Preview Markdown" : "Edit Markdown"}</button></div>
                          {editingMarkdown[lessonKey] ? <textarea value={lesson.content_markdown} onChange={e => updateLesson(i, j, { content_markdown: e.target.value })} rows={24} spellCheck={false} className="w-full rounded-xl border border-violet-400/30 bg-[#080C16] p-4 font-mono text-xs leading-6 text-[#E5E7EB] outline-none focus:border-violet-400" placeholder="# Lesson title

Write the complete lesson in Markdown..."/> : lesson.content_markdown ? <article className="prose prose-invert max-w-none overflow-hidden rounded-xl border border-white/[.06] bg-[#0B0F1D] p-4 sm:p-6"><LessonMarkdown content={lesson.content_markdown}/></article> : <p className="rounded-lg border border-amber-400/20 bg-amber-400/[.06] p-4 text-sm text-amber-200">No Markdown lesson content was generated.</p>}
                        </section>

                        {code?.code && <section><div className="mb-3 flex items-center gap-2"><Code2 size={16} className="text-emerald-300"/><h5 className="font-semibold text-white">Standalone code example</h5></div><p className="mb-2 text-xs text-[#9299AE]">{code.filename || "main.txt"} · {code.language || "text"}</p><CodeBlock code={code.code} language={code.language || "text"}/>{Array.isArray(code.supporting_files) && code.supporting_files.map((file, fi) => <div key={fi} className="mt-3"><p className="mb-2 text-xs text-[#9299AE]">Supporting file: {file.filename || `file-${fi + 1}`}</p><CodeBlock code={file.code || ""} language={file.language || code.language || "text"}/></div>)}</section>}

                        {exercise && <section className="rounded-xl border border-amber-400/20 bg-amber-400/[.04] p-4"><div className="mb-3 flex items-center gap-2"><ClipboardList size={16} className="text-amber-300"/><h5 className="font-semibold text-white">Hands-on exercise</h5></div><h6 className="font-semibold text-amber-100">{String(exercise.title || "Practical exercise")}</h6><p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-[#C5CCDA]">{String(exercise.instructions || exercise.description || "")}</p>{typeof exercise.starter_code === "string" && exercise.starter_code && <div className="mt-3"><CodeBlock code={exercise.starter_code} language={String(exercise.language || code?.language || "text")}/></div>}{typeof exercise.expected_answer === "string" && exercise.expected_answer && <details className="mt-3 rounded-lg border border-white/10 p-3"><summary className="cursor-pointer text-xs font-semibold text-amber-200">Reveal instructor solution</summary><pre className="mt-3 overflow-x-auto whitespace-pre-wrap text-xs text-[#C5CCDA]">{exercise.expected_answer}</pre></details>}</section>}

                        <section><div className="mb-3 flex items-center gap-2"><Layers3 size={16} className="text-violet-300"/><h5 className="font-semibold text-white">Worked practical examples ({lesson.practical_examples.length})</h5></div><PracticalExamples examples={lesson.practical_examples as { title?: string; explanation?: string; code?: string; language?: string; expected_output?: string }[]}/>{!lesson.practical_examples.length && <p className="text-sm text-amber-200">No worked examples generated.</p>}</section>

                        <section className="space-y-3"><div className="flex items-center gap-2"><ClipboardList size={16} className="text-amber-300"/><h5 className="font-semibold text-white">Assessment questions ({lesson.practice_questions.length})</h5></div>{lesson.practice_questions.length ? lesson.practice_questions.map((rawQuestion, qi) => { const q = rawQuestion && typeof rawQuestion === "object" ? rawQuestion as Record<string, unknown> : {}; return <article key={qi} className="rounded-xl border border-white/10 bg-[#0B0F1D] p-4"><div className="flex flex-wrap items-center justify-between gap-2"><span className="text-xs font-bold uppercase tracking-wider text-amber-200">Question {qi + 1} · {String(q.type || "short answer").replace(/_/g, " ")}</span><span className="text-xs text-[#9299AE]">{Number(q.points || 1)} point(s)</span></div><p className="mt-2 whitespace-pre-wrap text-sm font-medium leading-6 text-white">{String(q.prompt || "Question prompt missing")}</p>{Array.isArray(q.options) && <ol className="mt-3 list-[upper-alpha] space-y-1 pl-6 text-sm text-[#B7BDD0]">{q.options.map((option, oi) => <li key={oi}>{String(option)}</li>)}</ol>}{Boolean(q.answer || q.correct_answer || q.expected_answer || q.correct_option) && <div className="mt-3 rounded-lg border border-emerald-400/20 bg-emerald-400/[.05] p-3"><p className="text-[10px] font-bold uppercase tracking-wider text-emerald-300">Correct / suggested answer</p><p className="mt-1 whitespace-pre-wrap text-sm text-[#D6DEEA]">{String(q.answer || q.correct_answer || q.expected_answer || q.correct_option)}</p></div>}{Boolean(q.explanation) && <p className="mt-3 text-sm leading-6 text-[#AEB9CA]"><strong className="text-violet-200">Explanation: </strong>{String(q.explanation)}</p>}{Boolean(q.hint) && <p className="mt-2 text-sm text-amber-200"><strong>Hint: </strong>{String(q.hint)}</p>}</article>; }) : <p className="text-sm text-amber-200">No assessment questions generated.</p>}</section>
                      </div>
                    </section>;
                  })}
                </div>
              </article>
            ))}
          </div>
          <button type="button" onClick={() => setAdvanced((v) => !v)} className="mt-4 text-sm font-semibold text-violet-300">{advanced ? "Hide" : "Advanced: edit all generated lesson Markdown and fields"}</button>
          {advanced && <textarea value={json} onChange={(e) => setJson(e.target.value)} rows={24} spellCheck={false} className="mt-3 w-full rounded-xl border border-white/10 bg-[#070B14] p-4 font-mono text-xs leading-5 text-violet-100 focus:border-violet-400 focus:outline-none" />}
        </div>

        <div className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
          <h2 className="font-bold text-white">3. Connect this course to student discovery</h2>
          <p className="mt-1 text-sm text-[#9299AE]">Choose the exact technologies this course teaches. Git and GitHub courses are automatically tagged with both when detected; verify the selected tags before creating the course.</p>
          <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-4">
            {TECHNOLOGY_CATALOG.map((technology) => {
              const active = technologies.includes(technology);
              return <button key={technology} type="button" onClick={() => toggleTechnology(technology)} className={`rounded-lg border px-3 py-2 text-left text-sm transition ${active ? "border-violet-400/60 bg-violet-500/15 text-violet-200" : "border-white/10 bg-[#0B0F1D] text-[#B7BDD0] hover:border-white/25"}`}>
                <span className="mr-2">{active ? "✓" : "+"}</span>{technology}
              </button>;
            })}
          </div>
          <p className="mt-2 text-xs text-[#7A8199]">{technologies.length} technologies selected</p>
          <div className="mt-5 grid gap-4 sm:grid-cols-2">
            <label className="block"><span className="mb-2 block text-sm font-medium text-[#B7BDD0]">Course category</span><select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className="w-full rounded-lg border border-white/10 bg-[#0B0F1D] px-3 py-3 text-sm text-white focus:border-violet-400 focus:outline-none"><option value="">No category selected</option>{categories.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}</select></label>
            <label className="block"><span className="mb-2 block text-sm font-medium text-[#B7BDD0]">Course level</span><select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} className="w-full rounded-lg border border-white/10 bg-[#0B0F1D] px-3 py-3 text-sm text-white focus:border-violet-400 focus:outline-none">{COURSE_LEVEL_OPTIONS.map((level) => <option key={level.value} value={level.value}>{level.label}</option>)}</select></label>
          </div>
        </div>

        <div className="flex flex-col gap-3 rounded-2xl border border-violet-400/25 bg-[#111827] p-5 sm:flex-row sm:items-center sm:justify-between sm:p-6">
          <div><div className="flex items-center gap-2 text-white"><BookOpen size={17} className="text-violet-300" /><h2 className="font-bold">4. Create a brand-new course</h2></div><p className="mt-1 text-sm text-[#9299AE]">No destination course required. ZORVI creates the course, modules and lessons together as a draft.</p></div>
          <button onClick={createCourse} disabled={saving || !technologies.length} className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-emerald-600 px-5 py-3 text-sm font-bold text-white disabled:opacity-50">{saving ? <Loader2 size={16} className="animate-spin" /> : <Layers3 size={16} />}{saving ? "Creating course..." : "Create complete course"}</button>
        </div>
      </section>}
    </main>
  );
}
