import React, { useCallback, useEffect, useState } from 'react';
import {
  CheckCircle2,
  Database,
  Download,
  Eye,
  FolderPlus,
  Layers,
  MessageSquare,
  Pencil,
  Plus,
  RefreshCw,
  Search,
  ThumbsDown,
  ThumbsUp,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import { AdminGate } from '../components/AdminGate';
import { MarkdownContent } from '../components/MarkdownContent';
import { AnswerIntelligencePanel } from '../components/AnswerIntelligencePanel';
import { api } from '../lib/api';
import type { AnswerIntelligence, Category, FAQRecord, FeedbackEntry, IndexStats } from '../types';

type TabKey = 'faqs' | 'categories' | 'import' | 'feedback';

const KnowledgeManagementContent: React.FC = () => {
  const [tab, setTab] = useState<TabKey>('faqs');
  const [faqs, setFaqs] = useState<FAQRecord[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [packs, setPacks] = useState<Array<{ id: string; name: string; description: string; count: number }>>([]);
  const [indexStats, setIndexStats] = useState<IndexStats>({});
  const [feedbackEntries, setFeedbackEntries] = useState<FeedbackEntry[]>([]);
  const [feedbackCounts, setFeedbackCounts] = useState({ up: 0, down: 0, total: 0 });
  const [feedbackFilter, setFeedbackFilter] = useState<'all' | 'up' | 'down'>('all');

  const [catFilter, setCatFilter] = useState('All');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [rebuilding, setRebuilding] = useState(false);
  const [banner, setBanner] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [editingFaq, setEditingFaq] = useState<FAQRecord | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [formCat, setFormCat] = useState('Admissions');
  const [formQuestion, setFormQuestion] = useState('');
  const [formAnswer, setFormAnswer] = useState('');
  const [formKeywords, setFormKeywords] = useState('');
  const [formVariations, setFormVariations] = useState<string[]>([]);
  const [newVariationInput, setNewVariationInput] = useState('');
  const [formSource, setFormSource] = useState('Verified Knowledge Base');
  const [formIsDemo, setFormIsDemo] = useState(false);
  const [savingFaq, setSavingFaq] = useState(false);
  const [answerPreviewTab, setAnswerPreviewTab] = useState<'edit' | 'preview'>('edit');
  const [confirmAction, setConfirmAction] = useState<{
    title: string;
    message: string;
    confirmLabel: string;
    onConfirm: () => Promise<void>;
  } | null>(null);
  const [confirmBusy, setConfirmBusy] = useState(false);

  const [previewFaq, setPreviewFaq] = useState<FAQRecord | null>(null);
  const [probeQuery, setProbeQuery] = useState('');
  const [previewLoading, setPreviewLoading] = useState(false);
  const [previewData, setPreviewData] = useState<{
    answer: string;
    matched: boolean;
    intelligence: AnswerIntelligence;
  } | null>(null);

  const [newCatName, setNewCatName] = useState('');
  const [newCatDesc, setNewCatDesc] = useState('');
  const [newCatColor, setNewCatColor] = useState('#0F766E');
  const [renamingCat, setRenamingCat] = useState<string | null>(null);
  const [renameCatValue, setRenameCatValue] = useState('');

  const [importMode, setImportMode] = useState<'csv' | 'json'>('csv');
  const [importText, setImportText] = useState('');
  const [importFile, setImportFile] = useState<File | null>(null);
  const [replaceExisting, setReplaceExisting] = useState(false);
  const [importing, setImporting] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.adminListFaqs(catFilter, search.trim() || undefined);
      setFaqs(res.faqs);
      setCategories(res.categories);
      setIndexStats(res.index_stats);
      setPacks(res.packs);
      if (res.categories.length > 0) {
        setFormCat((prev) => (res.categories.some((c) => c.name === prev) ? prev : res.categories[0].name));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load FAQs.');
    } finally {
      setLoading(false);
    }
  }, [catFilter, search]);

  const loadFeedback = useCallback(async () => {
    try {
      const res = await api.adminListFeedback(feedbackFilter === 'all' ? undefined : feedbackFilter);
      setFeedbackEntries(res.entries);
      setFeedbackCounts(res.counts);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load feedback.');
    }
  }, [feedbackFilter]);

  useEffect(() => {
    const t = setTimeout(() => {
      loadData();
    }, 180);
    return () => clearTimeout(t);
  }, [loadData]);

  useEffect(() => {
    if (tab === 'feedback') {
      loadFeedback();
    }
  }, [tab, loadFeedback]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setModalOpen(false);
        setPreviewFaq(null);
        setConfirmAction(null);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const openCreateModal = () => {
    setEditingFaq(null);
    setAnswerPreviewTab('edit');
    setFormCat(categories[0]?.name || 'General');
    setFormQuestion('');
    setFormAnswer('');
    setFormKeywords('');
    setFormVariations([]);
    setNewVariationInput('');
    setFormSource('Verified Knowledge Base');
    setFormIsDemo(false);
    setModalOpen(true);
  };

  const openEditModal = (faq: FAQRecord) => {
    setEditingFaq(faq);
    setAnswerPreviewTab('edit');
    setFormCat(faq.category);
    setFormQuestion(faq.question);
    setFormAnswer(faq.answer);
    setFormKeywords(faq.keywords.join(', '));
    setFormVariations(faq.variations);
    setNewVariationInput('');
    setFormSource(faq.source);
    setFormIsDemo(faq.is_demo);
    setModalOpen(true);
  };

  const handleAddVariation = () => {
    const v = newVariationInput.trim();
    if (!v) return;
    if (!formVariations.includes(v)) {
      setFormVariations((prev) => [...prev, v]);
    }
    setNewVariationInput('');
  };

  const handleSaveFaq = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingFaq(true);
    setError(null);
    const payload = {
      category: formCat,
      question: formQuestion.trim(),
      answer: formAnswer.trim(),
      keywords: formKeywords
        .split(',')
        .map((k) => k.trim())
        .filter(Boolean),
      variations: formVariations,
      source: formSource.trim() || 'Verified Knowledge Base',
      is_demo: formIsDemo,
      is_verified: !formIsDemo,
    };

    try {
      if (editingFaq) {
        const res = await api.adminUpdateFaq(editingFaq.id, payload);
        setIndexStats(res.index_stats);
        setBanner('Saved changes and updated search.');
      } else {
        const res = await api.adminCreateFaq(payload);
        setIndexStats(res.index_stats);
        setBanner('Added new FAQ and updated search.');
      }
      setModalOpen(false);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not save FAQ.');
    } finally {
      setSavingFaq(false);
    }
  };

  const handleDeleteFaq = async (faq: FAQRecord) => {
    try {
      const res = await api.adminDeleteFaq(faq.id);
      setIndexStats(res.index_stats);
      setBanner('FAQ deleted.');
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not delete FAQ.');
    }
  };

  const runFaqPreview = async (faq: FAQRecord, customQuery?: string) => {
    setPreviewFaq(faq);
    const q = customQuery !== undefined ? customQuery : faq.question;
    setProbeQuery(q);
    setPreviewLoading(true);
    try {
      const res = await api.adminPreviewFaq(faq.id, q);
      setPreviewData({
        answer: res.answer,
        matched: res.matched,
        intelligence: res.intelligence,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Preview failed.');
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleRebuildIndex = async () => {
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

  const handleCreateCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newCatName.trim()) return;
    try {
      await api.adminUpsertCategory({
        name: newCatName.trim(),
        description: newCatDesc.trim(),
        color: newCatColor,
      });
      setBanner(`Saved topic "${newCatName.trim()}".`);
      setNewCatName('');
      setNewCatDesc('');
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not save topic.');
    }
  };

  const handleRenameCategory = async (oldName: string) => {
    if (!renameCatValue.trim()) return;
    try {
      await api.adminRenameCategory(oldName, renameCatValue.trim());
      setRenamingCat(null);
      setBanner(`Renamed "${oldName}" to "${renameCatValue.trim()}".`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Rename failed.');
    }
  };

  const handleDeleteCategory = async (name: string) => {
    const fallback = categories.find((c) => c.name !== name)?.name;
    try {
      await api.adminDeleteCategory(name, fallback);
      setBanner(fallback ? `Removed "${name}" and moved its FAQs to "${fallback}".` : `Removed "${name}".`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not delete topic.');
    }
  };

  const handleBulkImport = async (e: React.FormEvent) => {
    e.preventDefault();
    setImporting(true);
    setError(null);
    try {
      if (importMode === 'json') {
        const parsed = JSON.parse(importText);
        const list = Array.isArray(parsed) ? parsed : parsed.faqs;
        if (!Array.isArray(list)) {
          throw new Error('JSON must be an array of FAQ objects or {"faqs": [...]}.');
        }
        const res = await api.adminImportJson(list, replaceExisting);
        setIndexStats(res.index_stats);
        setBanner(`Imported ${res.import_summary.inserted} new and ${res.import_summary.updated} updated FAQs.`);
      } else {
        const fd = new FormData();
        if (importFile) {
          fd.append('file', importFile);
        } else {
          fd.append('csv_text', importText);
        }
        fd.append('replace_existing', replaceExisting ? 'true' : 'false');
        const res = await api.adminImportCsv(fd);
        setIndexStats(res.index_stats);
        setBanner(`Imported ${res.import_summary.inserted} new and ${res.import_summary.updated} updated FAQs.`);
      }
      setImportText('');
      setImportFile(null);
      await loadData();
      setTab('faqs');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Import failed.');
    } finally {
      setImporting(false);
    }
  };

  const handleLoadPack = async (packId: string) => {
    setRebuilding(true);
    setError(null);
    try {
      const res = await api.adminLoadPack(packId);
      setIndexStats(res.index_stats);
      setBanner(`Switched to "${packId}" (${res.index_stats.total_faqs} FAQs).`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not switch pack.');
    } finally {
      setRebuilding(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-7 space-y-6 animate-fade-slide">
      <div className="surface-card rounded-3xl p-6 space-y-5">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="font-heading text-2xl font-semibold">Manage FAQs</h2>
            <p className="text-xs text-[var(--ink-secondary)] mt-1">
              {indexStats.total_faqs ?? faqs.length} FAQs active • Search updates automatically after every edit
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={handleRebuildIndex}
              disabled={rebuilding}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-medium border border-[var(--border-strong)] bg-[var(--bg-canvas)] hover:bg-[var(--bg-muted)] transition cursor-pointer disabled:opacity-60"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${rebuilding ? 'animate-spin' : ''}`} />
              <span>{rebuilding ? 'Refreshing...' : 'Refresh Search'}</span>
            </button>
            <button
              type="button"
              onClick={() => api.adminExportDownload('json')}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-medium border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] transition cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" />
              <span>JSON</span>
            </button>
            <button
              type="button"
              onClick={() => api.adminExportDownload('csv')}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-medium border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] transition cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" />
              <span>CSV</span>
            </button>
            <button
              type="button"
              onClick={openCreateModal}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white transition cursor-pointer"
            >
              <Plus className="w-4 h-4" />
              <span>Add FAQ</span>
            </button>
          </div>
        </div>

        <div className="flex flex-wrap gap-2 pt-3 border-t border-[var(--border-hairline)]">
          {(
            [
              ['faqs', 'FAQs', Database],
              ['categories', 'Topics', FolderPlus],
              ['import', 'Import & Templates', Upload],
              ['feedback', 'Feedback', MessageSquare],
            ] as const
          ).map(([key, label, Icon]) => (
            <button
              key={key}
              type="button"
              onClick={() => setTab(key)}
              className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-medium transition cursor-pointer ${
                tab === key
                  ? 'bg-[var(--accent-soft)] text-[var(--accent-ink)]'
                  : 'text-[var(--ink-secondary)] hover:bg-[var(--bg-muted)]'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{label}</span>
            </button>
          ))}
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

      {tab === 'faqs' && (
        <div className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-[var(--ink-muted)] absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Find an FAQ..."
                className="w-full pl-10 pr-4 py-2.5 rounded-xl text-sm bg-[var(--bg-surface)] border border-[var(--border-hairline)] focus:outline-none focus:border-[var(--accent-primary)]"
              />
            </div>
            <select
              value={catFilter}
              onChange={(e) => setCatFilter(e.target.value)}
              className="px-3.5 py-2.5 rounded-xl text-sm bg-[var(--bg-surface)] border border-[var(--border-hairline)]"
            >
              <option value="All">All Topics</option>
              {categories.map((c) => (
                <option key={c.name} value={c.name}>
                  {c.name} ({c.faq_count ?? 0})
                </option>
              ))}
            </select>
          </div>

          {loading ? (
            <div className="space-y-2.5">
              {[1, 2, 3, 4].map((k) => (
                <div key={k} className="h-20 rounded-2xl surface-card animate-pulse" />
              ))}
            </div>
          ) : faqs.length === 0 ? (
            <div className="surface-card rounded-2xl p-10 text-center text-sm text-[var(--ink-muted)]">
              No FAQs found.
            </div>
          ) : (
            <div className="space-y-2.5">
              {faqs.map((faq) => (
                <div
                  key={faq.id}
                  className="surface-card rounded-2xl p-4 sm:p-5 flex flex-col md:flex-row md:items-center justify-between gap-4"
                >
                  <div className="space-y-1.5 min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-[var(--accent-soft)] text-[var(--accent-ink)]">
                        {faq.category}
                      </span>
                      <span className="text-[11px] text-[var(--ink-muted)]">
                        {faq.variations.length} extra phrasings
                      </span>
                      {faq.is_demo && (
                        <span className="text-[10px] px-2 py-0.5 rounded border border-[var(--border-hairline)] text-[var(--ink-muted)]">
                          Sample
                        </span>
                      )}
                    </div>
                    <h4 className="font-heading font-semibold text-sm sm:text-base">{faq.question}</h4>
                  </div>

                  <div className="flex items-center gap-1.5 shrink-0">
                    <button
                      type="button"
                      onClick={() => runFaqPreview(faq)}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] transition cursor-pointer"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      <span>Test</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => openEditModal(faq)}
                      className="p-2 rounded-xl border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] text-[var(--ink-secondary)] cursor-pointer"
                      title="Edit"
                    >
                      <Pencil className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        setConfirmAction({
                          title: 'Delete FAQ',
                          message: `Delete "${faq.question}"?`,
                          confirmLabel: 'Delete',
                          onConfirm: () => handleDeleteFaq(faq),
                        })
                      }
                      className="p-2 rounded-xl border border-[var(--border-hairline)] hover:bg-red-50 dark:hover:bg-red-950/40 text-[var(--ink-secondary)] hover:text-red-600 cursor-pointer"
                      title="Delete"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {tab === 'categories' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <form onSubmit={handleCreateCategory} className="surface-card rounded-2xl p-5 space-y-4 h-fit">
            <h3 className="font-heading font-semibold text-base">Add Topic</h3>
            <div>
              <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Topic Name</label>
              <input
                type="text"
                required
                value={newCatName}
                onChange={(e) => setNewCatName(e.target.value)}
                placeholder="e.g., Library"
                className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Short Description</label>
              <textarea
                rows={3}
                value={newCatDesc}
                onChange={(e) => setNewCatDesc(e.target.value)}
                placeholder="What this topic covers..."
                className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Color</label>
              <input
                type="color"
                value={newCatColor}
                onChange={(e) => setNewCatColor(e.target.value)}
                className="w-14 h-9 rounded border border-[var(--border-hairline)] bg-transparent cursor-pointer"
              />
            </div>
            <button
              type="submit"
              className="w-full py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white cursor-pointer"
            >
              Save Topic
            </button>
          </form>

          <div className="lg:col-span-2 space-y-3">
            {categories.map((cat) => (
              <div key={cat.name} className="surface-card rounded-2xl p-4 flex items-center justify-between gap-4">
                <div className="space-y-1 min-w-0">
                  {renamingCat === cat.name ? (
                    <div className="flex items-center gap-2">
                      <input
                        type="text"
                        value={renameCatValue}
                        onChange={(e) => setRenameCatValue(e.target.value)}
                        className="px-2.5 py-1 rounded-lg text-sm bg-[var(--bg-canvas)] border border-[var(--accent-primary)]"
                      />
                      <button
                        type="button"
                        onClick={() => handleRenameCategory(cat.name)}
                        className="px-3 py-1 rounded-lg text-xs bg-[var(--accent-primary)] text-white cursor-pointer"
                      >
                        Save
                      </button>
                      <button
                        type="button"
                        onClick={() => setRenamingCat(null)}
                        className="px-2 py-1 text-xs text-[var(--ink-muted)] cursor-pointer"
                      >
                        Cancel
                      </button>
                    </div>
                  ) : (
                    <div className="flex items-center gap-2.5">
                      <span
                        className="w-3 h-3 rounded-full shrink-0"
                        style={{ backgroundColor: cat.color || '#0F766E' }}
                      />
                      <h4 className="font-heading font-semibold text-sm">{cat.name}</h4>
                      <span className="text-xs text-[var(--ink-muted)]">{cat.faq_count ?? 0} FAQs</span>
                    </div>
                  )}
                  <p className="text-xs text-[var(--ink-secondary)]">{cat.description || 'No description'}</p>
                </div>

                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    type="button"
                    onClick={() => {
                      setRenamingCat(cat.name);
                      setRenameCatValue(cat.name);
                    }}
                    className="p-2 rounded-xl border border-[var(--border-hairline)] hover:bg-[var(--bg-muted)] cursor-pointer"
                    title="Rename"
                  >
                    <Pencil className="w-3.5 h-3.5" />
                  </button>
                  <button
                    type="button"
                    onClick={() =>
                      setConfirmAction({
                        title: `Delete Topic "${cat.name}"`,
                        message: `Delete "${cat.name}"? Any FAQs in it will move to another topic.`,
                        confirmLabel: 'Delete',
                        onConfirm: () => handleDeleteCategory(cat.name),
                      })
                    }
                    className="p-2 rounded-xl border border-[var(--border-hairline)] hover:text-red-600 hover:bg-[var(--bg-muted)] cursor-pointer"
                    title="Delete"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'import' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form onSubmit={handleBulkImport} className="surface-card rounded-2xl p-6 space-y-4">
            <h3 className="font-heading font-semibold text-base">Bulk Import FAQs</h3>
            <div className="flex gap-2">
              {(['csv', 'json'] as const).map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => setImportMode(m)}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-medium uppercase cursor-pointer ${
                    importMode === m
                      ? 'bg-[var(--accent-primary)] text-white'
                      : 'bg-[var(--bg-muted)] text-[var(--ink-secondary)]'
                  }`}
                >
                  {m}
                </button>
              ))}
            </div>

            {importMode === 'csv' && (
              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                  Upload CSV file (category, question, answer, keywords, variations)
                </label>
                <input
                  type="file"
                  accept=".csv,text/csv"
                  onChange={(e) => setImportFile(e.target.files?.[0] || null)}
                  className="text-xs text-[var(--ink-secondary)]"
                />
              </div>
            )}

            <div>
              <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                {importMode === 'csv' ? 'Or paste CSV text' : 'Paste JSON array or {"faqs": [...]}'}
              </label>
              <textarea
                rows={7}
                value={importText}
                onChange={(e) => setImportText(e.target.value)}
                placeholder={
                  importMode === 'csv'
                    ? 'category,question,answer,keywords,variations\nSupport,How do I reset MFA?,Open Account > Security > Reset MFA.,mfa|2fa,Lost authenticator'
                    : '[{"category":"Support","question":"...","answer":"..."}]'
                }
                className="w-full px-3 py-2 rounded-xl text-xs font-mono-code bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
              />
            </div>

            <label className="flex items-center gap-2 text-xs text-[var(--ink-secondary)] cursor-pointer">
              <input
                type="checkbox"
                checked={replaceExisting}
                onChange={(e) => setReplaceExisting(e.target.checked)}
                className="accent-[var(--accent-primary)]"
              />
              <span>Replace all existing FAQs</span>
            </label>

            <button
              type="submit"
              disabled={importing || (!importText.trim() && !importFile)}
              className="w-full py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white disabled:opacity-50 cursor-pointer"
            >
              {importing ? 'Importing...' : `Import ${importMode.toUpperCase()}`}
            </button>
          </form>

          <div className="surface-card rounded-2xl p-6 space-y-4">
            <div className="flex items-center gap-2">
              <Layers className="w-4 h-4 text-[var(--accent-primary)]" />
              <h3 className="font-heading font-semibold text-base">Starter Templates</h3>
            </div>
            <p className="text-xs text-[var(--ink-secondary)] leading-relaxed">
              Switch between built-in starter packs or restore the sample university FAQs.
            </p>
            <div className="space-y-3">
              {packs.map((pack) => (
                <div
                  key={pack.id}
                  className="rounded-xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-4 space-y-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <h4 className="font-heading font-semibold text-sm">{pack.name}</h4>
                    <span className="text-xs text-[var(--accent-ink)]">{pack.count} FAQs</span>
                  </div>
                  <p className="text-xs text-[var(--ink-secondary)]">{pack.description}</p>
                  <button
                    type="button"
                    disabled={rebuilding}
                    onClick={() =>
                      setConfirmAction({
                        title: `Switch to "${pack.name}"`,
                        message: `This replaces current FAQs with ${pack.count} records from "${pack.name}".`,
                        confirmLabel: 'Switch Pack',
                        onConfirm: () => handleLoadPack(pack.id),
                      })
                    }
                    className="px-3.5 py-1.5 rounded-lg text-xs font-medium border border-[var(--border-strong)] hover:bg-[var(--bg-muted)] transition cursor-pointer"
                  >
                    Use This Template
                  </button>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === 'feedback' && (
        <div className="space-y-4">
          <div className="flex gap-2">
            {(
              [
                ['all', `All (${feedbackCounts.total})`],
                ['up', `Helpful (${feedbackCounts.up})`],
                ['down', `Needs Work (${feedbackCounts.down})`],
              ] as const
            ).map(([k, label]) => (
              <button
                key={k}
                type="button"
                onClick={() => setFeedbackFilter(k)}
                className={`text-xs px-3 py-1.5 rounded-full border cursor-pointer ${
                  feedbackFilter === k
                    ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                    : 'bg-[var(--bg-surface)] border-[var(--border-hairline)] text-[var(--ink-secondary)]'
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          {feedbackEntries.length === 0 ? (
            <div className="surface-card rounded-2xl p-10 text-center text-sm text-[var(--ink-muted)]">
              No feedback submitted yet.
            </div>
          ) : (
            <div className="space-y-3">
              {feedbackEntries.map((fb) => (
                <div key={fb.id} className="surface-card rounded-2xl p-4 space-y-2 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span
                      className={`inline-flex items-center gap-1.5 font-medium px-2.5 py-0.5 rounded-full ${
                        fb.feedback === 'up'
                          ? 'bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300'
                          : 'bg-red-100 dark:bg-red-950/60 text-red-700 dark:text-red-300'
                      }`}
                    >
                      {fb.feedback === 'up' ? <ThumbsUp className="w-3 h-3" /> : <ThumbsDown className="w-3 h-3" />}
                      {fb.feedback === 'up' ? 'Helpful' : 'Needs Review'}
                    </span>
                    <span className="text-[var(--ink-muted)]">
                      {Math.round((fb.semantic_score ?? 0) * 100)}% match
                    </span>
                  </div>
                  <p className="text-sm font-medium text-[var(--ink-primary)]">
                    &ldquo;{fb.user_question || 'N/A'}&rdquo;
                  </p>
                  {fb.matched_faq_question && (
                    <p className="text-[var(--ink-secondary)]">Answered with: {fb.matched_faq_question}</p>
                  )}
                  {fb.feedback_note && (
                    <p className="p-2.5 rounded-lg bg-[var(--bg-muted)] text-[var(--ink-primary)]">
                      Note: {fb.feedback_note}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* CREATE / EDIT MODAL */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="surface-card rounded-3xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 space-y-5 animate-pop-in">
            <div className="flex items-center justify-between">
              <h3 className="font-heading text-lg font-semibold">{editingFaq ? 'Edit FAQ' : 'Add New FAQ'}</h3>
              <button type="button" onClick={() => setModalOpen(false)} className="p-1.5 cursor-pointer">
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleSaveFaq} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Topic</label>
                  <select
                    value={formCat}
                    onChange={(e) => setFormCat(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  >
                    {categories.map((c) => (
                      <option key={c.name} value={c.name}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Source</label>
                  <input
                    type="text"
                    value={formSource}
                    onChange={(e) => setFormSource(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">Question</label>
                <input
                  type="text"
                  required
                  value={formQuestion}
                  onChange={(e) => setFormQuestion(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                />
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="block text-xs font-medium text-[var(--ink-secondary)]">Answer</label>
                  <div className="inline-flex rounded-lg border border-[var(--border-hairline)] overflow-hidden text-[11px]">
                    <button
                      type="button"
                      onClick={() => setAnswerPreviewTab('edit')}
                      className={`px-2.5 py-0.5 cursor-pointer ${
                        answerPreviewTab === 'edit'
                          ? 'bg-[var(--accent-primary)] text-white'
                          : 'bg-[var(--bg-canvas)] text-[var(--ink-secondary)]'
                      }`}
                    >
                      Write
                    </button>
                    <button
                      type="button"
                      onClick={() => setAnswerPreviewTab('preview')}
                      className={`px-2.5 py-0.5 cursor-pointer ${
                        answerPreviewTab === 'preview'
                          ? 'bg-[var(--accent-primary)] text-white'
                          : 'bg-[var(--bg-canvas)] text-[var(--ink-secondary)]'
                      }`}
                    >
                      Preview
                    </button>
                  </div>
                </div>
                {answerPreviewTab === 'edit' ? (
                  <textarea
                    rows={5}
                    required
                    value={formAnswer}
                    onChange={(e) => setFormAnswer(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  />
                ) : (
                  <div className="min-h-[120px] p-3.5 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)]">
                    {formAnswer.trim() ? (
                      <MarkdownContent content={formAnswer} />
                    ) : (
                      <p className="text-xs text-[var(--ink-muted)]">Nothing to preview yet.</p>
                    )}
                  </div>
                )}
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--ink-secondary)] mb-1">
                  Keywords (comma separated)
                </label>
                <input
                  type="text"
                  value={formKeywords}
                  onChange={(e) => setFormKeywords(e.target.value)}
                  placeholder="cgpa, scholarship, renewal"
                  className="w-full px-3 py-2 rounded-xl text-sm bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                />
              </div>

              <div className="space-y-2">
                <label className="block text-xs font-medium text-[var(--ink-secondary)]">
                  Other ways people might ask this
                </label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={newVariationInput}
                    onChange={(e) => setNewVariationInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault();
                        handleAddVariation();
                      }
                    }}
                    placeholder="Add another phrasing..."
                    className="flex-1 px-3 py-2 rounded-xl text-xs bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
                  />
                  <button
                    type="button"
                    onClick={handleAddVariation}
                    className="px-3 py-2 rounded-xl text-xs font-medium border border-[var(--border-strong)] hover:bg-[var(--bg-muted)] cursor-pointer"
                  >
                    Add
                  </button>
                </div>
                {formVariations.length > 0 && (
                  <div className="space-y-1.5">
                    {formVariations.map((v, idx) => (
                      <div
                        key={idx}
                        className="flex items-center justify-between gap-2 px-3 py-1.5 rounded-lg bg-[var(--bg-muted)] text-xs"
                      >
                        <span className="truncate">{v}</span>
                        <button
                          type="button"
                          onClick={() => setFormVariations((prev) => prev.filter((_, i) => i !== idx))}
                          className="text-[var(--ink-muted)] hover:text-red-600 cursor-pointer"
                        >
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <label className="flex items-center gap-2 text-xs text-[var(--ink-secondary)] cursor-pointer">
                <input
                  type="checkbox"
                  checked={formIsDemo}
                  onChange={(e) => setFormIsDemo(e.target.checked)}
                  className="accent-[var(--accent-primary)]"
                />
                <span>Mark as sample demo policy</span>
              </label>

              <div className="flex justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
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

      {/* PREVIEW MODAL */}
      {previewFaq && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="surface-card rounded-3xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 space-y-4 animate-pop-in">
            <div className="flex items-center justify-between">
              <h3 className="font-heading text-base font-semibold">Test How Chatbot Replies</h3>
              <button type="button" onClick={() => setPreviewFaq(null)} className="p-1.5 cursor-pointer">
                <X className="w-4 h-4" />
              </button>
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                runFaqPreview(previewFaq, probeQuery);
              }}
              className="flex gap-2"
            >
              <input
                type="text"
                value={probeQuery}
                onChange={(e) => setProbeQuery(e.target.value)}
                placeholder="Type any variation to test..."
                className="flex-1 px-3 py-2 rounded-xl text-xs bg-[var(--bg-canvas)] border border-[var(--border-hairline)]"
              />
              <button
                type="submit"
                disabled={previewLoading}
                className="px-4 py-2 rounded-xl text-xs font-medium bg-[var(--accent-primary)] text-white cursor-pointer"
              >
                {previewLoading ? 'Testing...' : 'Test'}
              </button>
            </form>

            {previewData && (
              <div className="rounded-2xl border border-[var(--border-hairline)] bg-[var(--bg-canvas)] p-4 space-y-3">
                <MarkdownContent content={previewData.answer} />
                <AnswerIntelligencePanel intelligence={previewData.intelligence} defaultOpen={true} />
              </div>
            )}
          </div>
        </div>
      )}

      {/* CONFIRMATION MODAL */}
      {confirmAction && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="surface-card rounded-3xl w-full max-w-md p-6 space-y-4 animate-pop-in">
            <h3 className="font-heading text-base font-semibold">{confirmAction.title}</h3>
            <p className="text-sm text-[var(--ink-secondary)] leading-relaxed">{confirmAction.message}</p>
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                disabled={confirmBusy}
                onClick={() => setConfirmAction(null)}
                className="px-4 py-2 rounded-xl text-xs font-medium border border-[var(--border-hairline)] cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={confirmBusy}
                onClick={async () => {
                  setConfirmBusy(true);
                  try {
                    await confirmAction.onConfirm();
                    setConfirmAction(null);
                  } finally {
                    setConfirmBusy(false);
                  }
                }}
                className="px-4 py-2 rounded-xl text-xs font-medium bg-red-600 hover:bg-red-700 text-white cursor-pointer disabled:opacity-60"
              >
                {confirmBusy ? 'Working...' : confirmAction.confirmLabel}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export const KnowledgeManagementPage: React.FC = () => (
  <AdminGate
    title="Manage FAQs"
    description="Sign in to add, edit, delete, import, or export FAQ records."
  >
    <KnowledgeManagementContent />
  </AdminGate>
);
