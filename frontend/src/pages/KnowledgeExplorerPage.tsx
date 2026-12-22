import React, { useCallback, useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  Bookmark,
  ChevronDown,
  Flame,
  Search,
  Sparkles,
  Tag,
} from 'lucide-react';
import { MarkdownContent } from '../components/MarkdownContent';
import { publicDemo } from '../lib/publicDemo';
import { api } from '../lib/api';
import type { Category, FAQRecord } from '../types';

export const KnowledgeExplorerPage: React.FC = () => {
  const [categories, setCategories] = useState<Category[]>([]);
  const [faqs, setFaqs] = useState<FAQRecord[]>([]);
  const [popular, setPopular] = useState<FAQRecord[]>([]);
  const [totalFaqs, setTotalFaqs] = useState(0);

  const [params, setParams] = useSearchParams();
  const selectedCategory = params.get('category') || 'All';
  const setSelectedCategory = (category: string) => setParams(category === 'All' ? {} : { category });
  const [savedOnly, setSavedOnly] = useState(false);
  const [saved, setSaved] = useState<string[]>(() => {
    try {
      const ids = JSON.parse(localStorage.getItem('quill.saved') || '[]');
      return Array.isArray(ids) ? ids : [];
    } catch { return []; }
  });
  function toggleSave(id: string) {
    const next = saved.includes(id) ? saved.filter(item => item !== id) : [...saved, id];
    setSaved(next);
    try { localStorage.setItem('quill.saved', JSON.stringify(next)); }
    catch { setError('Bookmarks are available only until you leave this page.'); }
  }
  const visibleFaqs = savedOnly ? faqs.filter(f => saved.includes(f.id)) : faqs;
  const requestId = React.useRef(0);
  const [search, setSearch] = useState('');
  const [semanticMode, setSemanticMode] = useState(!publicDemo);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [relatedByFaq, setRelatedByFaq] = useState<
    Record<string, Array<{ id: string; question: string; category: string; semantic_score: number }>>
  >({});

  const loadOverview = useCallback(async () => {
    const id = ++requestId.current;
    setLoading(true);
    setError(null);
    try {
      const res = await api.explorerOverview({
        category: selectedCategory,
        search: search.trim() || undefined,
        semantic: semanticMode && Boolean(search.trim()),
      });
      if (id !== requestId.current) return;
      setCategories(res.categories);
      setFaqs(res.faqs);
      setPopular(res.popular_faqs);
      setTotalFaqs(res.total_faqs);
    } catch (err) {
      if (id !== requestId.current) return;
      setError(err instanceof Error ? err.message : 'Could not load FAQs.');
    } finally {
      if (id === requestId.current) setLoading(false);
    }
  }, [selectedCategory, search, semanticMode]);

  useEffect(() => {
    const t = setTimeout(() => {
      loadOverview();
    }, 180);
    return () => clearTimeout(t);
  }, [loadOverview]);

  useEffect(() => {
    if (!expandedId || loading) return;
    document.getElementById('faq-' + expandedId)?.scrollIntoView({ block: 'start' });
  }, [expandedId, loading]);

  const handleToggleExpand = async (faqId: string) => {
    if (expandedId === faqId) {
      setExpandedId(null);
      return;
    }
    setExpandedId(faqId);
    if (!visibleFaqs.some(f => f.id === faqId)) {
      setSelectedCategory('All');
      setSearch('');
      setSavedOnly(false);
    }
    if (!publicDemo && !relatedByFaq[faqId]) {
      try {
        const detail = await api.explorerFaqDetail(faqId);
        setRelatedByFaq((prev) => ({ ...prev, [faqId]: detail.related_faqs }));
        setFaqs((prev) =>
          prev.map((f) => (f.id === faqId ? { ...f, view_count: detail.faq.view_count } : f)),
        );
      } catch {
        // non-blocking
      }
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-7 space-y-8 animate-fade-slide">
      {/* Header & Search */}
      <div className="surface-card rounded-3xl p-6 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="font-heading text-2xl font-semibold">FAQ Library</h2>
            <p className="text-sm text-[var(--ink-secondary)] mt-0.5">
              Search {totalFaqs} questions or browse by topic.
            </p>
          </div>
          <Link
            to={publicDemo ? "/" : "/chat"}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white transition self-start"
          >
            <span>Ask AI</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-[var(--ink-muted)] absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={semanticMode ? 'Search by meaning or question...' : 'Search by exact words...'}
              className="w-full pl-10 pr-4 py-2.5 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)] focus:outline-none focus:border-[var(--accent-primary)] transition"
            />
          </div>
          <button
            type="button"
            onClick={() => setSemanticMode((m) => !m)}
            className={`inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-medium border transition cursor-pointer shrink-0 ${
              semanticMode
                ? 'bg-[var(--accent-soft)] border-[var(--accent-primary)] text-[var(--accent-ink)]'
                : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--ink-secondary)]'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>{semanticMode ? 'Smart Search' : 'Exact Words'}</span>
          </button>
        </div>

        {/* Category Pills */}
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => setSelectedCategory('All')}
            className={`text-xs px-3.5 py-1.5 rounded-full border transition cursor-pointer ${
              selectedCategory === 'All'
                ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--ink-secondary)] hover:border-[var(--border-strong)]'
            }`}
          >
            All ({totalFaqs})
          </button>
          {categories.map((cat) => (
            <button
              key={cat.name}
              type="button"
              onClick={() => setSelectedCategory(cat.name)}
              className={`text-xs px-3.5 py-1.5 rounded-full border transition cursor-pointer ${
                selectedCategory === cat.name
                  ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                  : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--ink-secondary)] hover:border-[var(--border-strong)]'
              }`}
            >
              {cat.name} ({cat.faq_count ?? 0})
            </button>
          ))}
        </div>
      </div>

      {/* Popular Topics */}
      {!savedOnly && !search.trim() && selectedCategory === 'All' && popular.length > 0 && (
        <section className="space-y-3">
          <div className="flex items-center gap-2">
            <Flame className="w-4 h-4 text-[var(--accent-primary)]" />
            <h3 className="font-heading text-base font-semibold">Popular Questions</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {popular.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => handleToggleExpand(item.id)}
                className="text-left surface-card rounded-2xl p-4 card-interactive cursor-pointer"
              >
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <span className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-[var(--accent-soft)] text-[var(--accent-ink)]">
                    {item.category}
                  </span>
                </div>
                <p className="text-sm font-medium text-[var(--ink-primary)] line-clamp-2">{item.question}</p>
              </button>
            ))}
          </div>
        </section>
      )}

      {/* Expandable FAQ Cards */}
      <section className="space-y-3">
        <div className="flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-[var(--accent-primary)]" />
          <h3 className="font-heading text-base font-semibold">
            {selectedCategory === 'All' ? 'All Questions' : selectedCategory}
            <span className="ml-2 text-xs font-normal text-[var(--ink-muted)]">({visibleFaqs.length})</span>
          </h3>
          <button aria-pressed={savedOnly} onClick={() => setSavedOnly(!savedOnly)}
            className="ml-auto flex items-center gap-2 text-sm text-[var(--accent-ink)] cursor-pointer">
            <Bookmark size={16} fill={savedOnly ? 'currentColor' : 'none'}/> {savedOnly ? 'Show all' : 'Saved'}
          </button>
        </div>

        {error && (
          <div className="rounded-xl border border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/30 p-4 text-sm text-red-700 dark:text-red-300">
            {error}
          </div>
        )}

        {loading ? (
          <div className="space-y-3">
            {[1, 2, 3, 4].map((k) => (
              <div key={k} className="h-20 rounded-2xl surface-card animate-pulse" />
            ))}
          </div>
        ) : visibleFaqs.length === 0 ? (
          <div className="surface-card rounded-2xl p-10 text-center space-y-2">
            <p className="text-sm font-medium">{savedOnly ? 'No saved questions match these filters.' : 'No FAQs matched your search.'}</p>
            <p className="text-xs text-[var(--ink-muted)]">
              {savedOnly ? 'Open a question and choose Save to bookmark it in this browser.' : 'Try simpler keywords or ask Quill directly.'}
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {visibleFaqs.map((faq) => {
              const isOpen = expandedId === faq.id;
              const related = relatedByFaq[faq.id] || [];
              return (
                <div key={faq.id} id={'faq-' + faq.id} className="scroll-mt-20 surface-card rounded-2xl overflow-hidden transition">
                  <button
                    type="button"
                    onClick={() => handleToggleExpand(faq.id)}
                    className="w-full px-5 py-4 text-left flex items-start justify-between gap-4 hover:bg-[var(--bg-muted)]/40 transition cursor-pointer"
                    aria-expanded={isOpen}
                  >
                    <div className="space-y-1.5 min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-[var(--accent-soft)] text-[var(--accent-ink)]">
                          {faq.category}
                        </span>
                        {typeof faq.search_semantic_score === 'number' && (
                          <span className="text-[11px] text-[var(--ink-muted)]">
                            {Math.round(faq.search_semantic_score * 100)}% match
                          </span>
                        )}
                      </div>
                      <h4 className="font-heading font-semibold text-sm sm:text-base text-[var(--ink-primary)]">
                        {faq.question}
                      </h4>
                    </div>
                    <ChevronDown
                      className={`w-4 h-4 text-[var(--ink-muted)] shrink-0 mt-1 transition-transform duration-200 ${
                        isOpen ? 'rotate-180' : ''
                      }`}
                    />
                  </button>

                  <div className="accordion-panel" inert={!isOpen} data-open={isOpen}>
                    <div className="accordion-inner">
                      <div className="px-5 pb-5 pt-3 border-t border-[var(--border-hairline)] bg-[var(--bg-canvas)]/50 space-y-4">
                        <button className="inline-flex items-center gap-2 text-sm cursor-pointer text-[var(--accent-ink)]" onClick={() => toggleSave(faq.id)} aria-pressed={saved.includes(faq.id)}>
                          <Bookmark size={16} fill={saved.includes(faq.id) ? 'currentColor' : 'none'}/>
                          {saved.includes(faq.id) ? 'Saved' : 'Save'}
                        </button>
                        <MarkdownContent content={faq.answer} />

                        {faq.keywords.length > 0 && (
                          <div className="flex flex-wrap items-center gap-1.5 pt-1 text-xs">
                            <Tag className="w-3.5 h-3.5 text-[var(--ink-muted)] mr-1" />
                            {faq.keywords.map((kw) => (
                              <span
                                key={kw}
                                className="px-2.5 py-0.5 rounded-full bg-[var(--bg-surface)] border border-[var(--border-hairline)] text-[var(--ink-secondary)]"
                              >
                                {kw}
                              </span>
                            ))}
                          </div>
                        )}

                        {related.length > 0 && (
                          <div className="pt-2 space-y-2">
                            <div className="text-xs font-medium text-[var(--ink-muted)]">Related questions</div>
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                              {related.map((rel) => (
                                <button
                                  key={rel.id}
                                  type="button"
                                  onClick={() => handleToggleExpand(rel.id)}
                                  className="text-left rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-surface)] px-3 py-2 hover:border-[var(--accent-primary)] transition cursor-pointer"
                                >
                                  <div className="text-[10px] font-medium text-[var(--accent-ink)] mb-0.5">
                                    {rel.category}
                                  </div>
                                  <p className="text-xs text-[var(--ink-primary)] line-clamp-1">{rel.question}</p>
                                </button>
                              ))}
                            </div>
                          </div>
                        )}

                        <div className="pt-3 border-t border-[var(--border-hairline)] flex flex-wrap items-center justify-between gap-2 text-xs">
                          <span className="text-[var(--ink-muted)]">{faq.source}</span>
                          <Link
                            to={`${publicDemo ? "/" : "/chat"}?q=${encodeURIComponent(faq.question)}`}
                            className="inline-flex items-center gap-1.5 font-medium text-[var(--accent-ink)] hover:underline"
                          >
                            <span>Ask in Chat</span>
                            <ArrowRight className="w-3.5 h-3.5" />
                          </Link>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
};
