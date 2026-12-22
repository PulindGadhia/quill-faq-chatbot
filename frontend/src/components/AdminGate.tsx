import React, { useState } from 'react';
import { AlertCircle, ArrowRight, Lock, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

interface AdminGateProps {
  title: string;
  description: string;
  children: React.ReactNode;
}

export const AdminGate: React.FC<AdminGateProps> = ({ title, description, children }) => {
  const { isAuthenticated, isChecking, login } = useAuth();
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (isChecking) {
    return (
      <div className="max-w-md mx-auto my-16 surface-card rounded-2xl p-8 animate-pulse space-y-4">
        <div className="h-6 w-40 rounded bg-[var(--bg-subtle)]" />
        <div className="h-4 w-full rounded bg-[var(--bg-muted)]" />
        <div className="h-10 w-full rounded bg-[var(--bg-muted)]" />
      </div>
    );
  }

  if (isAuthenticated) {
    return <>{children}</>;
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(username, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Sign-in failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-md mx-auto my-12 px-4 animate-pop-in">
      <div className="surface-card rounded-3xl p-7 space-y-5">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-[var(--accent-soft)] text-[var(--accent-ink)] flex items-center justify-center">
            <Lock className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-medium text-[var(--accent-ink)]">Admin Sign In</p>
            <h2 className="font-heading text-xl font-semibold">{title}</h2>
          </div>
        </div>

        <p className="text-sm text-[var(--ink-secondary)] leading-relaxed">{description}</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="admin-user" className="block text-xs font-medium text-[var(--ink-secondary)] mb-1.5">
              Username
            </label>
            <input
              id="admin-user"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              autoComplete="username"
              className="w-full px-3.5 py-2.5 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)] focus:outline-none focus:border-[var(--accent-primary)] transition"
            />
          </div>

          <div>
            <label htmlFor="admin-pass" className="block text-xs font-medium text-[var(--ink-secondary)] mb-1.5">
              Password
            </label>
            <input
              id="admin-pass"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              placeholder="Enter password"
              autoComplete="current-password"
              className="w-full px-3.5 py-2.5 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)] focus:outline-none focus:border-[var(--accent-primary)] transition"
            />
          </div>

          {error && (
            <div className="flex items-center gap-2 text-xs text-red-700 dark:text-red-300 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900/60 px-3 py-2.5 rounded-xl">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white transition disabled:opacity-60 cursor-pointer"
          >
            <ShieldCheck className="w-4 h-4" />
            <span>{submitting ? 'Signing in...' : 'Continue'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </form>

        <p className="pt-3 border-t border-[var(--border-hairline)] text-xs text-[var(--ink-muted)]">
          For first-time setup, see the administrator instructions in the project README.
        </p>
      </div>
    </div>
  );
};
