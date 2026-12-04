"use client";

import { usePathname } from "next/navigation";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { HomepageHeader, HomepageFooter } from "@/components/home/HomepageShell";

export function ClientShellWrapper({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  const isAuthenticatedArea =
    pathname?.startsWith("/account") ||
    pathname?.startsWith("/admin") ||
    pathname?.startsWith("/build") ||
    pathname?.startsWith("/playground");

  if (isAuthenticatedArea) {
    return <>{children}</>;
  }

  // The homepage has its own marketing shell. All other public routes retain
  // the established site-wide header and footer.
  if (pathname === "/") {
    return (
      <>
        <HomepageHeader />
        <main id="main-content" className="min-h-screen flex-1">
          {children}
        </main>
        <HomepageFooter />
      </>
    );
  }

  return (
    <>
      <Header />
      <main className="min-h-screen flex-1 pt-[72px]">
        {children}
      </main>
      <Footer />
    </>
  );
}
