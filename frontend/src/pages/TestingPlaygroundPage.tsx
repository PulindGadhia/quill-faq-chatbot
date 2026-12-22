import React, { useCallback, useEffect, useState } from 'react';
import {
  CheckCircle2,
  Clock,
  FlaskConical,
  Play,
  Plus,
  Search,
  Trash2,
  XCircle,
} from 'lucide-react';
import { AdminGate } from '../components/AdminGate';
import { api } from '../lib/api';
import type { EvalCase, EvalRunResponse, PlaygroundCandidate, PlaygroundCompareResponse } from '../types';

const PlaygroundContent: React.FC = () => {
  const [query, setQuery] = useState('hw much attn req for sem exams');
  const [threshold, setThreshold] = useState(0.80);
  const [topK, setTopK] = useState(5);
  const [enableSpellcheck, setEnableSpellcheck] = useState(true);
  const [enableAbbreviations, setEnableAbbreviations] = useState(true);

  const [comparing, setComparing] = useState(false);
  const [compareResult, setCompareResult] = useState<PlaygroundCompareResponse | null>(null);

  const [evalCases, setEvalCases] = useState<EvalCase[]>([]);
  const [evalFilter, setEvalFilter] = useState<'all' | 'passed' | 'failed'>('all');
  const [runningEval, setRunningEval] = useState(false);
  const [evalResult, setEvalResult] = useState<EvalRunResponse | null>(null);

  const [newCaseQuery, setNewCaseQuery] = useState('');
  const [newCaseExpectedId, setNewCaseExpectedId] = useState('');
  const [newCaseShouldMatch, setNewCaseShouldMatch] = useState(true);

  const [error, setError] = useState<string | null>(null);

  const loadEvalCases = useCallback(async () => {
    try {
      const res = await api.playgroundListEvalCases();
      setEvalCases(res.cases);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load test cases.');
    }
  }, []);

  const runCompare = useCallback(
    async (q = query, thresh = threshold) => {
      if (!q.trim()) return;
      setComparing(true);
      setError(null);
      try {
        const res = await api.playgroundCompare({
          query: q.trim(),
          threshold: thresh,
          top_k: topK,
          enable_spellcheck: enableSpellcheck,
          enable_abbreviations: enableAbbreviations,
        });
        setCompareResult(res);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Comparison failed.');
      } finally {
        setComparing(false);
      }
    },
    [query, threshold, topK, enableSpellcheck, enableAbbreviations],
  );

  useEffect(() => {
    loadEvalCases();
    runCompare('hw much attn req for sem exams', 0.80);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleRunEvaluation = async () => {
    setRunningEval(true);
    setError(null);
    try {
      const res = await api.playgroundEvaluate(threshold);
      setEvalResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Test run failed.');
    } finally {
      setRunningEval(false);
    }
  };

  const handleAddEvalCase = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newCaseQuery.trim()) return;
    try {
      await api.playgroundAddEvalCase({
        query: newCaseQuery.trim(),
        expected_faq_id: newCaseShouldMatch ? newCaseExpectedId.trim() || null : null,
        should_match: newCaseShouldMatch,
      });
      setNewCaseQuery('');
      setNewCaseExpectedId('');
      await loadEvalCases();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not add test case.');
    }
  };

  const handleDeleteEvalCase = async (id: string) => {
    try {
      await api.playgroundDeleteEvalCase(id);
      await loadEvalCases();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not delete test case.');
    }
  };

  const renderRankColumn = (
    title: string,
    subtitle: string,
    items: PlaygroundCandidate[],
    primaryField: 'hybrid_score' | 'semantic_score' | 'keyword_score',
  ) => (
    <div className="surface-card rounded-2xl p-4 space-y-3">
      <div className="border-b border-[var(--border-hairline)] pb-2.5">
        <h4 className="font-heading font-semibold text-sm">{title}</h4>
        <p className="text-[11px] text-[var(--ink-muted)]">{subtitle}</p>
      </div>
      <div className="space-y-2.5">
        {items.map((item, idx) => {
          const val = item[primaryField];
          return (
            <div
              key={`${title}-${item.faq_id}`}
              className="rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-3 space-y-1"
            >
              <div className="flex items-center justify-between gap-2 text-[11px]">
                <span className="font-medium text-[var(--accent-ink)]">
                  #{idx + 1} • {item.category}
                </span>
                <span className="font-semibold text-[var(--ink-primary)]">{Math.round(val * 100)}%</span>
              </div>
              <p className="text-xs font-medium text-[var(--ink-primary)] line-clamp-2">{item.question}</p>
              <div className="text-[10px] text-[var(--ink-muted)]">
                Meaning: {Math.round(item.semantic_score * 100)}% • Words: {Math.round(item.keyword_score * 100)}%
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  const visibleEvalRows =
    evalResult?.results.filter((r) => {
      if (evalFilter === 'passed') return r.passed;
      if (evalFilter === 'failed') return !r.passed;
      return true;
    }) || [];

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-7 space-y-8 animate-fade-slide">
      <section className="surface-card rounded-3xl p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h2 className="font-heading text-2xl font-semibold">Test Lab</h2>
            <p className="text-xs text-[var(--ink-secondary)] mt-0.5">
              Compare how meaning search and keyword search rank answers
            </p>
          </div>

          <div className="flex flex-wrap gap-1.5 text-xs">
            {[
              ['Typo + Shortcut', 'hw much attn req for sem exams'],
              ['Broad', 'fees'],
              ['Hindi', 'हॉस्टल में वाईफाई कैसे कनेक्ट करें?'],
              ['Off-topic', 'How do I reset my Instagram password?'],
            ].map(([label, sample]) => (
              <button
                key={label}
                type="button"
                onClick={() => {
                  setQuery(sample);
                  runCompare(sample, threshold);
                }}
                className="px-3 py-1 rounded-full border border-[var(--border-hairline)] bg-[var(--bg-canvas)] hover:border-[var(--accent-primary)] cursor-pointer"
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            runCompare();
          }}
          className="space-y-4"
        >
          <div className="flex flex-col sm:flex-row gap-2.5">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-[var(--ink-muted)] absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Type a question to test..."
                className="w-full pl-10 pr-4 py-2.5 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)] focus:outline-none focus:border-[var(--accent-primary)]"
              />
            </div>
            <button
              type="submit"
              disabled={comparing}
              className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white cursor-pointer disabled:opacity-60"
            >
              <FlaskConical className="w-4 h-4" />
              <span>{comparing ? 'Testing...' : 'Test'}</span>
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-5 gap-3 pt-1 text-xs">
            <div className="md:col-span-2 flex items-center gap-3 rounded-xl px-3.5 py-2.5 bg-[var(--bg-canvas)] border border-[var(--border-hairline)]">
              <span className="text-[var(--ink-secondary)] shrink-0">Strictness:</span>
              <input
                type="range"
                min="0.50"
                max="0.95"
                step="0.01"
                value={threshold}
                onChange={(e) => setThreshold(parseFloat(e.target.value))}
                className="flex-1 accent-[var(--accent-primary)]"
              />
              <span className="font-semibold w-10 text-right">{Math.round(threshold * 100)}%</span>
            </div>

            <div className="flex items-center justify-between gap-2 rounded-xl px-3.5 py-2.5 bg-[var(--bg-canvas)] border border-[var(--border-hairline)]">
              <span className="text-[var(--ink-secondary)]">Results:</span>
              <select
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
                className="bg-transparent font-semibold focus:outline-none"
              >
                {[3, 5, 8, 10].map((k) => (
                  <option key={k} value={k}>
                    {k}
                  </option>
                ))}
              </select>
            </div>

            <label className="flex items-center gap-2 rounded-xl px-3.5 py-2.5 bg-[var(--bg-canvas)] border border-[var(--border-hairline)] cursor-pointer">
              <input
                type="checkbox"
                checked={enableSpellcheck}
                onChange={(e) => setEnableSpellcheck(e.target.checked)}
                className="accent-[var(--accent-primary)]"
              />
              <span>Fix spelling</span>
            </label>

            <label className="flex items-center gap-2 rounded-xl px-3.5 py-2.5 bg-[var(--bg-canvas)] border border-[var(--border-hairline)] cursor-pointer">
              <input
                type="checkbox"
                checked={enableAbbreviations}
                onChange={(e) => setEnableAbbreviations(e.target.checked)}
                className="accent-[var(--accent-primary)]"
              />
              <span>Expand shortcuts</span>
            </label>
          </div>
        </form>

        {error && (
          <div className="rounded-xl border border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/30 p-3.5 text-xs text-red-700 dark:text-red-300">
            {error}
          </div>
        )}

        {compareResult && (
          <div className="space-y-4 pt-2 animate-fade-slide">
            <div className="rounded-2xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-4 space-y-2 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  {compareResult.matched ? (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 font-medium">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      Matched
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-100 dark:bg-amber-950/60 text-amber-800 dark:text-amber-200 font-medium">
                      <XCircle className="w-3.5 h-3.5" />
                      Below cutoff ({Math.round(compareResult.threshold_applied * 100)}%)
                    </span>
                  )}
                  <span className="px-2.5 py-0.5 rounded-full bg-[var(--bg-muted)]">
                    Language: {compareResult.nlp_trace.language_name}
                  </span>
                  {compareResult.ambiguous && (
                    <span className="px-2.5 py-0.5 rounded-full bg-sky-100 dark:bg-sky-950/50 text-sky-800 dark:text-sky-200">
                      Broad question (multiple close FAQs)
                    </span>
                  )}
                </div>
                <span className="inline-flex items-center gap-1 font-medium">
                  <Clock className="w-3.5 h-3.5 text-[var(--accent-primary)]" />
                  {compareResult.latency_ms.toFixed(1)} ms
                </span>
              </div>

              {(compareResult.nlp_trace.typo_corrections.length > 0 ||
                compareResult.nlp_trace.expanded_abbreviations.length > 0) && (
                <div className="text-[11px] text-[var(--ink-secondary)] pt-1 flex flex-wrap gap-4">
                  {compareResult.nlp_trace.typo_corrections.length > 0 && (
                    <span>
                      <strong>Spelling fixed:</strong>{' '}
                      {compareResult.nlp_trace.typo_corrections.map((c) => `${c.from} → ${c.to}`).join(', ')}
                    </span>
                  )}
                  {compareResult.nlp_trace.expanded_abbreviations.length > 0 && (
                    <span>
                      <strong>Shortcuts:</strong>{' '}
                      {compareResult.nlp_trace.expanded_abbreviations.map((a) => `${a.abbr} → ${a.expanded}`).join(', ')}
                    </span>
                  )}
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
              {renderRankColumn(
                'Smart Combined',
                'Used by default in chat',
                compareResult.candidates,
                'hybrid_score',
              )}
              {renderRankColumn(
                'Meaning Only',
                'Matches ideas even with different words',
                compareResult.semantic_top,
                'semantic_score',
              )}
              {renderRankColumn(
                'Keywords Only',
                'Matches exact words & stems',
                compareResult.keyword_top,
                'keyword_score',
              )}
            </div>
          </div>
        )}
      </section>

      {/* Automated Accuracy Suite */}
      <section className="surface-card rounded-3xl p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h3 className="font-heading text-xl font-semibold">Accuracy Check ({evalCases.length} Test Cases)</h3>
            <p className="text-xs text-[var(--ink-secondary)] mt-0.5">
              Tests paraphrases, typos, Hindi, Gujarati, and unrelated questions at {Math.round(threshold * 100)}%
              strictness.
            </p>
          </div>

          <button
            type="button"
            onClick={handleRunEvaluation}
            disabled={runningEval}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white cursor-pointer disabled:opacity-60 self-start"
          >
            <Play className="w-4 h-4" />
            <span>{runningEval ? 'Running...' : 'Run Accuracy Check'}</span>
          </button>
        </div>

        {evalResult && (
          <div className="space-y-4 animate-fade-slide">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-3.5">
                <div className="text-[11px] text-[var(--ink-muted)]">Accuracy</div>
                <div className="font-heading text-2xl font-bold text-[var(--accent-ink)]">
                  {evalResult.accuracy.toFixed(1)}%
                </div>
              </div>
              <div className="rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-3.5">
                <div className="text-[11px] text-[var(--ink-muted)]">Passed</div>
                <div className="font-heading text-2xl font-bold">
                  {evalResult.passed_cases} / {evalResult.total_cases}
                </div>
              </div>
              <div className="rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-3.5">
                <div className="text-[11px] text-[var(--ink-muted)]">Failed</div>
                <div
                  className={`font-heading text-2xl font-bold ${
                    evalResult.failed_cases > 0 ? 'text-red-600' : 'text-emerald-600'
                  }`}
                >
                  {evalResult.failed_cases}
                </div>
              </div>
              <div className="rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-3.5">
                <div className="text-[11px] text-[var(--ink-muted)]">Avg Speed</div>
                <div className="font-heading text-2xl font-bold">{evalResult.avg_latency_ms.toFixed(1)} ms</div>
              </div>
            </div>

            <div className="flex gap-2">
              {(['all', 'passed', 'failed'] as const).map((f) => (
                <button
                  key={f}
                  type="button"
                  onClick={() => setEvalFilter(f)}
                  className={`text-xs px-3 py-1 rounded-full border capitalize cursor-pointer ${
                    evalFilter === f
                      ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                      : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--ink-secondary)]'
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-[var(--border-hairline)] text-[var(--ink-muted)]">
                    <th className="py-2 pr-3">Result</th>
                    <th className="py-2 pr-3">Question</th>
                    <th className="py-2 pr-3">Expected FAQ</th>
                    <th className="py-2 pr-3">Bot Found</th>
                    <th className="py-2 pr-3 text-right">Match</th>
                    <th className="py-2 text-right">Speed</th>
                  </tr>
                </thead>
                <tbody>
                  {visibleEvalRows.map((row) => (
                    <tr key={row.id} className="border-b border-[var(--border-hairline)]/60">
                      <td className="py-2.5 pr-3">
                        {row.passed ? (
                          <span className="inline-flex items-center gap-1 text-emerald-700 dark:text-emerald-300 font-medium">
                            <CheckCircle2 className="w-3.5 h-3.5" /> Pass
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-red-600 dark:text-red-400 font-medium">
                            <XCircle className="w-3.5 h-3.5" /> Fail
                          </span>
                        )}
                      </td>
                      <td className="py-2.5 pr-3 font-medium max-w-xs">{row.query}</td>
                      <td className="py-2.5 pr-3 font-mono-code">
                        {row.should_match ? row.expected_faq_id : 'None (off-topic)'}
                      </td>
                      <td className="py-2.5 pr-3 font-mono-code">
                        {row.actual_matched ? row.actual_faq_id : 'None'}
                      </td>
                      <td className="py-2.5 pr-3 text-right">{Math.round(row.hybrid_score * 100)}%</td>
                      <td className="py-2.5 text-right">{row.latency_ms.toFixed(1)} ms</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        <div className="pt-4 border-t border-[var(--border-hairline)] space-y-3">
          <div className="text-xs font-medium text-[var(--ink-secondary)]">Add a custom test case</div>
          <form onSubmit={handleAddEvalCase} className="grid grid-cols-1 sm:grid-cols-12 gap-2.5 text-xs">
            <input
              type="text"
              value={newCaseQuery}
              onChange={(e) => setNewCaseQuery(e.target.value)}
              placeholder="Question..."
              className="sm:col-span-6 px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
            />
            <input
              type="text"
              value={newCaseExpectedId}
              disabled={!newCaseShouldMatch}
              onChange={(e) => setNewCaseExpectedId(e.target.value)}
              placeholder="Expected FAQ ID (e.g. aca-01)"
              className="sm:col-span-3 px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] disabled:opacity-50"
            />
            <label className="sm:col-span-2 flex items-center gap-1.5 px-2">
              <input
                type="checkbox"
                checked={newCaseShouldMatch}
                onChange={(e) => setNewCaseShouldMatch(e.target.checked)}
                className="accent-[var(--accent-primary)]"
              />
              <span>Should match</span>
            </label>
            <button
              type="submit"
              className="sm:col-span-1 inline-flex items-center justify-center p-2 rounded-xl bg-[var(--accent-primary)] text-white cursor-pointer"
              title="Add test case"
            >
              <Plus className="w-4 h-4" />
            </button>
          </form>

          <div className="flex flex-wrap gap-2 pt-1">
            {evalCases.map((c) => (
              <span
                key={c.id}
                className="inline-flex items-center gap-1.5 text-[11px] px-2.5 py-1 rounded-lg bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
              >
                <span className="font-mono-code text-[var(--accent-ink)]">
                  {c.should_match ? c.expected_faq_id : 'Off-topic'}
                </span>
                <span className="truncate max-w-[180px]">{c.query}</span>
                <button
                  type="button"
                  onClick={() => handleDeleteEvalCase(c.id)}
                  className="text-[var(--ink-muted)] hover:text-red-600 cursor-pointer"
                  title="Remove"
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              </span>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};

export const TestingPlaygroundPage: React.FC = () => (
  <AdminGate
    title="Test Lab"
    description="Sign in to compare search modes, adjust strictness, and run the accuracy check."
  >
    <PlaygroundContent />
  </AdminGate>
);
