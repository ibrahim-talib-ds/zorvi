"use client";

import { usePathname } from "next/navigation";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { TechnologyStrip } from "@/components/courses/TechnologyStrip";

export function ClientShellWrapper({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  const isAuthenticatedArea =
    pathname?.startsWith("/account") ||
    pathname?.startsWith("/admin") ||
    pathname?.startsWith("/build") ||
    pathname?.startsWith("/playground");

  // Authenticated layouts provide their own AppShell.
  if (isAuthenticatedArea) {
    return <>{children}</>;
  }

  // Public pages retain the public header and footer.
  return (
    <>
      <Header />
      <div className="sticky top-[72px] z-30 border-b border-white/5 bg-[#0B0F1D]/95 px-4 backdrop-blur-md sm:px-6">
        <div className="mx-auto max-w-7xl"><TechnologyStrip /></div>
      </div>
      <main className="min-h-screen flex-1">
        {children}
      </main>
      <Footer />
    </>
  );
}
