import React, { useCallback, useEffect, useState } from 'react';
import {
  CheckCircle2,
  KeyRound,
  LogOut,
  Moon,
  RefreshCw,
  Save,
  ShieldCheck,
  Sun,
} from 'lucide-react';
import { AdminGate } from '../components/AdminGate';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { api } from '../lib/api';
import type { AdminSettings, IndexStats } from '../types';

export const SettingsPage: React.FC = () => {
  const { theme, setTheme } = useTheme();
  const { isAuthenticated, username, logout } = useAuth();

  const [settings, setSettings] = useState<AdminSettings | null>(null);
  const [indexStats, setIndexStats] = useState<IndexStats>({});
  const [saving, setSaving] = useState(false);
  const [rebuilding, setRebuilding] = useState(false);
  const [banner, setBanner] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [currentPw, setCurrentPw] = useState('');
  const [newPw, setNewPw] = useState('');
  const [changingPw, setChangingPw] = useState(false);

  const loadAdminSettings = useCallback(async () => {
    if (!isAuthenticated) return;
    try {
      const res = await api.adminGetSettings();
      setSettings(res.settings);
      setIndexStats(res.index_stats);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load settings.');
    }
  }, [isAuthenticated]);

  useEffect(() => {
    loadAdminSettings();
  }, [loadAdminSettings]);

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settings) return;
    setSaving(true);
    setError(null);
    try {
      const res = await api.adminUpdateSettings(settings);
      setSettings(res.settings);
      setBanner('Settings saved.');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not save settings.');
    } finally {
      setSaving(false);
    }
  };

  const handleRebuild = async () => {
    setRebuilding(true);
    setError(null);
    try {
      const res = await api.adminRebuildIndex();
      setIndexStats(res.index_stats);
      setBanner(`Refreshed ${res.index_stats.total_faqs} FAQs in ${res.index_stats.rebuild_ms?.toFixed(0)} ms.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Refresh failed.');
    } finally {
      setRebuilding(false);
    }
  };

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setChangingPw(true);
    setError(null);
    try {
      await api.changePassword(currentPw, newPw);
      setCurrentPw('');
      setNewPw('');
      setBanner('Password updated.');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not update password.');
    } finally {
      setChangingPw(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-7 space-y-6 animate-fade-slide">
      {/* Theme */}
      <section className="surface-card rounded-3xl p-6 space-y-4">
        <div>
          <h2 className="font-heading text-xl font-semibold">Theme</h2>
          <p className="text-xs text-[var(--ink-secondary)] mt-0.5">Choose how Quill looks</p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => setTheme('light')}
            className={`flex items-center gap-3 p-4 rounded-2xl border text-left transition cursor-pointer ${
              theme === 'light'
                ? 'border-[var(--accent-primary)] bg-[var(--accent-soft)]/60'
                : 'border-[var(--border-hairline)] bg-[var(--bg-canvas)]'
            }`}
          >
            <Sun className="w-5 h-5 text-[var(--accent-ink)]" />
            <div>
              <div className="text-sm font-semibold">Light Mode</div>
              <div className="text-xs text-[var(--ink-muted)]">Warm off-white background</div>
            </div>
          </button>

          <button
            type="button"
            onClick={() => setTheme('dark')}
            className={`flex items-center gap-3 p-4 rounded-2xl border text-left transition cursor-pointer ${
              theme === 'dark'
                ? 'border-[var(--accent-primary)] bg-[var(--accent-soft)]/60'
                : 'border-[var(--border-hairline)] bg-[var(--bg-canvas)]'
            }`}
          >
            <Moon className="w-5 h-5 text-[var(--accent-ink)]" />
            <div>
              <div className="text-sm font-semibold">Dark Mode</div>
              <div className="text-xs text-[var(--ink-muted)]">Easy-on-the-eyes charcoal theme</div>
            </div>
          </button>
        </div>
      </section>

      {banner && (
        <div className="rounded-xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50 dark:bg-emerald-950/30 p-3.5 text-xs text-emerald-800 dark:text-emerald-200 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{banner}</span>
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/30 p-3.5 text-xs text-red-700 dark:text-red-300">
          {error}
        </div>
      )}

      <AdminGate
        title="Assistant Settings"
        description="Sign in to adjust matching strictness, spelling repair, languages, or password."
      >
        {settings && (
          <div className="space-y-6">
            <form onSubmit={handleSaveSettings} className="surface-card rounded-3xl p-6 space-y-5">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <h3 className="font-heading text-lg font-semibold">Assistant Behavior</h3>
                  <p className="text-xs text-[var(--ink-muted)]">Adjust how strictly answers are matched</p>
                </div>
                <button
                  type="submit"
                  disabled={saving}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white cursor-pointer"
                >
                  <Save className="w-3.5 h-3.5" />
                  <span>{saving ? 'Saving...' : 'Save'}</span>
                </button>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                    Assistant Name
                  </label>
                  <input
                    type="text"
                    value={settings.assistant_name}
                    onChange={(e) => setSettings({ ...settings, assistant_name: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                    Knowledge Base Title
                  </label>
                  <input
                    type="text"
                    value={settings.organization_name}
                    onChange={(e) => setSettings({ ...settings, organization_name: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  />
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium text-[var(--ink-secondary)]">Match Strictness</span>
                  <span className="font-mono-code font-semibold text-[var(--accent-ink)]">
                    {Math.round(settings.similarity_threshold * 100)}%
                  </span>
                </div>
                <input
                  type="range"
                  min="0.50"
                  max="0.95"
                  step="0.01"
                  value={settings.similarity_threshold}
                  onChange={(e) =>
                    setSettings({ ...settings, similarity_threshold: parseFloat(e.target.value) })
                  }
                  className="w-full accent-[var(--accent-primary)]"
                />
                <p className="text-[11px] text-[var(--ink-muted)]">
                  Recommended: 80%. Higher means stricter matches; lower matches more questions.
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 text-xs pt-1">
                <div className="flex items-center justify-between gap-2 p-3 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)]">
                  <span>Top matches</span>
                  <select
                    value={settings.top_k_results}
                    onChange={(e) => setSettings({ ...settings, top_k_results: Number(e.target.value) })}
                    className="bg-transparent font-semibold focus:outline-none"
                  >
                    {[3, 5, 8, 10].map((k) => (
                      <option key={k} value={k}>
                        {k}
                      </option>
                    ))}
                  </select>
                </div>
                <label className="flex items-center gap-2 p-3 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] cursor-pointer">
                  <input
                    type="checkbox"
                    checked={settings.enable_spellcheck}
                    onChange={(e) => setSettings({ ...settings, enable_spellcheck: e.target.checked })}
                    className="accent-[var(--accent-primary)]"
                  />
                  <span>Fix spelling</span>
                </label>
                <label className="flex items-center gap-2 p-3 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] cursor-pointer">
                  <input
                    type="checkbox"
                    checked={settings.enable_abbreviations}
                    onChange={(e) => setSettings({ ...settings, enable_abbreviations: e.target.checked })}
                    className="accent-[var(--accent-primary)]"
                  />
                  <span>Expand shortcuts</span>
                </label>
                <label className="flex items-center gap-2 p-3 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] cursor-pointer">
                  <input
                    type="checkbox"
                    checked={settings.enable_multilingual}
                    onChange={(e) => setSettings({ ...settings, enable_multilingual: e.target.checked })}
                    className="accent-[var(--accent-primary)]"
                  />
                  <span>Hindi &amp; Gujarati</span>
                </label>
              </div>
            </form>

            <section className="surface-card rounded-3xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <h3 className="font-heading text-base font-semibold">Search Index</h3>
                <p className="text-xs text-[var(--ink-secondary)]">
                  {indexStats.total_faqs ?? 0} FAQs indexed locally and cached for instant search
                </p>
              </div>
              <button
                type="button"
                onClick={handleRebuild}
                disabled={rebuilding}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-medium border border-[var(--border-strong)] hover:bg-[var(--bg-muted)] cursor-pointer shrink-0"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${rebuilding ? 'animate-spin' : ''}`} />
                <span>{rebuilding ? 'Refreshing...' : 'Refresh Search Index'}</span>
              </button>
            </section>

            <section className="surface-card rounded-3xl p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-[var(--accent-primary)]" />
                  <h3 className="font-heading text-base font-semibold">Account ({username})</h3>
                </div>
                <button
                  type="button"
                  onClick={logout}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium border border-[var(--border-hairline)] hover:text-red-600 cursor-pointer"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span>Sign Out</span>
                </button>
              </div>

              <form onSubmit={handlePasswordChange} className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
                <div>
                  <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                    Current Password
                  </label>
                  <input
                    type="password"
                    required
                    value={currentPw}
                    onChange={(e) => setCurrentPw(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                    New Password
                  </label>
                  <input
                    type="password"
                    required
                    minLength={8}
                    value={newPw}
                    onChange={(e) => setNewPw(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  />
                </div>
                <button
                  type="submit"
                  disabled={changingPw}
                  className="inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-xl text-sm font-medium border border-[var(--border-strong)] hover:bg-[var(--bg-muted)] cursor-pointer"
                >
                  <KeyRound className="w-4 h-4" />
                  <span>{changingPw ? 'Saving...' : 'Change Password'}</span>
                </button>
              </form>
            </section>
          </div>
        )}
      </AdminGate>
    </div>
  );
};
