import React, { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  Layers,
  Plus,
  RefreshCw,
  Trash2,
  X,
  XCircle,
} from 'lucide-react';
import { AdminGate } from '../components/AdminGate';
import { api } from '../lib/api';
import type { Category, KnowledgeGapCluster, KnowledgeGapItem } from '../types';

const KnowledgeGapsContent: React.FC = () => {
  const [statusFilter, setStatusFilter] = useState<'open' | 'resolved' | 'dismissed' | 'all'>('open');
  const [clusterThreshold, setClusterThreshold] = useState<number>(0.83);
  const [clusters, setClusters] = useState<KnowledgeGapCluster[]>([]);
  const [items, setItems] = useState<KnowledgeGapItem[]>([]);
  const [counts, setCounts] = useState({ open: 0, resolved: 0, dismissed: 0 });
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [banner, setBanner] = useState<string | null>(null);

  const [convertingCluster, setConvertingCluster] = useState<KnowledgeGapCluster | null>(null);
  const [faqCategory, setFaqCategory] = useState('Academics');
  const [faqQuestion, setFaqQuestion] = useState('');
  const [faqAnswer, setFaqAnswer] = useState('');
  const [faqKeywords, setFaqKeywords] = useState('');
  const [faqVariations, setFaqVariations] = useState<string[]>([]);
  const [savingFaq, setSavingFaq] = useState(false);

  const loadGaps = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [gapsRes, catRes] = await Promise.all([
        api.adminListGaps(statusFilter, clusterThreshold),
        api.explorerOverview(),
      ]);
      setClusters(gapsRes.clusters);
      setItems(gapsRes.items);
      setCounts(gapsRes.counts);
      setCategories(catRes.categories);
      if (catRes.categories.length > 0) {
        setFaqCategory((prev) => (catRes.categories.some((c) => c.name === prev) ? prev : catRes.categories[0].name));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load missing topics.');
    } finally {
      setLoading(false);
    }
  }, [statusFilter, clusterThreshold]);

  useEffect(() => {
    loadGaps();
  }, [loadGaps]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setConvertingCluster(null);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const openConvertModal = (cluster: KnowledgeGapCluster) => {
    setConvertingCluster(cluster);
    setFaqQuestion(cluster.representative_question);
    const otherVars = cluster.items
      .map((i) => i.question)
      .filter((q) => q.toLowerCase() !== cluster.representative_question.toLowerCase());
    setFaqVariations(Array.from(new Set(otherVars)));
    setFaqAnswer('');
    setFaqKeywords('');
  };

  const handleConvertSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!convertingCluster) return;
    setSavingFaq(true);
    setError(null);
    try {
      const res = await api.adminConvertGaps({
        gap_ids: convertingCluster.items.map((i) => i.id),
        category: faqCategory,
        question: faqQuestion.trim(),
        answer: faqAnswer.trim(),
        keywords: faqKeywords
          .split(',')
          .map((k) => k.trim())
          .filter(Boolean),
        variations: faqVariations.filter((v) => v.trim().length > 0),
      });
      setBanner(`Added new FAQ and updated search (${res.resolved_count} topic(s) resolved).`);
      setConvertingCluster(null);
      await loadGaps();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not create FAQ.');
    } finally {
      setSavingFaq(false);
    }
  };

  const handleDismiss = async (gapIds: string[]) => {
    try {
      await api.adminDismissGaps(gapIds);
      setBanner(`Dismissed ${gapIds.length} item(s).`);
      await loadGaps();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not dismiss item.');
    }
  };

  const handleDelete = async (gapId: string) => {
    try {
      await api.adminDeleteGap(gapId);
      await loadGaps();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not delete item.');
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-7 space-y-6 animate-fade-slide">
      <div className="surface-card rounded-3xl p-6 space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h2 className="font-heading text-2xl font-semibold">Missing Topics</h2>
            <p className="text-sm text-[var(--ink-secondary)] mt-1">
              Questions the chatbot couldn&apos;t answer yet. Similar questions are grouped so you can turn them into a
              new FAQ.
            </p>
          </div>
          <button
            type="button"
            onClick={loadGaps}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-medium border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] transition cursor-pointer self-start"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
        </div>

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-3 border-t border-[var(--border-hairline)]">
          <div className="flex flex-wrap gap-2">
            {(
              [
                ['open', `Open (${counts.open})`],
                ['resolved', `Added (${counts.resolved})`],
                ['dismissed', `Dismissed (${counts.dismissed})`],
                ['all', 'All'],
              ] as const
            ).map(([key, label]) => (
              <button
                key={key}
                type="button"
                onClick={() => setStatusFilter(key)}
                className={`text-xs px-3 py-1.5 rounded-full border transition cursor-pointer ${
                  statusFilter === key
                    ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                    : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--ink-secondary)]'
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-3 text-xs">
            <span className="text-[var(--ink-secondary)]">Grouping strictness:</span>
            <input
              type="range"
              min="0.72"
              max="0.94"
              step="0.01"
              value={clusterThreshold}
              onChange={(e) => setClusterThreshold(parseFloat(e.target.value))}
              className="accent-[var(--accent-primary)]"
            />
            <span className="font-mono-code font-medium w-10">{clusterThreshold.toFixed(2)}</span>
          </div>
        </div>
      </div>

      {banner && (
        <div className="rounded-xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50 dark:bg-emerald-950/30 p-3.5 text-xs text-emerald-800 dark:text-emerald-200 flex items-center justify-between">
          <span className="inline-flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            {banner}
          </span>
          <button type="button" onClick={() => setBanner(null)} className="cursor-pointer">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/30 p-3.5 text-xs text-red-700 dark:text-red-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[1, 2].map((k) => (
            <div key={k} className="h-28 rounded-2xl surface-card animate-pulse" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="surface-card rounded-3xl p-12 text-center space-y-2.5 animate-pop-in">
          <AlertCircle className="w-8 h-8 text-[var(--ink-muted)] mx-auto" />
          <h3 className="font-heading font-semibold text-base">Nothing missing right now</h3>
          <p className="text-xs text-[var(--ink-muted)] max-w-md mx-auto">
            Whenever a user asks something that isn&apos;t in your FAQs yet, it will appear here so you can add an
            official answer.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {clusters.map((cluster) => (
            <div key={cluster.cluster_id} className="surface-card rounded-2xl p-5 space-y-4">
              <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-0.5 rounded-full bg-[var(--accent-soft)] text-[var(--accent-ink)]">
                      <Layers className="w-3.5 h-3.5" />
                      Asked {cluster.count} {cluster.count === 1 ? 'time' : 'times'}
                    </span>
                    <span className="text-[11px] text-[var(--ink-muted)]">
                      Closest score: {Math.round(cluster.avg_best_score * 100)}%
                    </span>
                  </div>
                  <h3 className="font-heading font-semibold text-base text-[var(--ink-primary)]">
                    {cluster.representative_question}
                  </h3>
                </div>

                {statusFilter !== 'resolved' && (
                  <div className="flex flex-wrap gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => openConvertModal(cluster)}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white transition cursor-pointer"
                    >
                      <Plus className="w-3.5 h-3.5" />
                      <span>Create FAQ</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDismiss(cluster.items.map((i) => i.id))}
                      className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-medium border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] text-[var(--ink-secondary)] transition cursor-pointer"
                    >
                      <XCircle className="w-3.5 h-3.5" />
                      <span>Dismiss</span>
                    </button>
                  </div>
                )}
              </div>

              <div className="space-y-2 border-t border-[var(--border-hairline)] pt-3">
                {cluster.items.map((item) => (
                  <div
                    key={item.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl px-3.5 py-2.5 bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-xs"
                  >
                    <div className="space-y-0.5 min-w-0">
                      <p className="text-[var(--ink-primary)] font-medium">{item.question}</p>
                      <div className="text-[11px] text-[var(--ink-muted)]">
                        {item.best_candidate_question && (
                          <span>Closest existing FAQ: {item.best_candidate_question}</span>
                        )}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleDelete(item.id)}
                      className="p-1.5 rounded-lg text-[var(--ink-muted)] hover:text-red-600 hover:bg-[var(--bg-muted)] transition cursor-pointer self-end sm:self-center"
                      title="Delete"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {convertingCluster && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="surface-card rounded-3xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 space-y-5 animate-pop-in">
            <div className="flex items-center justify-between">
              <h3 className="font-heading text-lg font-semibold">Turn Question into FAQ</h3>
              <button
                type="button"
                onClick={() => setConvertingCluster(null)}
                className="p-1.5 rounded-lg hover:bg-[var(--bg-muted)] cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleConvertSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Topic</label>
                <select
                  value={faqCategory}
                  onChange={(e) => setFaqCategory(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                >
                  {categories.map((c) => (
                    <option key={c.name} value={c.name}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Question</label>
                <input
                  type="text"
                  required
                  value={faqQuestion}
                  onChange={(e) => setFaqQuestion(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Answer</label>
                <textarea
                  rows={5}
                  required
                  value={faqAnswer}
                  onChange={(e) => setFaqAnswer(e.target.value)}
                  placeholder="Write a clear answer..."
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                  Keywords (comma separated)
                </label>
                <input
                  type="text"
                  value={faqKeywords}
                  onChange={(e) => setFaqKeywords(e.target.value)}
                  placeholder="drone, permission, campus"
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                  Other ways people asked (one per line)
                </label>
                <textarea
                  rows={3}
                  value={faqVariations.join('\n')}
                  onChange={(e) => setFaqVariations(e.target.value.split('\n'))}
                  className="w-full px-3.5 py-2 rounded-xl text-xs bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                />
              </div>

              <div className="flex justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  onClick={() => setConvertingCluster(null)}
                  className="px-4 py-2 rounded-xl text-sm border border-[var(--border-hairline)] cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={savingFaq}
                  className="px-4 py-2 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white disabled:opacity-60 cursor-pointer"
                >
                  {savingFaq ? 'Saving...' : 'Save FAQ'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export const KnowledgeGapsPage: React.FC = () => (
  <AdminGate
    title="Missing Topics"
    description="Sign in to view questions the bot couldn't answer yet and turn them into FAQs."
  >
    <KnowledgeGapsContent />
  </AdminGate>
);
