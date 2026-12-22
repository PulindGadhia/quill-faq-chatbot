import React, { useEffect, useState } from 'react';
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom';
import {
  AlertCircle,
  BarChart3,
  BookOpen,
  Database,
  FlaskConical,
  Home,
  LogOut,
  Menu,
  MessageSquare,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Settings,
  ShieldCheck,
  Sun,
  X,
} from 'lucide-react';
import { QuillLogo } from './QuillLogo';
import { useTheme } from '../context/ThemeContext';
import { api } from '../lib/api';
import { useAuth } from '../context/AuthContext';

interface NavItem {
  to: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  group: 'main' | 'manage' | 'system';
}

const NAV_ITEMS: NavItem[] = [
  { to: '/chat', label: 'AI Chat', icon: MessageSquare, group: 'main' },
  { to: '/explorer', label: 'FAQ Library', icon: BookOpen, group: 'main' },
  { to: '/admin/knowledge', label: 'Manage FAQs', icon: Database, group: 'manage' },
  { to: '/admin/gaps', label: 'Missing Topics', icon: AlertCircle, group: 'manage' },
  { to: '/admin/analytics', label: 'Insights', icon: BarChart3, group: 'manage' },
  { to: '/admin/playground', label: 'Test Lab', icon: FlaskConical, group: 'manage' },
  { to: '/settings', label: 'Settings', icon: Settings, group: 'system' },
];

const ROUTE_TITLES: Record<string, string> = {
  '/chat': 'AI Chat',
  '/explorer': 'FAQ Library',
  '/admin/knowledge': 'Manage FAQs',
  '/admin/analytics': 'Insights',
  '/admin/gaps': 'Missing Topics',
  '/admin/playground': 'Test Lab',
  '/settings': 'Settings',
};

export const WorkspaceLayout: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated, username, logout } = useAuth();
  const [compact, setCollapsed] = useState(false);
  const [online, setOnline] = useState<boolean | null>(null);
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const collapsed = compact && !mobileOpen;

  useEffect(() => {
    let active = true;
    async function check() {
      try {
        const health = await api.health();
        if (active) {
          setOnline(health.status === 'ok');
        }
      } catch {
        if (active) setOnline(false);
      }
    }
    check();
    const timer = setInterval(check, 45000);
    return () => { active = false; clearInterval(timer); };
  }, []);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMobileOpen(false);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const pageTitle = ROUTE_TITLES[location.pathname] || 'Quill';

  useEffect(() => {
    document.title = pageTitle + ' · Quill';
    return () => {document.title = 'Quill — AI FAQ Assistant';};
  }, [pageTitle]);

  const renderNavGroup = (group: 'main' | 'manage' | 'system', heading?: string) => {
    const items = NAV_ITEMS.filter((i) => i.group === group);
    return (
      <div className="space-y-1">
        {!collapsed && heading && (
          <div className="px-3 pt-3 pb-1 text-[11px] font-medium text-[var(--ink-muted)]">
            {heading}
          </div>
        )}
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              aria-label={item.label} title={collapsed ? item.label : undefined}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 ${
                  isActive
                    ? 'bg-[var(--accent-soft)] text-[var(--accent-ink)] shadow-2xs'
                    : 'text-[var(--ink-secondary)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)]'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </NavLink>
          );
        })}
      </div>
    );
  };

  const sidebarContent = (
    <div className="flex flex-col h-full">
      <div className="h-15 px-4 flex items-center justify-between border-b border-[var(--border-hairline)]">
        <Link to="/" className={collapsed ? "hidden" : ""}>
          <QuillLogo compact={collapsed} />
        </Link>
        <button
          type="button"
          onClick={() => setCollapsed((c) => !c)}
          className="hidden lg:inline-flex p-1.5 rounded-lg text-[var(--ink-muted)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)] transition cursor-pointer"
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
        </button>
        <button
          type="button"
          onClick={() => setMobileOpen(false)}
          className="lg:hidden p-1.5 rounded-lg text-[var(--ink-muted)] hover:text-[var(--ink-primary)]"
          aria-label="Close navigation"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-3">
        {renderNavGroup('main')}
        <div className="border-t border-[var(--border-hairline)] my-2" />
        {renderNavGroup('manage', 'Manage')}
        <div className="border-t border-[var(--border-hairline)] my-2" />
        {renderNavGroup('system')}
      </div>

      <div className="p-3 border-t border-[var(--border-hairline)] space-y-2">
        <Link
          to="/"
          className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-medium text-[var(--ink-secondary)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)] transition"
        >
          <Home className="w-3.5 h-3.5 shrink-0" />
          {!collapsed && <span>Home</span>}
        </Link>
        {isAuthenticated && !collapsed && (
          <div className="flex items-center justify-between px-3 py-2 rounded-xl bg-[var(--bg-muted)] text-xs">
            <span className="inline-flex items-center gap-1.5 text-[var(--accent-ink)] font-medium truncate">
              <ShieldCheck className="w-3.5 h-3.5 shrink-0" />
              {username}
            </span>
            <button
              type="button"
              onClick={logout}
              className="text-[var(--ink-muted)] hover:text-red-600 dark:hover:text-red-400 transition cursor-pointer"
              title="Sign out"
            >
              <LogOut className="w-3.5 h-3.5" />
            </button>
          </div>
        )}
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[var(--bg-canvas)] text-[var(--ink-primary)]">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden lg:flex sticky top-0 h-dvh flex-col shrink-0 border-r border-[var(--border-hairline)] bg-[var(--bg-surface)] transition-all duration-200 ${
          collapsed ? 'w-[72px]' : 'w-60'
        }`}
      >
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-black/40 backdrop-blur-[2px]" onClick={() => setMobileOpen(false)} />
          <aside className="relative z-10 w-72 max-w-[82vw] bg-[var(--bg-surface)] border-r border-[var(--border-hairline)] h-full animate-fade-slide">
            {sidebarContent}
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-15 px-4 sm:px-6 border-b border-[var(--border-hairline)] bg-[var(--bg-surface)]/85 backdrop-blur-md flex items-center justify-between gap-4 sticky top-0 z-30">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-xl border border-[var(--border-hairline)] text-[var(--ink-secondary)]"
              aria-label="Open menu"
            >
              <Menu className="w-4 h-4" />
            </button>
            <h1 className="font-heading font-semibold text-base sm:text-lg truncate">{pageTitle}</h1>
          </div>

          <div className="flex items-center gap-2.5">
            <span className="hidden sm:inline-flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-full bg-[var(--bg-muted)] text-[var(--ink-secondary)]">
              <span className={`w-2 h-2 rounded-full ${online === null ? 'bg-slate-400' : online ? 'bg-emerald-500' : 'bg-red-500'}`} />
              {online === null ? 'Checking' : online ? 'FAQ search ready' : 'Offline'}
            </span>
            <button
              type="button"
              onClick={toggleTheme}
              className="p-2 rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] hover:bg-[var(--bg-muted)] text-[var(--ink-secondary)] hover:text-[var(--ink-primary)] transition cursor-pointer"
              aria-label="Toggle dark mode"
              title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
            >
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
          </div>
        </header>

        <main className="flex-1 min-w-0">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
