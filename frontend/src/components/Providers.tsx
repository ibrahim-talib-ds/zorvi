"use client";

import { AuthProvider } from "@/lib/auth/AuthContext";
import { SidebarProvider } from "@/lib/sidebar/SidebarContext";
import { CoursesFilterProvider } from "@/lib/context/CoursesFilterContext";

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <SidebarProvider>
      <AuthProvider><CoursesFilterProvider>{children}</CoursesFilterProvider></AuthProvider>
    </SidebarProvider>
  );
}
