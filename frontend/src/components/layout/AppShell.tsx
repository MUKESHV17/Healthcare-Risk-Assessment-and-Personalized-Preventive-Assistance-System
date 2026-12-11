import * as React from "react";
import { useState } from "react";
import { motion } from "framer-motion";
import {
  Activity,
  BookOpen,
  CalendarClock,
  FilePlus2,
  GitCompare,
  HeartPulse,
  History,
  Hospital,
  LayoutDashboard,
  Lock,
  LogOut,
  ShieldCheck,
  SlidersHorizontal,
  UserCircle2,
} from "lucide-react";
import { useTranslation } from "react-i18next";
import { Link, NavLink, useNavigate } from "react-router-dom";

import { DisclaimerBanner } from "@/components/common/DisclaimerBanner";
import { LanguageToggle } from "@/components/common/LanguageToggle";
import { ThemeToggle } from "@/components/common/ThemeToggle";
import { useAuth } from "@/contexts/AuthContext";
import { cn } from "@/lib/utils";

interface NavItem {
  to: string;
  labelKey: string;
  icon: React.ComponentType<{ className?: string }>;
  adminOnly?: boolean;
}

const NAV_ITEMS: NavItem[] = [
  { to: "/dashboard", labelKey: "nav.dashboard", icon: LayoutDashboard },
  { to: "/new-assessment", labelKey: "nav.newAssessment", icon: FilePlus2 },
  { to: "/history", labelKey: "nav.history", icon: History },
  { to: "/trends", labelKey: "nav.trends", icon: Activity },
  { to: "/compare", labelKey: "nav.compare", icon: GitCompare },
  { to: "/whatif", labelKey: "nav.whatIf", icon: SlidersHorizontal },
  { to: "/hospitals", labelKey: "nav.hospitals", icon: Hospital },
  { to: "/appointments", labelKey: "nav.appointments", icon: CalendarClock },
  { to: "/profile", labelKey: "nav.profile", icon: UserCircle2 },
  { to: "/model-method", labelKey: "nav.modelMethod", icon: BookOpen },
  { to: "/privacy", labelKey: "nav.privacy", icon: Lock },
  { to: "/admin", labelKey: "nav.admin", icon: ShieldCheck, adminOnly: true },
];

const MOBILE_NAV = NAV_ITEMS.slice(0, 5);

export function AppShell({ children }: { children: React.ReactNode }) {
  const { t } = useTranslation();
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

  const visibleItems = NAV_ITEMS.filter(
    (item) => !item.adminOnly || user?.role === "admin"
  );

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-xl focus:bg-primary focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-primary-foreground focus:shadow-lg"
      >
        Skip to main content
      </a>
      {/* Desktop Sidebar */}
      <aside className="hidden w-64 shrink-0 flex-col border-r border-border bg-card lg:flex">
        <div className="flex items-center gap-3 border-b border-border px-5 py-4">
          <Link to="/dashboard" className="flex items-center gap-3">
            <div className="med-gradient flex h-10 w-10 items-center justify-center rounded-xl text-white shadow-sm">
              <HeartPulse className="h-5 w-5" aria-hidden="true" />
            </div>
            <div>
              <span className="block text-base font-extrabold tracking-tight">
                {t("app.name")}
              </span>
              <span className="block text-[11px] text-muted-foreground">
                {t("app.tagline")}
              </span>
            </div>
          </Link>
        </div>

        <nav aria-label="Primary sidebar" className="flex-1 space-y-1 p-3">
          {visibleItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  cn(
                    "flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-colors",
                    isActive
                      ? "bg-accent text-accent-foreground font-semibold"
                      : "text-muted-foreground hover:bg-muted hover:text-foreground"
                  )
                }
              >
                <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                <span>{t(item.labelKey)}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-border p-4">
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
          >
            <LogOut className="h-4 w-4" aria-hidden="true" />
            <span>{t("nav.signOut")}</span>
          </button>
        </div>
      </aside>

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Bar */}
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-border bg-card/85 px-4 backdrop-blur-md sm:px-6">
          <div className="flex items-center gap-2.5 lg:hidden">
            <Link to="/dashboard" className="flex items-center gap-2">
              <div className="med-gradient flex h-8 w-8 items-center justify-center rounded-lg text-white">
                <HeartPulse className="h-4 w-4" aria-hidden="true" />
              </div>
              <span className="text-sm font-extrabold">{t("app.name")}</span>
            </Link>
          </div>

          <div className="hidden text-xs font-medium text-muted-foreground lg:block">
            {user ? `Signed in as ${user.name}` : ""}
          </div>

          <div className="flex items-center gap-2">
            <LanguageToggle />
            <ThemeToggle />

            <div className="relative">
              <button
                type="button"
                onClick={() => setMenuOpen((v) => !v)}
                aria-expanded={menuOpen}
                aria-label="User menu"
                className="flex items-center gap-2 rounded-xl border border-border bg-card px-2.5 py-1.5 text-xs font-semibold hover:bg-muted"
              >
                <UserCircle2 className="h-4 w-4 text-primary" aria-hidden="true" />
                <span className="hidden max-w-28 truncate sm:inline">
                  {user?.name ?? "Account"}
                </span>
              </button>

              {menuOpen && (
                <div className="absolute right-0 mt-2 w-48 rounded-2xl border border-border bg-popover p-1.5 shadow-xl">
                  <div className="border-b border-border px-3 py-2">
                    <p className="truncate text-xs font-bold">{user?.name}</p>
                    <p className="truncate text-[11px] text-muted-foreground">
                      {user?.email}
                    </p>
                  </div>
                  <Link
                    to="/profile"
                    onClick={() => setMenuOpen(false)}
                    className="mt-1 flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-medium hover:bg-muted"
                  >
                    <UserCircle2 className="h-3.5 w-3.5" />
                    {t("nav.profile")}
                  </Link>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-xs font-medium text-destructive hover:bg-muted"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                    {t("nav.signOut")}
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Page Content */}
        <motion.main
          id="main-content"
          tabIndex={-1}
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.2 }}
          className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 pb-24 sm:px-6 lg:pb-8"
        >
          {children}
        </motion.main>

        {/* Persistent Disclaimer Footer */}
        <footer className="pb-16 lg:pb-0">
          <DisclaimerBanner compact />
        </footer>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile navigation"
        className="fixed inset-x-0 bottom-0 z-40 flex h-16 items-center justify-around border-t border-border bg-card/95 px-2 backdrop-blur-md lg:hidden"
      >
        {MOBILE_NAV.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                cn(
                  "flex flex-col items-center gap-1 rounded-xl px-2.5 py-1 text-[11px] font-medium",
                  isActive ? "text-primary font-semibold" : "text-muted-foreground"
                )
              }
            >
              <Icon className="h-4 w-4" aria-hidden="true" />
              <span className="truncate">{t(item.labelKey)}</span>
            </NavLink>
          );
        })}
      </nav>
    </div>
  );
}
