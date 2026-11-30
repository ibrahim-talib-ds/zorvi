"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft, Bot, CheckCircle2, CircleAlert, KeyRound, Loader2,
  Plus, RefreshCw, Save, ShieldCheck, Trash2, Zap,
} from "lucide-react";
import { useAuth, fetchWithAuth } from "@/lib/auth/AuthContext";
import { API_BASE } from "@/lib/api/client";

type Model = { id: string; name: string; context_length?: number | null; max_completion_tokens?: number | null };
type Usage = { available?: boolean; is_free_tier?: boolean; limit?: number | null; usage?: number | null; remaining?: number | null; limit_reset?: string | number | null; rate_limit?: Record<string, unknown> | null; label?: string | null };
type ProviderKey = {
  id?: string; label: string; masked_key?: string; models: Model[]; model_count: number;
  usage: Usage; status: string; last_checked_at?: string | null; last_error?: string | null;
  model_status?: Record<string, { cooldown_until: string; cooling_down: boolean }>;
  key_cooling_down?: boolean; key_cooldown_until?: string | null; api_key: string;
};
type PoolResponse = { configured: boolean; max_keys: number; key_count: number; total_free_models: number; keys: Omit<ProviderKey, "api_key">[] };

const emptyKey = (number: number): ProviderKey => ({
  label: "OpenRouter account " + number, models: [], model_count: 0, usage: {}, status: "new", api_key: "",
});

export default function AdminAIProvidersPage() {
  const { token, isLoading: authLoading } = useAuth();
  const [keys, setKeys] = useState<ProviderKey[]>([]);
  const [maxKeys, setMaxKeys] = useState(10);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    setError("");
    try {
      const response = await fetchWithAuth(API_BASE + "/admin/ai-providers");
      const data = await response.json() as PoolResponse & { detail?: string };
      if (!response.ok) throw new Error(data.detail || "Could not load provider keys.");
      setMaxKeys(data.max_keys || 10);
      setKeys((data.keys || []).map((item) => ({ ...item, api_key: "" })));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not load provider keys.");
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    if (!authLoading && token) void load();
  }, [authLoading, token, load]);

  const updateKey = (index: number, patch: Partial<ProviderKey>) => {
    setKeys((current) => current.map((item, i) => i === index ? { ...item, ...patch } : item));
  };

  const addKey = () => {
    if (keys.length >= maxKeys) return;
    setKeys((current) => [...current, emptyKey(current.length + 1)]);
    setMessage("");
    setError("");
  };

  const removeKey = (index: number) => {
    setKeys((current) => current.filter((_, i) => i !== index));
    setMessage("Key removed from this draft. Save changes to apply the removal.");
  };

  const save = async () => {
    setBusy(true); setError(""); setMessage("");
    try {
      const payload = {
        keys: keys.map((item) => ({
          ...(item.id ? { id: item.id } : {}),
          label: item.label,
          ...(item.api_key.trim() ? { api_key: item.api_key.trim() } : {}),
        })),
      };
      const response = await fetchWithAuth(API_BASE + "/admin/ai-providers", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not save provider keys.");
      setMessage("Saved " + data.key_count + " independent API key(s). " + data.total_free_models + " verified free model routes are available for failover.");
      await load();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not save provider keys.");
    } finally {
      setBusy(false);
    }
  };

  const refresh = async () => {
    setBusy(true); setError(""); setMessage("");
    try {
      const response = await fetchWithAuth(API_BASE + "/admin/ai-providers/refresh", { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not refresh model catalogues.");
      const drafts = keys.filter((item) => !item.id);
      const refreshed = (data.keys || []).map((item: Omit<ProviderKey, "api_key">) => ({
        ...item,
        api_key: keys.find((current) => current.id === item.id)?.api_key || "",
      }));
      setKeys([...refreshed, ...drafts]);
      setMessage("Refresh complete: " + data.ready_keys + " key(s) have verified free models, with " + data.total_free_models + " free model routes discovered.");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not refresh model catalogues.");
    } finally {
      setBusy(false);
    }
  };

  const test = async () => {
    setBusy(true); setError(""); setMessage("");
    try {
      const response = await fetchWithAuth(API_BASE + "/admin/ai-providers/test", { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Provider validation failed.");
      const results = (data.results || []) as Array<{ id: string; connected: boolean; status: string; error?: string; free_models_found: number; usage?: Usage }>;
      setKeys((current) => current.map((item) => {
        const checked = results.find((result) => result.id === item.id);
        return checked ? {
          ...item,
          status: checked.status || (checked.connected ? "ready" : "error"),
          last_error: checked.error || null,
          model_count: checked.free_models_found,
          usage: checked.usage || item.usage,
        } : item;
      }));
      const failed = results.filter((item) => !item.connected).length;
      setMessage(data.connected_keys + " of " + data.tested_keys + " API key(s) passed key and catalogue validation." + (failed ? " " + failed + " key(s) need attention." : "") + " Live inference capacity is checked when generation runs.");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Provider validation failed.");
    } finally {
      setBusy(false);
    }
  };

  const fmt = (value?: number | null) => value == null ? "Not reported" : Number(value).toLocaleString();
  const statusPresentation = (status: string) => {
    if (status === "ready") return { label: "Free models ready", className: "text-emerald-300 bg-emerald-400/10 border-emerald-400/20" };
    if (status === "no_free_models") return { label: "No free models found", className: "text-amber-200 bg-amber-400/10 border-amber-400/20" };
    if (status === "error") return { label: "Needs attention", className: "text-red-200 bg-red-400/10 border-red-400/20" };
    if (status === "needs_refresh") return { label: "Refresh required", className: "text-amber-200 bg-amber-400/10 border-amber-400/20" };
    return { label: "Not saved", className: "text-slate-300 bg-white/5 border-white/10" };
  };

  if (authLoading || loading) return <div className="flex justify-center py-24"><Loader2 className="animate-spin text-violet-300" size={30} /></div>;

  const totalModels = keys.reduce((total, item) => total + item.model_count, 0);
  const readyKeys = keys.filter((item) => item.status === "ready").length;

  return (
    <main className="mx-auto max-w-6xl px-4 py-8 pb-24 sm:px-6">
      <Link href="/admin" className="mb-6 inline-flex items-center gap-2 text-sm text-[#9299AE] hover:text-white"><ArrowLeft size={16} /> Admin dashboard</Link>
      <header className="mb-8 flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="mb-2 flex items-center gap-2 text-violet-300"><Bot size={20} /><span className="text-xs font-bold uppercase tracking-widest">ibrant ai</span></div>
          <h1 className="text-3xl font-extrabold text-white">AI Provider Pool</h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-[#AEB9CA]">
            Add up to 10 separate OpenRouter API keys. Each key is stored and validated independently, discovers its own free models, and has its own per-key status. Keys belonging to the same OpenRouter account may still share account-level limits.
          </p>
          <Link href="/admin/ai-providers/apinex" className="mt-3 inline-flex items-center gap-2 rounded-lg border border-violet-400/30 px-3 py-2 text-sm font-semibold text-violet-200 hover:bg-violet-400/10">Configure APInex provider →</Link>
        </div>
        <span className="inline-flex items-center gap-2 rounded-full border border-emerald-400/25 bg-emerald-400/10 px-3 py-2 text-xs font-semibold text-emerald-200"><ShieldCheck size={15} /> Strictly free models</span>
      </header>

      {error && <div role="alert" className="mb-5 flex items-start gap-2 rounded-xl border border-red-400/25 bg-red-400/10 p-4 text-sm text-red-200"><CircleAlert size={17} className="mt-0.5 shrink-0" /> {error}</div>}
      {message && <div role="status" className="mb-5 rounded-xl border border-emerald-400/25 bg-emerald-400/10 p-4 text-sm text-emerald-200">{message}</div>}

      <section className="mb-6 grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl border border-white/10 bg-[#111827] p-4"><p className="text-xs text-[#9299AE]">Separate API keys</p><p className="mt-1 text-2xl font-bold text-white">{keys.filter((item) => item.id).length} / {maxKeys}</p></div>
        <div className="rounded-xl border border-white/10 bg-[#111827] p-4"><p className="text-xs text-[#9299AE]">Keys with free models</p><p className="mt-1 text-2xl font-bold text-emerald-300">{readyKeys}</p></div>
        <div className="rounded-xl border border-white/10 bg-[#111827] p-4"><p className="text-xs text-[#9299AE]">Discovered free model routes</p><p className="mt-1 text-2xl font-bold text-white">{totalModels}</p></div>
      </section>

      <section className="mb-6 rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div><h2 className="font-bold text-white">Separate API keys</h2><p className="mt-1 text-xs leading-5 text-[#9299AE]">Enter one credential per slot. Leave a saved key field blank to keep its current credential.</p></div>
          <span className="rounded-full border border-white/10 px-3 py-1 text-xs text-[#AEB9CA]">{keys.length} / {maxKeys} slots used</span>
        </div>

        <div className="space-y-4">
          {keys.map((item, index) => {
            const status = statusPresentation(item.status);
            return (
              <article key={item.id || "draft-" + index} className="rounded-xl border border-white/10 bg-[#080D18] p-4 sm:p-5">
                <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <div className="rounded-lg bg-violet-500/15 p-2.5 text-violet-300"><KeyRound size={18} /></div>
                    <div><p className="text-sm font-semibold text-white">API key slot {index + 1}</p><p className="mt-0.5 text-xs text-[#9299AE]">{item.id ? "Saved credential " + (item.masked_key || "") : "New credential — not saved yet"}</p></div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={"rounded-full border px-2.5 py-1 text-[11px] font-semibold " + status.className}>{status.label}</span>
                    <button type="button" onClick={() => removeKey(index)} disabled={busy} aria-label={"Remove API key slot " + (index + 1)} className="rounded-lg border border-red-400/20 p-2 text-red-200 hover:bg-red-400/10 disabled:opacity-40"><Trash2 size={16} /></button>
                  </div>
                </div>

                <div className="grid gap-3 md:grid-cols-2">
                  <label className="block">
                    <span className="mb-1.5 block text-xs font-medium text-[#BFC8D8]">Account label</span>
                    <input value={item.label} onChange={(event) => updateKey(index, { label: event.target.value })} maxLength={64} placeholder={"OpenRouter account " + (index + 1)} className="w-full rounded-lg border border-white/10 bg-[#111827] px-3 py-2.5 text-sm text-white outline-none focus:border-violet-400" />
                  </label>
                  <label className="block">
                    <span className="mb-1.5 block text-xs font-medium text-[#BFC8D8]">OpenRouter API key</span>
                    <input type="password" autoComplete="new-password" value={item.api_key} onChange={(event) => updateKey(index, { api_key: event.target.value })} placeholder={item.id ? "Saved securely — blank keeps current key" : "Paste a separate API key"} className="w-full rounded-lg border border-white/10 bg-[#111827] px-3 py-2.5 text-sm text-white outline-none focus:border-violet-400" />
                  </label>
                </div>

                {item.key_cooling_down && (
                  <p className="mt-3 text-xs text-amber-200">
                    This API key was rejected by OpenRouter and is temporarily skipped until {item.key_cooldown_until ? new Date(item.key_cooldown_until).toLocaleTimeString() : "the cooldown expires"}. Test or refresh after correcting the credential.
                  </p>
                )}
                {item.last_error && <p className="mt-3 text-xs text-red-200">{item.last_error}</p>}
                {item.id && (
                  <>
                  <div className="mt-4 grid gap-2 rounded-lg border border-white/5 bg-white/[0.025] p-3 sm:grid-cols-3">
                    <div><p className="text-[11px] text-[#9299AE]">Free models</p><p className="mt-1 text-sm font-semibold text-white">{item.model_count}</p></div>
                    <div><p className="text-[11px] text-[#9299AE]">Account usage</p><p className="mt-1 text-sm font-semibold text-white">{item.usage?.usage == null ? "Not reported" : Number(item.usage.usage).toFixed(3)}</p></div>
                    <div><p className="text-[11px] text-[#9299AE]">Remaining quota</p><p className="mt-1 text-sm font-semibold text-white">{fmt(item.usage?.remaining)}{item.usage?.limit != null ? " / " + fmt(item.usage.limit) : ""}</p></div>
                  </div>
                  {(item.usage?.limit_reset != null || item.usage?.is_free_tier != null) && (
                    <p className="mt-2 text-[11px] text-[#9299AE]">
                      {item.usage?.is_free_tier != null ? "Tier: " + (item.usage.is_free_tier ? "Free" : "Not identified as free") : ""}
                      {item.usage?.limit_reset != null ? (item.usage?.is_free_tier != null ? " · " : "") + "Limit reset: " + String(item.usage.limit_reset) : ""}
                    </p>
                  )}
                  </>
                )}

                {item.models.length > 0 && (
                  <details className="mt-3">
                    <summary className="cursor-pointer select-none text-xs font-medium text-violet-200">View {item.models.length} verified free model route(s)</summary>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {item.models.map((model) => {
                        const cooldown = item.model_status?.[model.id];
                        return <span key={model.id} title={cooldown?.cooling_down ? "Cooling until " + new Date(cooldown.cooldown_until).toLocaleTimeString() : model.id} className="inline-flex max-w-full items-center gap-1.5 rounded-md border border-white/10 bg-white/5 px-2 py-1 text-[11px] text-[#C6D0E0]">
                          <CheckCircle2 size={12} className="shrink-0 text-emerald-300" /><span className="truncate">{model.name}</span>{cooldown?.cooling_down && <span className="text-amber-200">cooldown</span>}
                        </span>;
                      })}
                    </div>
                  </details>
                )}
                {item.id && item.last_checked_at && <p className="mt-3 text-[10px] text-[#778198]">Last checked: {new Date(item.last_checked_at).toLocaleString()}</p>}
              </article>
            );
          })}
          {keys.length === 0 && <div className="rounded-xl border border-dashed border-white/15 p-8 text-center text-sm text-[#9299AE]">No API keys configured. Add your first separate OpenRouter account below.</div>}
        </div>

        <div className="mt-5 flex flex-wrap gap-2">
          <button type="button" onClick={addKey} disabled={busy || keys.length >= maxKeys} className="inline-flex items-center gap-2 rounded-lg border border-violet-400/30 px-4 py-2.5 text-sm font-semibold text-violet-200 hover:bg-violet-400/10 disabled:opacity-40"><Plus size={16} /> Add API key ({Math.max(0, maxKeys - keys.length)} slots left)</button>
          <button type="button" onClick={save} disabled={busy} className="inline-flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-violet-500 disabled:opacity-50">{busy ? <Loader2 size={16} className="animate-spin" /> : <Save size={16} />} Save all keys</button>
          <button type="button" onClick={test} disabled={busy || keys.filter((item) => item.id).length === 0} className="inline-flex items-center gap-2 rounded-lg border border-white/15 px-4 py-2.5 text-sm font-semibold text-white hover:bg-white/5 disabled:opacity-40"><Zap size={16} /> Test all keys</button>
          <button type="button" onClick={refresh} disabled={busy || keys.filter((item) => item.id).length === 0} className="inline-flex items-center gap-2 rounded-lg border border-white/15 px-4 py-2.5 text-sm font-semibold text-white hover:bg-white/5 disabled:opacity-40"><RefreshCw size={16} /> Refresh free models</button>
        </div>
      </section>

      <section className="rounded-xl border border-white/10 bg-[#111827] p-4 text-xs leading-5 text-[#9299AE]">
        <p className="mb-1 flex items-center gap-2 font-semibold text-[#D5DEEC]"><ShieldCheck size={14} className="text-emerald-300" /> Free-only routing and credential security</p>
        Every key is encrypted at rest and masked in the admin interface. Each key is queried separately for its free catalogue and per-key quota information. Generation rotates across keys before trying alternate models, skips a key rejected by OpenRouter, and never falls back to a paid model. Multiple keys from the same OpenRouter account may share account-level credits or limits. OpenRouter may not publish exact per-model capacity or reset times; a successful key check does not guarantee every free inference route is currently available.
      </section>
    </main>
  );
}
