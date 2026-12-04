"use client";

/* eslint-disable @next/next/no-img-element */

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import {
  ArrowRight, ChevronDown, LayoutDashboard, LogOut,
  Menu, UserRound, X,
} from "lucide-react";
import { useAuth } from "@/lib/auth/AuthContext";
import { useI18n } from "@/lib/i18n/I18nProvider";
import { locales } from "@/i18n/config";
import { ThemeToggle } from "@/components/theme/ThemeToggle";

const links = [
  { href: "/courses", label: "Academy" },
  { href: "/build", label: "Build" },
  { href: "/marketplace", label: "Marketplace" },
  { href: "/pricing", label: "Pricing" },
  { href: "/about", label: "About" },
];

function initials(name?: string | null, email?: string) {
  const source = name?.trim() || email?.split("@")[0] || "I";
  return source.split(/[\s._-]+/).filter(Boolean).slice(0, 2).map((part) => part[0]).join("").toUpperCase();
}

export function HomepageHeader() {
  const pathname = usePathname();
  const { user, isAuthenticated, isLoading, logout } = useAuth();
  const { lang, setLang } = useI18n();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const accountRef = useRef<HTMLDivElement>(null);
  const isAdmin = user?.roles?.some((role) => role.name === "admin" || role.name === "super_admin") ?? false;
  const dashboardHref = isAdmin ? "/admin" : "/account";
  const displayName = user?.full_name?.trim() || user?.email?.split("@")[0] || "Your account";

  useEffect(() => {
    const close = (event: PointerEvent) => {
      if (accountRef.current && event.target instanceof Node && !accountRef.current.contains(event.target)) setAccountOpen(false);
    };
    const escape = (event: KeyboardEvent) => {
      if (event.key === "Escape") { setAccountOpen(false); setMobileOpen(false); }
    };
    document.addEventListener("pointerdown", close);
    document.addEventListener("keydown", escape);
    return () => { document.removeEventListener("pointerdown", close); document.removeEventListener("keydown", escape); };
  }, []);

  useEffect(() => { setMobileOpen(false); setAccountOpen(false); }, [pathname]);

  return (
    <header className="ih-header">
      <div className="ih-header-inner">
        <Link href="/" className="ih-brand" aria-label="ibrant home">
          <Image src="/images/logo/ibrant_logo.png" alt="" width={36} height={36} priority className="ih-brand-mark" />
          <span>ibrant</span>
        </Link>

        <nav className="ih-main-nav" aria-label="Main navigation">
          {links.map((link) => (
            <Link key={link.href} href={link.href} aria-current={pathname === link.href ? "page" : undefined}
              className={pathname === link.href ? "ih-nav-link is-active" : "ih-nav-link"}>
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="ih-header-actions">
          <ThemeToggle compact />
          <label className="sr-only" htmlFor="ih-language">Language</label>
          <select id="ih-language" className="ih-language" value={lang}
            onChange={(event) => setLang(event.target.value as typeof lang)} aria-label="Choose language">
            {locales.map((locale) => <option key={locale.code} value={locale.code}>{locale.flag} {locale.code.toUpperCase()}</option>)}
          </select>

          {isLoading ? (
            <div className="ih-auth-placeholder" aria-label="Checking account"><span /></div>
          ) : isAuthenticated && user ? (
            <div className="ih-account-wrap" ref={accountRef}>
              <Link href={dashboardHref} className="ih-dashboard-link">
                <LayoutDashboard size={16} /> <span>{isAdmin ? "Admin" : "Dashboard"}</span>
              </Link>
              <button type="button" className="ih-avatar-button" aria-label="Open account menu"
                aria-expanded={accountOpen} onClick={() => setAccountOpen((value) => !value)}>
                {user.avatar_url ? <img src={user.avatar_url} alt="" /> : <span>{initials(user.full_name, user.email)}</span>}
                <ChevronDown size={14} />
              </button>
              {accountOpen && (
                <div className="ih-account-menu">
                  <div className="ih-account-summary">
                    <span className="ih-account-avatar">{initials(user.full_name, user.email)}</span>
                    <span className="ih-account-identity"><strong>{displayName}</strong><small>{user.email}</small></span>
                  </div>
                  <div className="ih-account-divider" />
                  <Link href={dashboardHref} onClick={() => setAccountOpen(false)}><LayoutDashboard size={16} /> {isAdmin ? "Admin dashboard" : "My dashboard"}</Link>
                  <Link href="/account/profile" onClick={() => setAccountOpen(false)}><UserRound size={16} /> Profile & settings</Link>
                  <button type="button" className="ih-logout-action" onClick={() => { setAccountOpen(false); logout(); }}><LogOut size={16} /> Sign out</button>
                </div>
              )}
            </div>
          ) : (
            <div className="ih-guest-actions">
              <Link href="/login" className="ih-signin-link">Sign in</Link>
              <Link href="/register" className="ih-signup-link">Create account <ArrowRight size={15} /></Link>
            </div>
          )}
        </div>

        <button type="button" className="ih-mobile-trigger" aria-label={mobileOpen ? "Close menu" : "Open menu"}
          aria-expanded={mobileOpen} aria-controls="ih-mobile-menu" onClick={() => setMobileOpen((value) => !value)}>
          {mobileOpen ? <X size={21} /> : <Menu size={21} />}
        </button>
      </div>

      {mobileOpen && (
        <div className="ih-mobile-menu" id="ih-mobile-menu">
          <nav aria-label="Mobile navigation">
            {links.map((link) => (
              <Link key={link.href} href={link.href} aria-current={pathname === link.href ? "page" : undefined}
                className={pathname === link.href ? "is-active" : ""}>
                {link.label}<ArrowRight size={15} />
              </Link>
            ))}
          </nav>
          <div className="ih-mobile-controls">
            <div className="ih-mobile-theme"><span>Appearance</span><ThemeToggle /></div>
            <select className="ih-language ih-mobile-language" value={lang}
              onChange={(event) => setLang(event.target.value as typeof lang)} aria-label="Choose language">
              {locales.map((locale) => <option key={locale.code} value={locale.code}>{locale.flag} {locale.name}</option>)}
            </select>
          </div>
          {isLoading ? <div className="ih-mobile-auth-loading">Checking account…</div> : isAuthenticated && user ? (
            <div className="ih-mobile-auth">
              <div className="ih-mobile-user"><span className="ih-account-avatar">{initials(user.full_name, user.email)}</span><span><strong>{displayName}</strong><small>{user.email}</small></span></div>
              <Link href={dashboardHref} className="ih-mobile-primary"><LayoutDashboard size={16} /> {isAdmin ? "Admin dashboard" : "My dashboard"}</Link>
              <button type="button" onClick={() => { setMobileOpen(false); logout(); }}><LogOut size={16} /> Sign out</button>
            </div>
          ) : (
            <div className="ih-mobile-guest">
              <Link href="/login" className="ih-mobile-secondary">Sign in</Link>
              <Link href="/register" className="ih-mobile-primary">Create account <ArrowRight size={15} /></Link>
            </div>
          )}
        </div>
      )}
    </header>
  );
}

const footerGroups = [
  { title: "Platform", links: [{ href: "/courses", label: "Academy" }, { href: "/build", label: "Build" }, { href: "/marketplace", label: "Marketplace" }, { href: "/pricing", label: "Pricing" }] },
  { title: "Explore", links: [{ href: "/about", label: "About ibrant" }, { href: "/guides", label: "Guides" }, { href: "/technologies", label: "Technologies" }] },
  { title: "Account", links: [{ href: "/login", label: "Sign in" }, { href: "/register", label: "Create account" }, { href: "/account", label: "Dashboard" }] },
  { title: "Information", links: [{ href: "/terms", label: "Terms of service" }, { href: "/privacy", label: "Privacy policy" }, { href: "/contact", label: "Contact" }] },
];

export function HomepageFooter() {
  return (
    <footer className="ih-footer">
      <div className="ih-footer-inner">
        <div className="ih-footer-top">
          <div className="ih-footer-brand">
            <Link href="/" className="ih-brand"><Image src="/images/logo/ibrant_logo.png" alt="" width={34} height={34} /><span>ibrant</span></Link>
            <p>A place to learn with purpose, build with confidence, and discover what comes next.</p>
            <span className="ih-tagline">Learn. Create. Launch.</span>
          </div>
          <div className="ih-footer-links">
            {footerGroups.map((group) => (
              <div key={group.title}><h3>{group.title}</h3>{group.links.map((link) => <Link key={link.href} href={link.href}>{link.label}</Link>)}</div>
            ))}
          </div>
        </div>
        <div className="ih-footer-bottom"><span>© {new Date().getFullYear()} ibrant. All rights reserved.</span><span>Built for curious minds and practical creators.</span></div>
      </div>
    </footer>
  );
}
