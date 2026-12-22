import React, { useState } from 'react';
import { ChevronDown, Clock, Database, Sparkles, Tag } from 'lucide-react';
import type { AnswerIntelligence } from '../types';

interface AnswerIntelligencePanelProps {
  intelligence: AnswerIntelligence;
  defaultOpen?: boolean;
  onSelectRelated?: (question: string) => void;
}

export const AnswerIntelligencePanel: React.FC<AnswerIntelligencePanelProps> = ({
  intelligence,
  defaultOpen = false,
  onSelectRelated,
}) => {
  const [open, setOpen] = useState(defaultOpen);
  const {
    matched,
    matched_faq,
    semantic_score,
    keyword_score,
    matching_keywords,
    matched_variation,
    related_questions,
    latency_ms,
    knowledge_source,
    nlp_trace,
  } = intelligence;

  const meaningPct = Math.round(semantic_score * 100);
  const wordPct = Math.round(keyword_score * 100);

  return (
    <div className="mt-3 rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-muted)]/45 overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="w-full flex items-center justify-between px-3.5 py-2 text-xs font-medium text-[var(--ink-secondary)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)]/80 transition cursor-pointer"
        aria-expanded={open}
      >
        <span className="inline-flex items-center gap-2">
          <Sparkles className="w-3.5 h-3.5 text-[var(--accent-primary)]" />
          <span>How this answer was found</span>
          <span className="hidden sm:inline text-[11px] text-[var(--ink-muted)]">
            • {latency_ms.toFixed(0)} ms
          </span>
        </span>
        <span className="inline-flex items-center gap-2">
          <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-[var(--bg-surface)] border border-[var(--border-hairline)] text-[var(--ink-primary)]">
            {intelligence.resolved_question ? 'Context match' : meaningPct + '% similarity'}
          </span>
          <ChevronDown
            className={`w-3.5 h-3.5 transition-transform duration-200 ${open ? 'rotate-180' : ''}`}
          />
        </span>
      </button>

      <div className="accordion-panel" data-open={open}>
        <div className="accordion-inner">
          <div className="px-4 py-4 border-t border-[var(--border-hairline)] bg-[var(--bg-surface)]/80 space-y-4 text-xs">
            {/* Simple explanation of score meaning */}
            <p className="text-[var(--ink-secondary)] leading-relaxed">
              {matched && matched_faq ? (
                <>
                  Matched to <strong className="text-[var(--ink-primary)]">{matched_faq.question}</strong>.{' '}
                </>
              ) : (
                <>No reliable match was selected. </>
              )}
              <span className="text-[var(--ink-muted)]">
                {intelligence.resolved_question && <>Scores refer to the search “{intelligence.resolved_question}”. </>}
                Similarity measures meaning. It cannot verify an answer.
              </span>
            </p>

            <div className="flex flex-wrap gap-2 text-[var(--ink-secondary)]">
              <span>{intelligence.scoring_mode === 'exact_question' ? 'Exact question' : 'Retrieval score'} · {intelligence.hybrid_score.toFixed(3)}</span>
              <span>Threshold · {intelligence.threshold_applied.toFixed(3)}</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="rounded-xl border border-[var(--border-hairline)] p-3 bg-[var(--bg-canvas)]">
                <div className="flex items-center justify-between text-[var(--ink-muted)] mb-1.5">
                  <span>Meaning Match</span>
                  <span className="font-semibold text-[var(--ink-primary)]">{meaningPct}%</span>
                </div>
                <div className="h-1.5 rounded-full bg-[var(--bg-subtle)] overflow-hidden">
                  <div
                    className="h-full rounded-full bg-[var(--accent-primary)] transition-all duration-500"
                    style={{ width: `${Math.min(100, semantic_score * 100)}%` }}
                  />
                </div>
              </div>

              <div className="rounded-xl border border-[var(--border-hairline)] p-3 bg-[var(--bg-canvas)]">
                <div className="flex items-center justify-between text-[var(--ink-muted)] mb-1.5">
                  <span>Word Match</span>
                  <span className="font-semibold text-[var(--ink-primary)]">{wordPct}%</span>
                </div>
                <div className="h-1.5 rounded-full bg-[var(--bg-subtle)] overflow-hidden">
                  <div
                    className="h-full rounded-full bg-sky-600 dark:bg-sky-400 transition-all duration-500"
                    style={{ width: `${Math.min(100, keyword_score * 100)}%` }}
                  />
                </div>
              </div>

              <div className="rounded-xl border border-[var(--border-hairline)] p-3 bg-[var(--bg-canvas)]">
                <div className="flex items-center justify-between text-[var(--ink-muted)] mb-1">
                  <span className="inline-flex items-center gap-1">
                    <Clock className="w-3 h-3" /> Speed
                  </span>
                  <span className="font-semibold text-[var(--ink-primary)]">{latency_ms.toFixed(1)} ms</span>
                </div>
                <div className="text-[11px] text-[var(--ink-muted)] truncate">
                  Language: {nlp_trace.language_name}
                </div>
              </div>
            </div>

            {/* Source, Spelling Repairs & Shortcuts */}
            <div className="rounded-xl border border-[var(--border-hairline)] p-3 bg-[var(--bg-canvas)] space-y-1.5 text-[11px] text-[var(--ink-secondary)]">
              <div className="flex items-start gap-2">
                <Database className="w-3.5 h-3.5 mt-0.5 shrink-0 text-[var(--accent-primary)]" />
                <span>
                  <strong>Source:</strong> {knowledge_source}
                  {matched_variation
                    ? ` • Matched via ${matched_variation.replace('Variation: ', '"')}${matched_variation.startsWith('Variation:') ? '"' : ''}`
                    : ''}
                </span>
              </div>
              {nlp_trace.typo_corrections.length > 0 && (
                <div>
                  <strong>Spelling fixed:</strong>{' '}
                  {nlp_trace.typo_corrections.map((c, i) => (
                    <span key={i} className="inline-block mr-1.5 px-1.5 py-0.5 rounded bg-[var(--bg-muted)]">
                      {c.from} → {c.to}
                    </span>
                  ))}
                </div>
              )}
              {nlp_trace.expanded_abbreviations.length > 0 && (
                <div>
                  <strong>Shortcuts expanded:</strong>{' '}
                  {nlp_trace.expanded_abbreviations.map((a, i) => (
                    <span key={i} className="inline-block mr-1.5 px-1.5 py-0.5 rounded bg-[var(--bg-muted)]">
                      {a.abbr} → {a.expanded}
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* Matching keywords */}
            {matching_keywords.length > 0 && (
              <div className="space-y-1.5">
                <div className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[var(--ink-muted)]">
                  <Tag className="w-3 h-3" /> Matched words
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {matching_keywords.map((kw) => (
                    <span
                      key={kw}
                      className="text-[11px] px-2.5 py-0.5 rounded-full bg-[var(--accent-soft)] text-[var(--accent-ink)]"
                    >
                      {kw}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Related questions */}
            {related_questions.length > 0 && (
              <div className="space-y-1.5">
                <div className="text-[11px] font-medium text-[var(--ink-muted)]">Related questions</div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {related_questions.map((rel) => (
                    <button
                      key={rel.faq_id}
                      type="button"
                      onClick={() => onSelectRelated?.(rel.question)}
                      className="text-left rounded-xl border border-[var(--border-hairline)] px-3 py-2 bg-[var(--bg-canvas)] hover:border-[var(--accent-primary)] transition cursor-pointer"
                    >
                      <div className="flex items-center justify-between gap-2 mb-0.5">
                        <span className="text-[10px] font-medium text-[var(--accent-ink)]">{rel.category}</span>
                        <span className="text-[10px] text-[var(--ink-muted)]">
                          {Math.round(rel.semantic_score * 100)}% match
                        </span>
                      </div>
                      <p className="text-xs text-[var(--ink-primary)] line-clamp-2">{rel.question}</p>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
