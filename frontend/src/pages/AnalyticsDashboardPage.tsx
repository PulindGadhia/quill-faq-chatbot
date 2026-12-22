import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  AlertCircle,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Clock,
  MessageSquare,
  RefreshCw,
  Sparkles,
  ThumbsUp,
} from 'lucide-react';
import { AdminGate } from '../components/AdminGate';
import { api } from '../lib/api';
import type { AnalyticsData } from '../types';

const AnalyticsContent: React.FC = () => {
  const [days, setDays] = useState<number>(30);
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [hoveredDay, setHoveredDay] = useState<number | null>(null);

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.adminAnalytics(days);
      setAnalytics(res.analytics);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load insights.');
    } finally {
      setLoading(false);
    }
  }, [days]);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  const maxDailyTotal = analytics?.volume_over_time.reduce((m, d) => Math.max(m, d.total), 0) || 1;
  const maxCatCount = analytics?.popular_categories.reduce((m, c) => Math.max(m, c.count), 0) || 1;

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-7 space-y-6 animate-fade-slide">
      <div className="surface-card rounded-3xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="font-heading text-2xl font-semibold">Usage Insights</h2>
          <p className="text-xs text-[var(--ink-secondary)] mt-1">
            Real numbers measured directly from your live chats.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {[
            [7, '7 Days'],
            [30, '30 Days'],
            [90, '90 Days'],
            [0, 'All Time'],
          ].map(([d, label]) => (
            <button
              key={String(d)}
              type="button"
              onClick={() => setDays(Number(d))}
              className={`text-xs px-3 py-1.5 rounded-full border transition cursor-pointer ${
                days === Number(d)
                  ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                  : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--ink-secondary)]'
              }`}
            >
              {label}
            </button>
          ))}
          <button
            type="button"
            onClick={loadAnalytics}
            className="p-2 rounded-xl border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] cursor-pointer"
            title="Refresh"
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/30 p-4 text-xs text-red-700 dark:text-red-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3, 4, 5, 6].map((k) => (
            <div key={k} className="h-28 rounded-2xl surface-card animate-pulse" />
          ))}
        </div>
      ) : !analytics || analytics.total_questions === 0 ? (
        <div className="surface-card rounded-3xl p-12 text-center space-y-4 animate-pop-in">
          <BarChart3 className="w-10 h-10 text-[var(--accent-primary)] mx-auto" />
          <div className="space-y-1.5 max-w-md mx-auto">
            <h3 className="font-heading text-lg font-semibold">No questions asked yet</h3>
            <p className="text-sm text-[var(--ink-secondary)]">
              Once people start chatting with Quill, real usage charts, speed metrics, and top topics will appear
              here automatically.
            </p>
          </div>
          <Link
            to="/chat"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white transition"
          >
            <MessageSquare className="w-4 h-4" />
            <span>Open Chat</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <div className="surface-card rounded-2xl p-5 card-interactive">
              <div className="flex items-center justify-between text-xs text-[var(--ink-muted)] mb-2">
                <span>Questions Asked</span>
                <MessageSquare className="w-4 h-4 text-[var(--accent-primary)]" />
              </div>
              <div className="font-heading text-3xl font-bold">{analytics.total_questions}</div>
              <div className="text-xs text-[var(--ink-secondary)] mt-1">
                {analytics.match_rate ?? 0}% answered
              </div>
            </div>

            <div className="surface-card rounded-2xl p-5 card-interactive">
              <div className="flex items-center justify-between text-xs text-[var(--ink-muted)] mb-2">
                <span>Answered</span>
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              </div>
              <div className="font-heading text-3xl font-bold">{analytics.matched_questions}</div>
              <div className="text-xs text-[var(--ink-secondary)] mt-1">Matched an FAQ</div>
            </div>

            <div className="surface-card rounded-2xl p-5 card-interactive">
              <div className="flex items-center justify-between text-xs text-[var(--ink-muted)] mb-2">
                <span>Not Found</span>
                <AlertCircle className="w-4 h-4 text-amber-600" />
              </div>
              <div className="font-heading text-3xl font-bold">{analytics.unanswered_questions}</div>
              <div className="text-xs text-[var(--ink-secondary)] mt-1">
                {analytics.open_knowledge_gaps} waiting for review
              </div>
            </div>

            <div className="surface-card rounded-2xl p-5 card-interactive">
              <div className="flex items-center justify-between text-xs text-[var(--ink-muted)] mb-2">
                <span>Average Match Score</span>
                <Sparkles className="w-4 h-4 text-[var(--accent-primary)]" />
              </div>
              <div className="font-heading text-3xl font-bold">
                {analytics.avg_semantic_score !== null ? `${Math.round(analytics.avg_semantic_score * 100)}%` : '—'}
              </div>
              <div className="text-xs text-[var(--ink-secondary)] mt-1">Mean wording closeness</div>
            </div>

            <div className="surface-card rounded-2xl p-5 card-interactive">
              <div className="flex items-center justify-between text-xs text-[var(--ink-muted)] mb-2">
                <span>Average Speed</span>
                <Clock className="w-4 h-4 text-sky-600" />
              </div>
              <div className="font-heading text-3xl font-bold">
                {analytics.avg_latency_ms !== null ? `${analytics.avg_latency_ms.toFixed(0)} ms` : '—'}
              </div>
              <div className="text-xs text-[var(--ink-secondary)] mt-1">Time to find an answer</div>
            </div>

            <div className="surface-card rounded-2xl p-5 card-interactive">
              <div className="flex items-center justify-between text-xs text-[var(--ink-muted)] mb-2">
                <span>Helpful Rating</span>
                <ThumbsUp className="w-4 h-4 text-[var(--accent-primary)]" />
              </div>
              <div className="font-heading text-3xl font-bold">
                {analytics.satisfaction_rate !== null ? `${analytics.satisfaction_rate}%` : 'No votes'}
              </div>
              <div className="text-xs text-[var(--ink-secondary)] mt-1">
                {analytics.thumbs_up} helpful • {analytics.thumbs_down} not helpful
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="surface-card rounded-2xl p-5 space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Activity className="w-4 h-4 text-[var(--accent-primary)]" />
                  <h3 className="font-heading font-semibold text-base">Questions Over Time</h3>
                </div>
                <div className="flex items-center gap-3 text-[11px] text-[var(--ink-muted)]">
                  <span className="inline-flex items-center gap-1">
                    <span className="w-2.5 h-2.5 rounded-sm bg-[#0F766E] dark:bg-[#14B8A6]" /> Answered
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <span className="w-2.5 h-2.5 rounded-sm bg-amber-500" /> Not Found
                  </span>
                </div>
              </div>

              {analytics.volume_over_time.length === 0 ? (
                <p className="text-xs text-[var(--ink-muted)] py-10 text-center">No activity in this range.</p>
              ) : (
                <div className="space-y-2">
                  <svg viewBox="0 0 520 180" className="w-full h-44 overflow-visible">
                    {[0, 0.5, 1].map((frac) => {
                      const y = 148 - frac * 124;
                      return (
                        <g key={frac}>
                          <line
                            x1="28"
                            y1={y}
                            x2="510"
                            y2={y}
                            stroke="currentColor"
                            className="text-[var(--border-hairline)]"
                            strokeDasharray="3 3"
                          />
                          <text x="0" y={y + 4} className="fill-[var(--ink-muted)] text-[10px]">
                            {Math.round(maxDailyTotal * frac)}
                          </text>
                        </g>
                      );
                    })}

                    {analytics.volume_over_time.map((d, idx) => {
                      const n = analytics.volume_over_time.length;
                      const slotW = 475 / Math.max(n, 1);
                      const barW = Math.min(34, Math.max(10, slotW * 0.55));
                      const x = 34 + idx * slotW + (slotW - barW) / 2;
                      const totalH = (d.total / maxDailyTotal) * 124;
                      const matchedH = (d.matched / maxDailyTotal) * 124;
                      const unansweredH = totalH - matchedH;

                      return (
                        <g
                          key={d.date}
                          onMouseEnter={() => setHoveredDay(idx)}
                          onMouseLeave={() => setHoveredDay(null)}
                          className="cursor-pointer"
                        >
                          <rect
                            x={x}
                            y={148 - matchedH}
                            width={barW}
                            height={Math.max(matchedH, d.matched > 0 ? 3 : 0)}
                            rx="4"
                            className="fill-[#0F766E] dark:fill-[#14B8A6] transition-opacity"
                            opacity={hoveredDay === null || hoveredDay === idx ? 1 : 0.45}
                          />
                          {d.unanswered > 0 && (
                            <rect
                              x={x}
                              y={148 - totalH}
                              width={barW}
                              height={Math.max(unansweredH, 3)}
                              rx="4"
                              className="fill-amber-500 transition-opacity"
                              opacity={hoveredDay === null || hoveredDay === idx ? 1 : 0.45}
                            />
                          )}
                          <text x={x + barW / 2} y="168" textAnchor="middle" className="fill-[var(--ink-muted)] text-[9px]">
                            {d.date.slice(5)}
                          </text>
                        </g>
                      );
                    })}
                  </svg>

                  {hoveredDay !== null && analytics.volume_over_time[hoveredDay] && (
                    <div className="text-xs px-3 py-1.5 rounded-lg bg-[var(--bg-muted)] flex flex-wrap justify-between gap-2">
                      <span className="font-medium">{analytics.volume_over_time[hoveredDay].date}</span>
                      <span>
                        Total: <strong>{analytics.volume_over_time[hoveredDay].total}</strong> • Answered:{' '}
                        <strong>{analytics.volume_over_time[hoveredDay].matched}</strong> • Not found:{' '}
                        <strong>{analytics.volume_over_time[hoveredDay].unanswered}</strong>
                      </span>
                    </div>
                  )}
                </div>
              )}
            </div>

            <div className="surface-card rounded-2xl p-5 space-y-4">
              <h3 className="font-heading font-semibold text-base">Popular Topics</h3>
              {analytics.popular_categories.length === 0 ? (
                <p className="text-xs text-[var(--ink-muted)] py-10 text-center">No topic counts yet.</p>
              ) : (
                <div className="space-y-3">
                  {analytics.popular_categories.map((cat) => (
                    <div key={cat.category} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium text-[var(--ink-primary)]">{cat.category}</span>
                        <span className="text-[var(--ink-muted)]">{cat.count} questions</span>
                      </div>
                      <div className="h-2 rounded-full bg-[var(--bg-muted)] overflow-hidden">
                        <div
                          className="h-full rounded-full bg-[var(--accent-primary)] transition-all duration-500"
                          style={{ width: `${Math.max(6, (cat.count / maxCatCount) * 100)}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="surface-card rounded-2xl p-5 space-y-4">
            <h3 className="font-heading font-semibold text-base">Most Asked Questions</h3>
            {analytics.top_faqs.length === 0 ? (
              <p className="text-xs text-[var(--ink-muted)]">No questions recorded in this period.</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-[var(--border-hairline)] text-[var(--ink-muted)]">
                      <th className="py-2 pr-3 font-medium">Question</th>
                      <th className="py-2 pr-3 font-medium">Topic</th>
                      <th className="py-2 pr-3 font-medium text-right">Asked</th>
                      <th className="py-2 font-medium text-right">Avg Match</th>
                    </tr>
                  </thead>
                  <tbody>
                    {analytics.top_faqs.map((row) => (
                      <tr key={row.faq_id} className="border-b border-[var(--border-hairline)]/60 last:border-0">
                        <td className="py-2.5 pr-3 font-medium text-[var(--ink-primary)]">{row.question}</td>
                        <td className="py-2.5 pr-3 text-[var(--ink-secondary)]">{row.category}</td>
                        <td className="py-2.5 pr-3 text-right">{row.count}</td>
                        <td className="py-2.5 text-right">{Math.round(row.avg_semantic_score * 100)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};

export const AnalyticsDashboardPage: React.FC = () => (
  <AdminGate
    title="Insights"
    description="Sign in to view real usage charts, popular topics, response speed, and user feedback."
  >
    <AnalyticsContent />
  </AdminGate>
);
