"use client";

import { useState } from "react";
import { Loader2, Sparkles, X, Check, AlertCircle } from "lucide-react";
import { fetchWithAuth, useAuth } from "@/lib/auth/AuthContext";
import { API_BASE } from "@/lib/api/client";

type AiKind = "course" | "module" | "lesson";
type JsonRecord = Record<string, unknown>;
type Props = {
  kind: AiKind;
  context: JsonRecord;
  onApply: (value: JsonRecord) => void;
  disabled?: boolean;
  className?: string;
  label?: string;
};

function isRecord(value: unknown): value is JsonRecord {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function arrayLength(value: unknown): number {
  return Array.isArray(value) ? value.length : 0;
}

export default function AdminAiFillButton({ kind, context, onApply, disabled = false, className = "", label }: Props) {
  const { token } = useAuth();
  const [open, setOpen] = useState(false);
  const [instruction, setInstruction] = useState("");
  const [generated, setGenerated] = useState<JsonRecord | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const title = kind === "course" ? "Fill course with AI" : kind === "module" ? "Fill module with AI" : "Fill lesson with AI";
  const generatedTitle = generated && typeof generated.title === "string" ? generated.title : kind === "lesson" ? "Lesson" : kind === "module" ? "Module" : "Course";
  const generatedSummary = generated
    ? kind === "lesson"
      ? generatedTitle + " · " + String(generated.duration_minutes || 0) + " min · " + arrayLength(generated.practical_examples) + " practical examples · " + arrayLength(generated.practice_questions) + " questions"
      : kind === "module"
        ? generatedTitle + " · " + arrayLength(generated.lessons) + " lesson outlines"
        : generatedTitle + " · " + arrayLength(generated.technologies) + " technologies"
    : "";

  const generate = async () => {
    if (!token || loading) return;
    const current = context.current && typeof context.current === "object"
      ? context.current as Record<string, unknown>
      : {};
    if (kind === "course" && !instruction.trim() && !(typeof current.title === "string" && current.title.trim())) {
      setError("Enter the course topic in Additional instructions before generating.");
      return;
    }
    setLoading(true);
    setError("");
    setGenerated(null);
    try {
      const response = await fetchWithAuth(API_BASE + "/admin/course-ai/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kind, instruction: instruction.trim(), context }),
      });
      if (!response.ok) {
        let message = "AI generation failed (" + response.status + ")";
        try {
          const body = await response.json();
          message = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail ?? body);
        } catch { /* keep fallback */ }
        throw new Error(message);
      }
      const body: unknown = await response.json();
      if (!isRecord(body)) throw new Error("The AI returned an invalid response.");
      setGenerated(body);
    } catch (err) {
      setError(err instanceof Error ? err.message : "AI generation failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const apply = () => {
    if (!generated) return;
    onApply(generated);
    setOpen(false);
    setGenerated(null);
    setInstruction("");
  };

  return <>
    <button type="button" disabled={disabled} onClick={() => { setOpen(true); setError(""); }} className={className || "inline-flex items-center gap-2 rounded-xl border border-[#A78BFA]/35 bg-[#7559E8]/10 px-4 py-2.5 text-sm font-semibold text-[#C4B5FD] transition hover:bg-[#7559E8]/20 disabled:opacity-50"}>
      <Sparkles size={15} /> {label || title}
    </button>
    {open && <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm" role="dialog" aria-modal="true" aria-labelledby="admin-ai-fill-title">
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-white/10 bg-[#111827] p-5 shadow-2xl sm:p-6">
        <div className="mb-4 flex items-start justify-between gap-3">
          <div><h2 id="admin-ai-fill-title" className="text-lg font-bold text-white">{title}</h2><p className="mt-1 text-xs leading-5 text-[#9299AE]">AI will prepare structured fields for this editor. Review the result, then apply it to the form. Nothing is saved or published automatically.</p></div>
          <button type="button" onClick={() => setOpen(false)} aria-label="Close AI generator" className="rounded-lg p-2 text-[#9299AE] hover:bg-white/5 hover:text-white"><X size={18}/></button>
        </div>
        <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-[#9299AE]">{kind === "lesson" ? "Full lesson instructions / reference lesson (optional)" : "Additional instructions (optional)"}</label>
        <textarea
          value={instruction}
          onChange={e => setInstruction(e.target.value)}
          rows={kind === "lesson" ? 18 : 8}
          spellCheck={false}
          placeholder={kind === "lesson" ? "Paste your complete lesson, reference material, or detailed instructions here. The full text will be sent to the AI." : kind === "module" ? "Specify the module topic, lesson count, sequence, and depth you require." : "Specify the course subject, target audience, scope, and level of detail you require."}
          className="min-h-[220px] w-full resize-y rounded-xl border border-white/10 bg-[#0B0F1D] px-4 py-3 text-sm leading-6 text-white placeholder:text-[#687087] outline-none focus:border-[#8B70FF] md:min-h-[360px]"
        />
        <div className="mt-2 flex flex-wrap items-start justify-between gap-2 text-xs leading-5 text-[#7F879D]">
          <p className="max-w-2xl">{kind === "lesson" ? "Paste the entire lesson or reference document. This field has no character limit and the complete text is included in the generation request. Extremely large instructions can still be subject to the AI provider's context limits." : "Include the topic, required structure, programming language, and any specific details you want the AI to follow."}</p>
          <span className="shrink-0 tabular-nums">{instruction.length.toLocaleString()} characters</span>
        </div>
        {error && <div className="mt-3 flex gap-2 rounded-lg border border-red-400/20 bg-red-400/10 p-3 text-sm text-red-200"><AlertCircle size={16} className="mt-0.5 shrink-0"/><span>{error}</span></div>}
        {generated && <div className="mt-4 rounded-xl border border-[#22C58B]/20 bg-[#22C58B]/[0.05] p-3">
          <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-[#86E3BB]"><Check size={16}/> Generated result ready to apply</div>
          <p className="mb-2 text-xs text-[#9299AE]">{generatedSummary}</p>
          <pre className="max-h-52 overflow-auto whitespace-pre-wrap break-words rounded-lg bg-black/20 p-3 text-[11px] leading-5 text-[#C8D0E0]">{JSON.stringify(generated, null, 2)}</pre>
        </div>}
        <div className="mt-5 flex flex-wrap justify-end gap-2">
          <button type="button" onClick={() => setOpen(false)} className="rounded-lg border border-white/10 px-4 py-2.5 text-sm text-[#B7BDD0] hover:bg-white/5">Cancel</button>
          {!generated ? <button type="button" onClick={generate} disabled={loading || !token} className="inline-flex items-center gap-2 rounded-lg bg-gradient-to-r from-[#7559E8] to-[#8B70FF] px-4 py-2.5 text-sm font-semibold text-white hover:brightness-110 disabled:opacity-50">{loading ? <><Loader2 size={15} className="animate-spin"/> Generating…</> : <><Sparkles size={15}/> Generate</>}</button> : <button type="button" onClick={apply} className="inline-flex items-center gap-2 rounded-lg bg-[#22C58B] px-4 py-2.5 text-sm font-semibold text-[#071B15] hover:brightness-110"><Check size={15}/> Apply to form</button>}
        </div>
      </div>
    </div>}
  </>;
}
