import { LocalSource } from '../components/LocalSource';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation, useSearchParams, Link } from 'react-router-dom';
import {
  Check,
  Copy,
  History,
  MessageSquarePlus,
  Pencil,
  RefreshCw,
  Search,
  Send,
  Sparkles,
  ThumbsDown,
  ThumbsUp,
  Trash2,
  X,
} from 'lucide-react';
import { AnswerIntelligencePanel } from '../components/AnswerIntelligencePanel';
import { MarkdownContent } from '../components/MarkdownContent';
import { suggestFaqs } from '../lib/suggestions';
import { api } from '../lib/api';
import type { Category, ChatMessage, ConversationDetail, ConversationSummary, FAQRecord } from '../types';

export const ChatWorkspacePage: React.FC = () => {
  const { state } = useLocation();
  const [searchParams, setSearchParams] = useSearchParams();
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConv, setActiveConv] = useState<ConversationDetail | null>(null);
  const [convSearch, setConvSearch] = useState('');
  const [loadingConvs, setLoadingConvs] = useState(true);
  const [loadingMessages, setLoadingMessages] = useState(false);

  const [input, setInput] = useState('');
  const [dismissed, setDismissed] = useState(false);
  const [sending, setSending] = useState(false);
  const [regeneratingId, setRegeneratingId] = useState<string | null>(null);
  const busy = sending || loadingMessages || !!regeneratingId;
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameText, setRenameText] = useState('');
  const [mobileHistoryOpen, setMobileHistoryOpen] = useState(false);

  const [categories, setCategories] = useState<Category[]>([]);
  const [starterFaqs, setStarterFaqs] = useState<FAQRecord[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('All');

  const [noteTargetMsgId, setNoteTargetMsgId] = useState<string | null>(null);
  const [noteText, setNoteText] = useState('');

  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const handledUrlQueryRef = useRef(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const fetchConversations = useCallback(async (searchTerm = '') => {
    try {
      const res = await api.listConversations(searchTerm);
      setConversations(res.conversations);
      return res.conversations;
    } catch {
      return [];
    } finally {
      setLoadingConvs(false);
    }
  }, []);

  const openConversation = useCallback(async (id: string) => {
    setLoadingMessages(true);
    setError(null);
    try {
      const res = await api.getConversation(id);
      setActiveConv(res.conversation);
      setMobileHistoryOpen(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load chat.');
    } finally {
      setLoadingMessages(false);
    }
  }, []);

  const handleSend = useCallback(
    async (questionText: string, forceNewConv = false) => {
      const q = questionText.trim();
      if (!q || busy || q.length > 2000) return;
      setSending(true);
      setError(null);
      const prevConvSnapshot = activeConv;
      setInput('');

      const targetConvId = forceNewConv ? null : activeConv?.id || null;

      const optimisticUser: ChatMessage = {
        id: `temp-${Date.now()}`,
        conversation_id: targetConvId || 'pending',
        role: 'user',
        content: q,
        matched: null,
        matched_faq_id: null,
        matched_faq_question: null,
        matched_category: null,
        knowledge_source: null,
        semantic_score: null,
        keyword_score: null,
        hybrid_score: null,
        threshold_applied: null,
        latency_ms: null,
        detected_language: null,
        intelligence: null,
        feedback: null,
        feedback_note: null,
        feedback_at: null,
        created_at: new Date().toISOString(),
      };

      setActiveConv((prev) =>
        prev && !forceNewConv
          ? { ...prev, messages: [...prev.messages, optimisticUser] }
          : {
              id: 'pending',
              title: q.slice(0, 56),
              created_at: new Date().toISOString(),
              updated_at: new Date().toISOString(),
              messages: [optimisticUser],
            },
      );

      setTimeout(scrollToBottom, 50);

      try {
        const res = await api.chatQuery(q, targetConvId, undefined, forceNewConv ? state : undefined);
        setActiveConv(res.conversation);
        await fetchConversations(convSearch);
        setTimeout(scrollToBottom, 80);
      } catch (err) {
        setActiveConv(prevConvSnapshot);
        setInput(q);
        setError(err instanceof Error ? err.message : 'Could not send message.');
      } finally {
        setSending(false);
      }
    },
    [activeConv, convSearch, fetchConversations, busy, state],
  );

  useEffect(() => {
    api
      .explorerOverview()
      .then((res) => {
        setCategories(res.categories);
        const popular = new Set(res.popular_faqs.map(f => f.id));
        setStarterFaqs([...res.popular_faqs, ...res.faqs.filter(f => !popular.has(f.id))]);
      })
      .catch(() => undefined);

    const query = searchParams.get('q');
    if (query && !handledUrlQueryRef.current) {
      handledUrlQueryRef.current = true;
      setSearchParams({}, { replace: true });
      handleSend(query, true);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const t = setTimeout(() => {
      fetchConversations(convSearch);
    }, 200);
    return () => clearTimeout(t);
  }, [convSearch, fetchConversations]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMobileHistoryOpen(false);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const handleNewChat = () => {
    setError(null);
    setActiveConv(null);
    setInput('');
    setMobileHistoryOpen(false);
  };

  const handleRenameSubmit = async (id: string) => {
    const title = renameText.trim();
    if (!title) {
      setRenamingId(null);
      return;
    }
    try {
      await api.renameConversation(id, title);
      setRenamingId(null);
      if (activeConv?.id === id) {
        setActiveConv((prev) => (prev ? { ...prev, title } : prev));
      }
      await fetchConversations(convSearch);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not rename chat.');
    }
  };

  const handleDeleteConversation = async (id: string) => {
    try {
      await api.deleteConversation(id);
      if (activeConv?.id === id) {
        setActiveConv(null);
      }
      await fetchConversations(convSearch);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not delete chat.');
    }
  };

  const handleCopy = async (msgId: string, content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      setCopiedId(msgId);
      setTimeout(() => setCopiedId(null), 1600);
    } catch {
      // ignore clipboard failures
    }
  };

  const handleRegenerate = async (msgId: string) => {
    setRegeneratingId(msgId);
    setError(null);
    try {
      const res = await api.regenerateMessage(msgId);
      setActiveConv(res.conversation);
      setTimeout(scrollToBottom, 80);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not retry search.');
    } finally {
      setRegeneratingId(null);
    }
  };

  const handleFeedback = async (msg: ChatMessage, choice: 'up' | 'down') => {
    const nextFeedback = msg.feedback === choice ? null : choice;
    try {
      const res = await api.submitFeedback(msg.id, nextFeedback);
      setActiveConv((prev) =>
        prev
          ? {
              ...prev,
              messages: prev.messages.map((m) => (m.id === msg.id ? res.message : m)),
            }
          : prev,
      );
      if (nextFeedback === 'down') {
        setNoteTargetMsgId(msg.id);
        setNoteText(res.message.feedback_note || '');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not save feedback.');
    }
  };

  const handleSaveFeedbackNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!noteTargetMsgId) return;
    try {
      const res = await api.submitFeedback(noteTargetMsgId, 'down', noteText.trim() || undefined);
      setActiveConv((prev) =>
        prev
          ? {
              ...prev,
              messages: prev.messages.map((m) => (m.id === noteTargetMsgId ? res.message : m)),
            }
          : prev,
      );
      setNoteTargetMsgId(null);
      setNoteText('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not save note.');
    }
  };

  const suggestions = React.useMemo(
    () => dismissed || busy ? [] : suggestFaqs(input, starterFaqs),
    [input, starterFaqs, dismissed, busy],
  );
  const filteredStarters = starterFaqs
    .filter((f) => selectedCategory === 'All' || f.category === selectedCategory)
    .slice(0, 4);

  const historyRail = (
    <div className="flex flex-col h-full bg-[var(--bg-surface)]">
      <div className="p-3.5 border-b border-[var(--border-hairline)] space-y-2.5">
        <button
          type="button"
          disabled={busy} onClick={handleNewChat}
          className="w-full inline-flex items-center justify-center gap-2 px-3.5 py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white transition cursor-pointer"
        >
          <MessageSquarePlus className="w-4 h-4" />
          <span>New Chat</span>
        </button>

        <div className="relative">
          <Search className="w-3.5 h-3.5 text-[var(--ink-muted)] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={convSearch}
            onChange={(e) => setConvSearch(e.target.value)}
            placeholder="Search chats..."
            className="w-full pl-8 pr-3 py-2 rounded-xl text-xs bg-[var(--bg-canvas)] border border-[var(--border-hairline)] focus:outline-none focus:border-[var(--accent-primary)]"
          />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-2.5 space-y-1">
        {loadingConvs ? (
          <div className="space-y-2 p-2">
            {[1, 2, 3].map((k) => (
              <div key={k} className="h-11 rounded-xl bg-[var(--bg-muted)] animate-pulse" />
            ))}
          </div>
        ) : conversations.length === 0 ? (
          <div className="px-3 py-8 text-center text-xs text-[var(--ink-muted)]">
            {convSearch ? 'No chats found.' : 'Your saved chats will appear here.'}
          </div>
        ) : (
          conversations.map((conv) => {
            const isActive = activeConv?.id === conv.id;
            const isRenaming = renamingId === conv.id;
            return (
              <div
                key={conv.id}
                className={`group rounded-xl px-3 py-2.5 transition ${
                  isActive ? 'bg-[var(--accent-soft)]' : 'hover:bg-[var(--bg-muted)]'
                }`}
              >
                {isRenaming ? (
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      handleRenameSubmit(conv.id);
                    }}
                    className="flex items-center gap-1"
                  >
                    <input
                      type="text"
                      value={renameText}
                      onChange={(e) => setRenameText(e.target.value)}
                      autoFocus
                      className="flex-1 min-w-0 px-2 py-1 text-xs rounded bg-[var(--bg-surface)] border border-[var(--accent-primary)] focus:outline-none"
                    />
                    <button type="submit" className="p-1 text-[var(--accent-ink)] cursor-pointer" aria-label="Save">
                      <Check className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setRenamingId(null)}
                      className="p-1 text-[var(--ink-muted)] cursor-pointer"
                      aria-label="Cancel"
                    >
                      <X className="w-3.5 h-3.5" />
                    </button>
                  </form>
                ) : (
                  <div className="flex items-center justify-between gap-2">
                    <button
                      type="button"
                      disabled={busy} onClick={() => openConversation(conv.id)}
                      className="flex-1 min-w-0 text-left cursor-pointer"
                    >
                      <div className="text-xs font-medium text-[var(--ink-primary)] truncate">{conv.title}</div>
                      <div className="text-[11px] text-[var(--ink-muted)] mt-0.5">
                        {conv.message_count ?? 0} messages
                      </div>
                    </button>
                    <div className="flex items-center gap-0.5 opacity-100 sm:opacity-0 sm:group-hover:opacity-100 transition">
                      <button
                        type="button"
                        onClick={() => {
                          setRenamingId(conv.id);
                          setRenameText(conv.title);
                        }}
                        className="p-1 rounded hover:bg-[var(--bg-surface)] text-[var(--ink-muted)] hover:text-[var(--ink-primary)] cursor-pointer"
                        title="Rename"
                      >
                        <Pencil className="w-3 h-3" />
                      </button>
                      <button
                        type="button"
                        disabled={busy} onClick={() => handleDeleteConversation(conv.id)}
                        className="p-1 rounded hover:bg-[var(--bg-surface)] text-[var(--ink-muted)] hover:text-red-600 cursor-pointer"
                        title="Delete"
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );

  const messages = activeConv?.messages || [];
  const lastAssistantMsg = [...messages].reverse().find((m) => m.role === 'assistant');

  return (
    <div className="flex h-[calc(100dvh-3.75rem)] overflow-hidden">
      {/* Desktop Chats Rail */}
      <aside className="hidden xl:flex flex-col w-60 shrink-0 border-r border-[var(--border-hairline)]">
        {historyRail}
      </aside>

      {/* Mobile History Drawer */}
      {mobileHistoryOpen && (
        <div className="fixed inset-0 z-50 xl:hidden flex">
          <div className="fixed inset-0 bg-black/40" onClick={() => setMobileHistoryOpen(false)} />
          <aside className="relative z-10 w-80 max-w-[85vw] h-full border-r border-[var(--border-hairline)] animate-fade-slide">
            {historyRail}
          </aside>
        </div>
      )}

      {/* Main Conversation Column */}
      <div className="flex-1 flex flex-col min-w-0 bg-[var(--bg-canvas)]">
        {/* Clean Minimal Bar */}
        <div className="px-4 sm:px-6 py-2.5 border-b border-[var(--border-hairline)] bg-[var(--bg-surface)]/70 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2.5 min-w-0">
            <button
              type="button"
              onClick={() => setMobileHistoryOpen(true)}
              className="xl:hidden inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-[var(--border-hairline)] text-xs font-medium"
            >
              <History className="w-3.5 h-3.5" />
              <span>Chats</span>
            </button>
            <span className="text-xs font-medium text-[var(--ink-secondary)] truncate">
              {activeConv ? activeConv.title : 'New chat'}
            </span>
          </div>
          <Link
            to="/explorer"
            className="text-xs font-medium text-[var(--accent-ink)] hover:underline shrink-0"
          >
            Browse FAQs
          </Link>
        </div>

        {/* Messages Scroll Area */}
        <div className="flex-1 overflow-y-auto px-4 sm:px-6 py-6 chat-scroll">
          <div className="max-w-3xl mx-auto space-y-5">
            {loadingMessages ? (
              <div className="space-y-4 animate-pulse">
                <div className="h-11 w-2/3 ml-auto rounded-2xl bg-[var(--bg-subtle)]" />
                <div className="h-32 w-full rounded-2xl surface-card" />
              </div>
            ) : messages.length === 0 ? (
              <div className="chat-intro space-y-6 animate-fade-slide">
                <div className="space-y-2 text-center">
                  <img src="/quill.svg" width="48" alt="" className="mx-auto mb-4" />
                  <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[var(--accent-soft)] text-[var(--accent-ink)] text-xs font-medium">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Ask in English, हिन्दी, or ગુજરાતી</span>
                  </div>
                  <h2 className="font-display text-3xl sm:text-4xl font-medium">Ask Quill</h2>
                  <p className="text-sm text-[var(--ink-secondary)] max-w-lg mx-auto">
                    Type any question in your own words, or pick a topic below to start.
                  </p>
                </div>

                {/* Clean Category Pills + 4 Starters */}
                <div className="space-y-3">
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <button
                      type="button"
                      onClick={() => setSelectedCategory('All')}
                      className={`text-xs px-3 py-1 rounded-full border transition cursor-pointer ${
                        selectedCategory === 'All'
                          ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                          : 'bg-[var(--bg-surface)] border-[var(--border-hairline)] text-[var(--ink-secondary)] hover:border-[var(--border-strong)]'
                      }`}
                    >
                      Popular
                    </button>
                    {categories.map((cat) => (
                      <button
                        key={cat.name}
                        type="button"
                        onClick={() => setSelectedCategory(cat.name)}
                        className={`text-xs px-3 py-1 rounded-full border transition cursor-pointer ${
                          selectedCategory === cat.name
                            ? 'bg-[var(--accent-primary)] text-white border-[var(--accent-primary)]'
                            : 'bg-[var(--bg-surface)] border-[var(--border-hairline)] text-[var(--ink-secondary)] hover:border-[var(--border-strong)]'
                        }`}
                      >
                        {cat.name}
                      </button>
                    ))}
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {filteredStarters.map((faq) => (
                      <button
                        key={faq.id}
                        type="button"
                        onClick={() => handleSend(faq.question)}
                        className="text-left surface-card rounded-2xl p-4 card-interactive cursor-pointer"
                      >
                        <div className="text-[11px] font-medium text-[var(--accent-ink)] mb-1">{faq.category}</div>
                        <p className="text-sm text-[var(--ink-primary)] line-clamp-2">{faq.question}</p>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              messages.map((msg) => {
                if (msg.role === 'user') {
                  return (
                    <div key={msg.id} className="flex justify-end animate-pop-in">
                      <div className="max-w-[85%] sm:max-w-[75%] rounded-2xl rounded-br-sm px-4 py-3 bg-[var(--accent-primary)] text-white text-sm leading-relaxed shadow-sm">
                        {msg.content}
                      </div>
                    </div>
                  );
                }

                const intel = msg.intelligence;
                const semPct = Math.round((msg.semantic_score ?? intel?.semantic_score ?? 0) * 100);

                return (
                  <div key={msg.id} className="surface-card rounded-2xl p-4 sm:p-5 animate-fade-slide">
                    {/* Clean Topic + Match Badge */}
                    <div className="flex flex-wrap items-center justify-between gap-2 pb-3 mb-3 border-b border-[var(--border-hairline)]">
                      <div className="flex flex-wrap items-center gap-2">
                        {msg.matched_category ? (
                          <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-[var(--accent-soft)] text-[var(--accent-ink)]">
                            {msg.matched_category}{intel?.matched_faq?.is_demo ? ' · Sample FAQ' : intel?.matched_faq?.is_verified ? ' · Verified' : ''}
                          </span>
                        ) : (
                          <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-amber-100 dark:bg-amber-950/60 text-amber-800 dark:text-amber-200">
                            Saved as missing topic
                          </span>
                        )}
                        <span className="text-[11px] text-[var(--ink-muted)] truncate max-w-[260px]">
                          {msg.knowledge_source || 'Knowledge Base'}
                        </span>
                      </div>

                      <span
                        className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-[var(--bg-muted)] text-[var(--ink-secondary)]"
                        title="Measures how closely your question matches the FAQ wording (not a probability of truth)."
                      >
                        {intel?.resolved_question ? 'Context match' : intel?.scoring_mode === 'exact_question' ? 'Exact question' : semPct + '% similarity'}
                      </span>
                    </div>

                    {msg.matched && intel?.matched_faq && intel.nlp_trace.detected_language === 'en' && !intel.resolved_question && (
                      <h3 className="font-heading font-semibold mb-3">{intel.matched_faq.question}</h3>
                    )}
                    <MarkdownContent content={msg.content} />
                    <LocalSource info={intel}/>

                    {/* Broad Question Narrow-Down Chips */}
                    {intel?.ambiguous && intel.disambiguation_options && intel.disambiguation_options.length > 1 && (
                      <div className="mt-3 p-3.5 rounded-xl bg-[var(--bg-muted)]/70 border border-[var(--border-hairline)] space-y-2">
                        <div className="text-xs font-medium text-[var(--ink-secondary)]">
                          Did you mean one of these?
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {intel.disambiguation_options.map((opt) => (
                            <button
                              key={opt.faq_id}
                              type="button"
                              onClick={() => handleSend(opt.question)}
                              className="text-xs px-3 py-1.5 rounded-xl bg-[var(--bg-surface)] border border-[var(--border-hairline)] hover:border-[var(--accent-primary)] text-left transition cursor-pointer"
                            >
                              {opt.question}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Clean Actions */}
                    <div className="mt-4 pt-3 border-t border-[var(--border-hairline)] flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-1">
                        <button
                          type="button"
                          onClick={() => handleCopy(msg.id, msg.content)}
                          className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs text-[var(--ink-secondary)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)] transition cursor-pointer"
                        >
                          {copiedId === msg.id ? (
                            <>
                              <Check className="w-3.5 h-3.5 text-emerald-600" />
                              <span>Copied</span>
                            </>
                          ) : (
                            <>
                              <Copy className="w-3.5 h-3.5" />
                              <span>Copy</span>
                            </>
                          )}
                        </button>

                        <button
                          type="button"
                          onClick={() => handleRegenerate(msg.id)}
                          disabled={busy}
                          className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs text-[var(--ink-secondary)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)] transition disabled:opacity-50 cursor-pointer"
                        >
                          <RefreshCw
                            className={`w-3.5 h-3.5 ${regeneratingId === msg.id ? 'animate-spin' : ''}`}
                          />
                          <span>{regeneratingId === msg.id ? 'Searching...' : 'Try again'}</span>
                        </button>
                      </div>

                      <div className="flex items-center gap-1">
                        <button
                          type="button"
                          onClick={() => handleFeedback(msg, 'up')}
                          aria-label="Helpful"
                          className={`p-1.5 rounded-lg transition cursor-pointer ${
                            msg.feedback === 'up'
                              ? 'bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300'
                              : 'text-[var(--ink-muted)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)]'
                          }`}
                        >
                          <ThumbsUp className="w-3.5 h-3.5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleFeedback(msg, 'down')}
                          aria-label="Not helpful"
                          className={`p-1.5 rounded-lg transition cursor-pointer ${
                            msg.feedback === 'down'
                              ? 'bg-red-50 dark:bg-red-950/60 text-red-700 dark:text-red-300'
                              : 'text-[var(--ink-muted)] hover:text-[var(--ink-primary)] hover:bg-[var(--bg-muted)]'
                          }`}
                        >
                          <ThumbsDown className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>

                    {noteTargetMsgId === msg.id && (
                      <form
                        onSubmit={handleSaveFeedbackNote}
                        className="mt-3 p-3 rounded-xl bg-[var(--bg-muted)] border border-[var(--border-hairline)] flex flex-col sm:flex-row gap-2 animate-fade-slide"
                      >
                        <input
                          type="text"
                          value={noteText}
                          onChange={(e) => setNoteText(e.target.value)}
                          placeholder="Optional: What was missing or unclear?"
                          className="flex-1 px-3 py-1.5 rounded-lg text-xs bg-[var(--bg-surface)] border border-[var(--border-hairline)] focus:outline-none focus:border-[var(--accent-primary)]"
                        />
                        <div className="flex gap-1.5">
                          <button
                            type="submit"
                            className="px-3 py-1.5 rounded-lg text-xs font-medium bg-[var(--accent-primary)] text-white cursor-pointer"
                          >
                            Send
                          </button>
                          <button
                            type="button"
                            onClick={() => setNoteTargetMsgId(null)}
                            className="px-2.5 py-1.5 rounded-lg text-xs text-[var(--ink-secondary)] hover:bg-[var(--bg-surface)] cursor-pointer"
                          >
                            Skip
                          </button>
                        </div>
                      </form>
                    )}

                    {intel && (
                      <AnswerIntelligencePanel
                        intelligence={intel}
                        onSelectRelated={(q) => handleSend(q)}
                      />
                    )}
                  </div>
                );
              })
            )}

            {/* Smooth Thinking Indicator */}
            {sending && (
              <div className="surface-card rounded-2xl p-4 inline-flex items-center gap-3 text-xs text-[var(--ink-secondary)] animate-pop-in">
                <div className="flex gap-1">
                  <span className="w-2 h-2 rounded-full bg-[var(--accent-primary)] typing-dot" />
                  <span className="w-2 h-2 rounded-full bg-[var(--accent-primary)] typing-dot typing-dot-2" />
                  <span className="w-2 h-2 rounded-full bg-[var(--accent-primary)] typing-dot typing-dot-3" />
                </div>
                <span>Checking the FAQs and preparing your reply…</span>
              </div>
            )}

            {/* Follow-up Suggestions */}
            {!sending && lastAssistantMsg?.intelligence?.follow_up_suggestions?.length ? (
              <div className="space-y-2 pt-1 animate-fade-slide">
                <div className="text-xs font-medium text-[var(--ink-muted)]">You might also ask</div>
                <div className="flex flex-wrap gap-2">
                  {lastAssistantMsg.intelligence.follow_up_suggestions.map((sug) => (
                    <button
                      key={sug.faq_id}
                      type="button"
                      onClick={() => handleSend(sug.question)}
                      className="text-xs px-3.5 py-1.5 rounded-full border border-[var(--border-hairline)] bg-[var(--bg-surface)] hover:border-[var(--accent-primary)] text-[var(--ink-primary)] transition cursor-pointer"
                    >
                      {sug.question}
                    </button>
                  ))}
                </div>
              </div>
            ) : null}

            {error && (
              <div className="rounded-xl border border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/30 p-3.5 text-xs text-red-700 dark:text-red-300">
                {error}
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Clean Composer */}
        <div className="border-t border-[var(--border-hairline)] bg-[var(--bg-surface)] px-4 sm:px-6 py-3.5">
          {suggestions.length > 0 && (
            <div aria-label="Suggested FAQs" role="group" className="max-w-3xl mx-auto mb-2 max-h-[24vh] overflow-auto">
              <div className="flex items-center justify-between text-xs font-medium text-[var(--ink-muted)]">
                Suggested FAQs
                <button type="button" aria-label="Dismiss suggestions" onClick={() => setDismissed(true)} className="p-1">
                  <X className="w-4 h-4" />
                </button>
              </div>
              {suggestions.map(faq => (
                <button type="button" key={faq.id} onClick={() => handleSend(faq.question)}
                  className="flex items-center gap-2 text-left w-full rounded-lg hover:bg-[var(--accent-soft)] px-2 py-2 text-sm cursor-pointer">
                  <Search className="w-4 h-4 shrink-0 text-[var(--accent-ink)]" />
                  <span className="truncate">{faq.question}</span>
                  <span className="ml-auto hidden sm:block text-xs text-[var(--ink-muted)] shrink-0">{faq.category}</span>
                </button>
              ))}
            </div>
          )}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend(input);
            }}
            className="chat-composer max-w-3xl mx-auto flex items-end gap-2.5"
          >
            <textarea
              rows={Math.min(4, Math.max(1, input.split('\n').length))}
              value={input}
              maxLength={2000}
              onChange={(e) => { setInput(e.target.value); setDismissed(false); }}
              onKeyDown={(e) => {
                if (e.key === 'Escape') setDismissed(true);
                if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault();
                  handleSend(input);
                }
              }}
              aria-label="Ask a question"
              placeholder="Message Quill…"
              className="min-w-0 flex-1 resize-none px-3 py-2.5 text-sm focus:outline-none max-h-32"
            />
            <button
              type="submit"
              disabled={!input.trim() || busy}
              className="inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl text-sm font-medium bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white transition disabled:opacity-50 cursor-pointer shrink-0"
            >
              <Send className="w-4 h-4" />
              <span className="hidden sm:inline">Ask</span>
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
