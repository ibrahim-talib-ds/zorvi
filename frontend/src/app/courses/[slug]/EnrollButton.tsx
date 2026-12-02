"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { Loader2, ArrowRight, CheckCircle2, RefreshCw, LogIn } from "lucide-react";
import { useAuth } from "@/lib/auth/AuthContext";
import { API_BASE } from "@/lib/api/client";

interface Props {
  courseSlug: string;
  firstLessonId: string | null;
  isEnrolled?: boolean;
  progress?: {
    completedLessons: number;
    totalLessons: number;
    percentComplete: number;
    isComplete: boolean;
  };
}

export function EnrollButton({ courseSlug, firstLessonId, isEnrolled = false, progress }: Props) {
  const router = useRouter();
  const { token, isAuthenticated, isLoading } = useAuth();
  const attemptedCourse = useRef<string | null>(null);
  const [enrolling, setEnrolling] = useState(false);
  const [enrolled, setEnrolled] = useState(isEnrolled);
  const [error, setError] = useState<string | null>(null);

  const enroll = async () => {
    if (!token) return;
    setError(null);
    setEnrolling(true);
    try {
      const res = await fetch(`${API_BASE}/courses/${courseSlug}/enroll`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
      });
      if (res.status === 401) {
        router.push(`/login?return=${encodeURIComponent(`/courses/${courseSlug}`)}`);
        return;
      }
      if (!res.ok) throw new Error(await res.text());
      setEnrolled(true);
      router.refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Automatic enrollment failed");
    } finally {
      setEnrolling(false);
    }
  };

  // Visiting a course page enrolls an authenticated student automatically.
  useEffect(() => {
    setEnrolled(isEnrolled);
    if (isEnrolled || isLoading || !isAuthenticated || !token || attemptedCourse.current === courseSlug) return;
    attemptedCourse.current = courseSlug;
    void enroll();
    // enroll is intentionally invoked once per course slug.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isEnrolled, isLoading, isAuthenticated, token, courseSlug]);

  const handleContinue = () => {
    if (firstLessonId) router.push(`/courses/${courseSlug}/lessons/${firstLessonId}`);
    else router.refresh();
  };

  if (isLoading || enrolling) {
    return (
      <div className="w-full rounded-lg border border-white/10 bg-white/5 px-6 py-3.5 text-sm font-semibold text-[#B7BDD0] flex items-center justify-center gap-2" role="status">
        <Loader2 size={16} className="animate-spin" /> {enrolling ? "Enrolling you automatically..." : "Checking your account..."}
      </div>
    );
  }

  if (enrolled) {
    return (
      <div className="space-y-3">
        <div className="flex items-center justify-between gap-3 text-sm text-[#22C58B] font-medium">
          <span className="inline-flex items-center gap-2"><CheckCircle2 size={16} /> You&apos;re enrolled</span>
          {progress && <span className="text-xs text-[#B7BDD0] tabular-nums">{Math.round(progress.percentComplete)}%</span>}
        </div>
        {progress && (
          <div className="h-2 overflow-hidden rounded-full bg-white/10" role="progressbar" aria-label="Course progress" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(progress.percentComplete)}>
            <div className="h-full rounded-full bg-gradient-to-r from-[#7559E8] to-[#22C58B] transition-all" style={{ width: `${Math.min(100, Math.max(0, progress.percentComplete))}%` }} />
          </div>
        )}
        {progress && <p className="text-xs text-[#7A8199]">{progress.completedLessons} of {progress.totalLessons} lessons completed</p>}
        <button onClick={handleContinue} className="w-full rounded-lg bg-gradient-to-r from-[#7559E8] to-[#8B70FF] px-6 py-3.5 text-sm font-semibold text-white transition hover:brightness-110 flex items-center justify-center gap-2 shadow-lg shadow-[#7559E8]/20">
          {progress?.isComplete ? "Review Course" : "Start Learning"} <ArrowRight size={16} />
        </button>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="space-y-2">
        <button onClick={() => router.push(`/login?return=${encodeURIComponent(`/courses/${courseSlug}`)}`)} className="w-full rounded-lg bg-gradient-to-r from-[#7559E8] to-[#8B70FF] px-6 py-3.5 text-sm font-semibold text-white transition hover:brightness-110 flex items-center justify-center gap-2">
          <LogIn size={16} /> Sign in to start learning
        </button>
        <p className="text-xs text-[#7A8199] text-center">You will be enrolled automatically after signing in.</p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <button onClick={() => { attemptedCourse.current = courseSlug; void enroll(); }} disabled={enrolling} className="w-full rounded-lg bg-gradient-to-r from-[#7559E8] to-[#8B70FF] px-6 py-3.5 text-sm font-semibold text-white transition hover:brightness-110 disabled:opacity-50 flex items-center justify-center gap-2">
        <RefreshCw size={16} /> Retry automatic enrollment
      </button>
      {error && <p className="text-xs text-[#F05D70]" role="alert">{error}</p>}
    </div>
  );
}
