"use client";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, BrainCircuit, CheckCircle2, Loader2, WandSparkles, Upload, FileText, FileUp, X } from "lucide-react";
import { fetchWithAuth, useAuth } from "@/lib/auth/AuthContext";
import { API_BASE } from "@/lib/api/client";

type Course = { id: string; title: string; status: string };
type Parsed = { course_title: string; course_short_description: string; course_long_description: string; warnings: string[]; modules: { title: string; description: string; lessons: { title: string; description: string; duration_minutes: number; is_free_preview: boolean; content_markdown: string; code_example: unknown; exercise: unknown; practical_examples: unknown[]; practice_questions: unknown[] }[] }[] };
async function errorText(response: Response) { const body = await response.json().catch(() => null); return typeof body?.detail === "string" ? body.detail : response.statusText || "Request failed"; }

export default function AdminCourseAIImporterPage() {
  const router = useRouter();
  const { token, isLoading, isAuthenticated } = useAuth();
  const [courses, setCourses] = useState<Course[]>([]);
  const [courseId, setCourseId] = useState("");
  const [source, setSource] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [inputMode, setInputMode] = useState<"paste" | "file">("paste");
  const [parsed, setParsed] = useState<Parsed | null>(null);
  const [json, setJson] = useState("");
  const [advanced, setAdvanced] = useState(false);
  const [busy, setBusy] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  useEffect(() => { if (!isLoading && !isAuthenticated) router.replace("/login?return=/admin/course-ai"); }, [isLoading, isAuthenticated, router]);
  useEffect(() => { if (!token) return; fetchWithAuth(`${API_BASE}/admin/courses`).then(async r => { if (!r.ok) throw new Error(await errorText(r)); const data = await r.json(); setCourses(data); if (data.length) setCourseId(data[0].id); }).catch(e => setError(e.message)); }, [token]);
  const lessonCount = useMemo(() => parsed?.modules.reduce((n, m) => n + m.lessons.length, 0) || 0, [parsed]);
  async function parseDocument() {
    setError(""); setSuccess(""); setParsed(null);
    if (source.trim().length < 30) { setError("Paste at least 30 characters of course material."); return; }
    setBusy(true);
    try { const r = await fetchWithAuth(`${API_BASE}/admin/course-ai/parse`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ source_text: source }) }); if (!r.ok) throw new Error(await errorText(r)); const data = await r.json(); setParsed(data); setJson(JSON.stringify(data, null, 2)); }
    catch (e) { setError(e instanceof Error ? e.message : "AI parsing failed."); } finally { setBusy(false); }
  }
  async function importDrafts() {
    setError(""); setSuccess("");
    let data: Parsed;
    try { data = JSON.parse(advanced ? json : JSON.stringify(parsed)); } catch { setError("The edited JSON is invalid."); return; }
    if (!courseId || !data.modules?.length) { setError("Choose a destination course and ensure at least one module exists."); return; }
    setSaving(true);
    try { const r = await fetchWithAuth(`${API_BASE}/admin/course-ai/import`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ course_id: courseId, modules: data.modules }) }); if (!r.ok) throw new Error(await errorText(r)); const result = await r.json(); setSuccess(`Imported ${result.modules_created.length} module(s) and ${result.lessons_created} lesson(s) into ${result.course_title}. They remain drafts.`); setParsed(null); setJson(""); setSource(""); setAdvanced(false); }
    catch (e) { setError(e instanceof Error ? e.message : "Import failed."); } finally { setSaving(false); }
  }
  if (isLoading || !isAuthenticated) return <div className="flex min-h-[50vh] items-center justify-center"><Loader2 className="animate-spin text-violet-400" /></div>;
  return <main className="mx-auto w-full max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
    <Link href="/admin/courses" className="mb-7 inline-flex items-center gap-2 text-sm text-[#9299AE] hover:text-white"><ArrowLeft size={15}/> Back to courses</Link>
    <header className="mb-8 flex items-start gap-4"><div className="rounded-2xl border border-violet-400/30 bg-violet-400/10 p-3 text-violet-300"><BrainCircuit size={25}/></div><div><p className="text-xs font-bold uppercase tracking-widest text-violet-300">Admin workspace · AI assisted</p><h1 className="mt-1 text-3xl font-extrabold text-white">AI Course Preparation</h1><p className="mt-2 max-w-3xl text-sm leading-6 text-[#9299AE]">Paste a complete course, module, or lesson document. ZORVI separates it into the existing course, module and lesson fields. Review everything before importing.</p></div></header>
    {error && <div role="alert" className="mb-5 rounded-xl border border-red-400/30 bg-red-400/10 p-4 text-sm text-red-200">{error}</div>}
    {success && <div role="status" className="mb-5 rounded-xl border border-emerald-400/30 bg-emerald-400/10 p-4 text-sm text-emerald-200"><CheckCircle2 className="mr-2 inline" size={17}/>{success} <Link className="underline" href="/admin/courses">Open courses</Link></div>}
    <section className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3"><div><h2 className="font-bold text-white">1. Add your course material</h2><p className="mt-1 text-sm text-[#9299AE]">Paste your content or upload a document. There is no fixed character limit in this importer.</p></div><div className="flex rounded-xl border border-white/10 bg-[#0B0F1D] p-1"><button type="button" onClick={()=>setInputMode("paste")} className={`rounded-lg px-4 py-2 text-sm font-semibold ${inputMode==="paste"?"bg-violet-500/20 text-violet-200":"text-[#9299AE]"}`}><FileText className="mr-2 inline" size={15}/>Paste text</button><button type="button" onClick={()=>setInputMode("file")} className={`rounded-lg px-4 py-2 text-sm font-semibold ${inputMode==="file"?"bg-violet-500/20 text-violet-200":"text-[#9299AE]"}`}><FileUp className="mr-2 inline" size={15}/>Upload file</button></div></div>
      {inputMode==="paste" ? <><textarea value={source} onChange={e=>setSource(e.target.value)} rows={17} placeholder="Paste the complete course, module or lesson document here. Include module descriptions, lesson descriptions, Markdown teaching content, code examples, exercises, practical examples and knowledge-check questions..." className="w-full resize-y rounded-xl border border-white/10 bg-[#0B0F1D] p-4 font-mono text-sm leading-6 text-white placeholder:text-[#687087] focus:border-violet-400 focus:outline-none"/><div className="mt-2 flex flex-wrap justify-between gap-2 text-xs text-[#7A8199]"><span>{source.length.toLocaleString()} characters · no app-level character cap</span><span>Long documents are processed in sections; all source sections are retained.</span></div></> : <div className="rounded-xl border-2 border-dashed border-violet-400/30 bg-[#0B0F1D] p-8 text-center"><FileUp className="mx-auto mb-3 text-violet-300" size={34}/><p className="font-semibold text-white">Choose a course document</p><p className="mt-1 text-sm text-[#9299AE]">PDF, DOCX, TXT, Markdown or CSV</p><input type="file" accept=".pdf,.docx,.txt,.md,.markdown,.csv,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain,text/markdown,text/csv" onChange={e=>setSelectedFile(e.target.files?.[0]??null)} className="mx-auto mt-5 block max-w-full text-sm text-[#B7BDD0] file:mr-3 file:rounded-lg file:border-0 file:bg-violet-500/20 file:px-4 file:py-2 file:font-semibold file:text-violet-200 hover:file:bg-violet-500/30"/>{selectedFile&&<div className="mx-auto mt-4 flex max-w-xl items-center justify-between gap-3 rounded-lg border border-white/10 bg-white/[.04] px-3 py-2 text-left"><span className="min-w-0 truncate text-sm text-white">{selectedFile.name} · {(selectedFile.size/1024/1024).toFixed(2)} MB</span><button type="button" onClick={()=>setSelectedFile(null)} aria-label="Remove selected file" className="text-[#9299AE] hover:text-white"><X size={17}/></button></div>}<p className="mt-4 text-xs leading-5 text-[#7A8199]">Text-based PDFs are supported. Scanned image-only PDFs need OCR and will be reported if their text cannot be extracted.</p></div>}
      <button onClick={async()=>{if(inputMode==="paste"){await parseDocument();return;}setError("");setSuccess("");setParsed(null);if(!selectedFile){setError("Choose a document to upload first.");return;}setBusy(true);try{const form=new FormData();form.append("file",selectedFile);const r=await fetchWithAuth(`${API_BASE}/admin/course-ai/parse-file`,{method:"POST",body:form});if(!r.ok)throw new Error(await errorText(r));const data=await r.json();setParsed(data);setJson(JSON.stringify(data,null,2));}catch(e){setError(e instanceof Error?e.message:"Document parsing failed.");}finally{setBusy(false);}}} disabled={busy||(inputMode==="paste"?source.trim().length<30:!selectedFile)} className="mt-5 inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-[#7559E8] to-[#8B70FF] px-5 py-3 text-sm font-bold text-white disabled:opacity-50">{busy?<Loader2 size={16} className="animate-spin"/>:<WandSparkles size={16}/>}{busy?"Preparing document sections...":"Prepare with AI"}</button>
    </section>
    {parsed && <section className="mt-6 space-y-5">
      <div className="rounded-2xl border border-emerald-400/25 bg-[#111827] p-5 sm:p-6"><div className="flex flex-wrap items-center justify-between gap-3"><div><p className="text-xs font-bold uppercase text-emerald-300">Structure ready</p><h2 className="mt-1 text-xl font-bold text-white">2. Review imported fields</h2></div><span className="text-sm text-[#B7BDD0]">{parsed.modules.length} modules · {lessonCount} lessons</span></div>
      {(parsed.course_title || parsed.course_short_description) && <div className="my-4 rounded-xl border border-white/10 bg-white/[.03] p-4"><p className="text-xs uppercase text-[#9299AE]">Detected course</p><p className="mt-1 font-semibold text-white">{parsed.course_title || "Title not detected"}</p><p className="mt-1 text-sm text-[#9299AE]">{parsed.course_short_description}</p></div>}
      {!!parsed.warnings?.length && <div className="my-4 rounded-xl border border-amber-400/25 bg-amber-400/[.07] p-4"><p className="mb-2 text-sm font-semibold text-amber-200">Please check</p><ul className="list-disc space-y-1 pl-5 text-sm text-amber-100/80">{parsed.warnings.map((w,i)=><li key={i}>{w}</li>)}</ul></div>}
      <div className="mt-4 space-y-3">{parsed.modules.map((m,i)=><article key={i} className="rounded-xl border border-white/10 bg-[#0B0F1D] p-4"><div className="flex justify-between gap-2"><h3 className="font-semibold text-white">Module {i+1}: {m.title}</h3><span className="text-xs text-[#9299AE]">{m.lessons.length} lessons</span></div>{m.description&&<p className="mt-1 text-sm text-[#9299AE]">{m.description}</p>}<ol className="mt-3 space-y-2 border-l border-white/10 pl-4">{m.lessons.map((l,j)=><li key={j}><p className="text-sm font-medium text-violet-200">{l.title}</p><p className="mt-0.5 text-xs text-[#7A8199]">{l.duration_minutes} min · {l.content_markdown.length.toLocaleString()} Markdown chars · {l.code_example?"Code":"No code"} · {l.practical_examples.length} examples · {l.practice_questions.length} questions · {l.exercise?"Exercise":"No exercise"}</p></li>)}</ol></article>)}</div>
      <button onClick={()=>setAdvanced(v=>!v)} className="mt-4 text-sm font-semibold text-violet-300">{advanced?"Hide":"Advanced: edit exact imported fields"}</button>{advanced&&<textarea value={json} onChange={e=>setJson(e.target.value)} rows={22} spellCheck={false} className="mt-3 w-full rounded-xl border border-white/10 bg-[#070B14] p-4 font-mono text-xs leading-5 text-violet-100 focus:border-violet-400 focus:outline-none"/>}
      </div>
      <div className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6"><h2 className="font-bold text-white">3. Select destination course</h2><p className="mt-1 text-sm text-[#9299AE]">New modules are appended to this course. Existing content is not replaced.</p><select value={courseId} onChange={e=>setCourseId(e.target.value)} className="mt-4 w-full rounded-xl border border-white/10 bg-[#0B0F1D] px-4 py-3 text-sm text-white focus:border-violet-400 focus:outline-none"><option value="">Select course</option>{courses.map(c=><option key={c.id} value={c.id}>{c.title} · {c.status}</option>)}</select><div className="mt-5 flex flex-wrap items-center justify-between gap-3"><p className="max-w-2xl text-xs leading-5 text-[#7A8199]">Import creates draft modules and lessons only. Nothing is published. Review the content in the existing course editor after import.</p><button onClick={importDrafts} disabled={saving||!courseId} className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-3 text-sm font-bold text-white disabled:opacity-50">{saving?<Loader2 size={16} className="animate-spin"/>:<Upload size={16} />}{saving?"Importing drafts...":"Import reviewed drafts"}</button></div></div>
    </section>}
  </main>;
}
