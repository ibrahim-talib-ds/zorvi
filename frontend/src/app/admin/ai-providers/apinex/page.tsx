"use client";
import {useCallback,useEffect,useState} from "react";
import Link from "next/link";
import {ArrowLeft,CheckCircle2,Loader2,Save,ShieldCheck,Zap,RefreshCw} from "lucide-react";
import {useAuth,fetchWithAuth} from "@/lib/auth/AuthContext";
import {API_BASE} from "@/lib/api/client";
type Data={configured?:boolean;masked_key?:string;models?:{id:string;name:string}[];subscription?:{mode?:string;allowed?:boolean;tokens_remaining?:number|null;token_limit?:number|null;tokens_used?:number|null;resets_at_utc?:string|null};balance?:{balance_usd?:number|null;rpm?:number|null}};
export default function AdminAPInexPage(){
 const {token,isLoading}=useAuth(); const [data,setData]=useState<Data>({}); const [key,setKey]=useState(""); const [busy,setBusy]=useState(false); const [loading,setLoading]=useState(true); const [message,setMessage]=useState(""); const [error,setError]=useState("");
 const load=useCallback(async()=>{if(!token)return;setLoading(true);try{const r=await fetchWithAuth(API_BASE+"/admin/ai-providers/apinex");const d=await r.json();if(!r.ok)throw Error(d.detail||"Could not load APInex");setData(d);}catch(e){setError(e instanceof Error?e.message:"Load failed");}finally{setLoading(false);}},[token]);
 useEffect(()=>{if(!isLoading&&token)void load();},[isLoading,token,load]);
 const call=async(path:string,body?:object)=>{setBusy(true);setError("");setMessage("");try{const r=await fetchWithAuth(API_BASE+"/admin/ai-providers/apinex"+path,{method:body?"PUT":"POST",...(body?{headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:{})});const d=await r.json();if(!r.ok)throw Error(d.detail||"APInex request failed");if(path===""){setKey("");setMessage("Key saved. "+d.model_count+" eligible free models discovered.");}else if(path==="/test")setMessage("Live inference passed: "+d.model+" — "+d.response);else setMessage("Catalogue refreshed: "+d.model_count+" eligible free models.");await load();}catch(e){setError(e instanceof Error?e.message:"Request failed");}finally{setBusy(false);}};
 if(isLoading||loading)return <div className="flex justify-center py-24"><Loader2 className="animate-spin"/></div>;
 return <main className="mx-auto max-w-4xl px-4 py-8">
 <Link href="/admin/ai-providers" className="mb-6 inline-flex items-center gap-2 text-sm text-[#9299AE]"><ArrowLeft size={16}/> AI Provider Pool</Link>
 <h1 className="text-3xl font-extrabold text-white">APInex Provider</h1><p className="mt-2 text-sm text-[#AEB9CA]">Connect one APInex key. Only catalogue entries marked allowFree=true with zero input and output prices are accepted. Subscription-only and paid models are excluded.</p>
 <div className="mt-5 rounded-2xl border border-white/10 bg-[#111827] p-5">
 <div className="mb-4 flex items-center gap-2 text-emerald-200"><ShieldCheck size={17}/> Strict free-only routing</div>
 <p className="mb-3 text-xs text-[#9299AE]">{data.configured?"Saved key: "+(data.masked_key||"••••"):"No APInex key configured."}</p>
 <input type="password" autoComplete="new-password" value={key} onChange={e=>setKey(e.target.value)} placeholder={data.configured?"Enter a new key to replace saved key":"Paste APInex API key"} className="w-full rounded-lg border border-white/10 bg-[#080D18] p-3 text-sm text-white"/>
 <p className="mt-2 text-xs text-[#9299AE]">Base URL: https://api.apinex.bond/v1. Credentials are encrypted in the database.</p>
 <div className="mt-4 flex flex-wrap gap-2">
 <button disabled={busy||key.trim().length<8} onClick={()=>void call("",{api_key:key.trim()})} className="inline-flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2.5 text-sm text-white disabled:opacity-40"><Save size={16}/> Save and verify</button>
 <button disabled={busy||!data.configured} onClick={()=>void call("/test")} className="inline-flex items-center gap-2 rounded-lg border border-white/15 px-4 py-2.5 text-sm text-white disabled:opacity-40"><Zap size={16}/> Test live free model</button>
 <button disabled={busy||!data.configured} onClick={()=>void call("/refresh")} className="inline-flex items-center gap-2 rounded-lg border border-white/15 px-4 py-2.5 text-sm text-white disabled:opacity-40"><RefreshCw size={16}/> Refresh models</button>
 </div>{busy&&<p className="mt-3 text-xs text-violet-200"><Loader2 className="mr-2 inline animate-spin" size={13}/>Working…</p>}
 {error&&<p role="alert" className="mt-3 text-sm text-red-300">{error}</p>}{message&&<p role="status" className="mt-3 text-sm text-emerald-300">{message}</p>}
 </div>
 {data.configured&&<div className="mt-5 grid gap-3 sm:grid-cols-3">
 <div className="rounded-xl border border-white/10 bg-[#111827] p-4"><p className="text-xs text-[#9299AE]">Eligible free models</p><p className="mt-1 text-2xl text-white">{data.models?.length||0}</p></div>
 <div className="rounded-xl border border-white/10 bg-[#111827] p-4"><p className="text-xs text-[#9299AE]">Free allowance remaining</p><p className="mt-1 text-2xl text-white">{data.subscription?.tokens_remaining?.toLocaleString()??"Unknown"}</p></div>
 <div className="rounded-xl border border-white/10 bg-[#111827] p-4"><p className="text-xs text-[#9299AE]">Account RPM</p><p className="mt-1 text-2xl text-white">{data.balance?.rpm??"Unknown"}</p></div></div>}
 {!!data.models?.length&&<section className="mt-5 rounded-xl border border-white/10 bg-[#111827] p-5"><h2 className="mb-3 font-bold text-white">Verified free models</h2><div className="flex flex-wrap gap-2">{data.models.map(m=><span key={m.id} className="inline-flex items-center gap-1 rounded border border-white/10 bg-white/5 px-2 py-1 text-xs text-[#C6D0E0]"><CheckCircle2 size={12} className="text-emerald-300"/>{m.id}</span>)}</div><p className="mt-3 text-xs text-[#9299AE]">{data.subscription?.tokens_used?.toLocaleString()??"?"} used / {data.subscription?.token_limit?.toLocaleString()??"?"} tokens. {data.subscription?.resets_at_utc||""}</p></section>}
 <p className="mt-5 rounded-xl border border-white/10 bg-[#111827] p-4 text-xs leading-5 text-[#9299AE]">A zero model price alone is not enough. APInex free models use a separate weighted daily allowance. ZORVI checks allowFree=true, zero pricing and account permission. Paid wallet models are never used as fallback.</p>
 </main>;
}
