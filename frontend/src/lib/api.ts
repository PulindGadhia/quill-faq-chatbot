import { publicDemo } from './publicDemo';
import type {
  AdminSettings,
  AnalyticsData,
  AnswerIntelligence,
  Category,
  ChatMessage,
  ConversationDetail,
  ConversationSummary,
  EvalCase,
  EvalRunResponse,
  FAQRecord,
  FeedbackEntry,
  IndexStats,
  KnowledgeGapCluster,
  KnowledgeGapItem,
  PlaygroundCompareResponse,
  PublicSettings,
} from '../types';

const TOKEN_STORAGE_KEY = 'askora_admin_token';

export function getStoredToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  try {
    if (token) {
      localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // ignore storage failures
  }
}

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}, withAuth = false): Promise<T> {
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  if (withAuth) {
    const token = getStoredToken();
    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }
  }

  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const errJson = await res.json();
      if (typeof errJson?.detail === 'string') {
        detail = errJson.detail;
      }
    } catch {
      // ignore non-json body
    }
    throw new ApiError(res.status, detail);
  }
  return (await res.json()) as T;
}

export const api = {
  // Public & Health
  health: () =>
    request<{ status: string; model_name: string; embedding_dim: number; faq_count: number; index_stats: IndexStats }>(
      '/api/health',
    ),
  publicSettings: async () => publicDemo ? {enable_multilingual: true} as PublicSettings : request<PublicSettings>('/api/settings/public'),

  // Landing demo (non-telemetry)
  demoQuery: async (question: string, previous?: { previous_faq_id?: string; previous_question?: string }) =>
    publicDemo ? (await (await import('./staticFaq')).staticFaq()).ask(question, previous) :
    request<{ query: string; answer: string; matched: boolean; intelligence: AnswerIntelligence }>(
      '/api/demo/query',
      { method: 'POST', body: JSON.stringify({ question, ...previous }) },
    ),

  // Conversations & Chat
  listConversations: (search?: string) =>
    request<{ conversations: ConversationSummary[] }>(
      `/api/conversations${search ? `?search=${encodeURIComponent(search)}` : ''}`,
    ),
  createConversation: (title = 'New Conversation') =>
    request<{ conversation: ConversationSummary }>('/api/conversations', {
      method: 'POST',
      body: JSON.stringify({ title }),
    }),
  getConversation: (id: string) => request<{ conversation: ConversationDetail }>(`/api/conversations/${id}`),
  renameConversation: (id: string, title: string) =>
    request<{ conversation: ConversationSummary }>(`/api/conversations/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ title }),
    }),
  deleteConversation: (id: string) =>
    request<{ deleted: boolean }>(`/api/conversations/${id}`, { method: 'DELETE' }),
  chatQuery: (question: string, conversationId?: string | null, threshold?: number, context?: { previous_faq_id: string; previous_question: string }) =>
    request<{
      conversation: ConversationDetail;
      user_message: ChatMessage;
      assistant_message: ChatMessage;
      gap_logged: boolean;
    }>('/api/chat/query', {
      method: 'POST',
      body: JSON.stringify({ question, conversation_id: conversationId || null, threshold, previous_faq_id: context?.previous_faq_id, previous_question: context?.previous_question }),
    }),
  regenerateMessage: (msgId: string) =>
    request<{ conversation: ConversationDetail; assistant_message: ChatMessage }>(
      `/api/chat/messages/${msgId}/regenerate`,
      { method: 'POST' },
    ),
  submitFeedback: (msgId: string, feedback: 'up' | 'down' | null, note?: string) =>
    request<{ message: ChatMessage }>(`/api/chat/messages/${msgId}/feedback`, {
      method: 'POST',
      body: JSON.stringify({ feedback, note }),
    }),

  // Explorer
  explorerOverview: async (params?: { category?: string; search?: string; semantic?: boolean }) => {
    if (publicDemo) return (await (await import('./staticFaq')).staticFaq()).browse(params);
    const qs = new URLSearchParams();
    if (params?.category && params.category !== 'All') qs.set('category', params.category);
    if (params?.search) qs.set('search', params.search);
    if (params?.semantic) qs.set('semantic', 'true');
    const q = qs.toString();
    return request<{
      categories: Category[];
      faqs: FAQRecord[];
      popular_faqs: FAQRecord[];
      total_faqs: number;
    }>(`/api/explorer/overview${q ? `?${q}` : ''}`);
  },
  explorerFaqDetail: (id: string) =>
    request<{
      faq: FAQRecord;
      related_faqs: Array<{ id: string; question: string; category: string; semantic_score: number }>;
    }>(`/api/explorer/faqs/${id}`),

  // Auth
  login: (username: string, password: string) =>
    request<{ access_token: string; username: string; role: string }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    }),
  me: () => request<{ username: string; role: string; exp: number }>('/api/auth/me', {}, true),
  changePassword: (current_password: string, new_password: string) =>
    request<{ updated: boolean }>(
      '/api/auth/change-password',
      { method: 'POST', body: JSON.stringify({ current_password, new_password }) },
      true,
    ),

  // Admin Knowledge Management
  adminListFaqs: (category?: string, search?: string) => {
    const qs = new URLSearchParams();
    if (category && category !== 'All') qs.set('category', category);
    if (search) qs.set('search', search);
    const q = qs.toString();
    return request<{
      faqs: FAQRecord[];
      categories: Category[];
      index_stats: IndexStats;
      packs: Array<{ id: string; name: string; description: string; count: number }>;
    }>(`/api/admin/faqs${q ? `?${q}` : ''}`, {}, true);
  },
  adminCreateFaq: (payload: Partial<FAQRecord>) =>
    request<{ faq: FAQRecord; index_stats: IndexStats }>(
      '/api/admin/faqs',
      { method: 'POST', body: JSON.stringify(payload) },
      true,
    ),
  adminUpdateFaq: (id: string, payload: Partial<FAQRecord>) =>
    request<{ faq: FAQRecord; index_stats: IndexStats }>(
      `/api/admin/faqs/${id}`,
      { method: 'PUT', body: JSON.stringify(payload) },
      true,
    ),
  adminDeleteFaq: (id: string) =>
    request<{ deleted: boolean; index_stats: IndexStats }>(`/api/admin/faqs/${id}`, { method: 'DELETE' }, true),
  adminPreviewFaq: (id: string, probeQuery?: string) =>
    request<{
      faq: FAQRecord;
      probe_query: string;
      answer: string;
      matched: boolean;
      intelligence: AnswerIntelligence;
    }>(
      `/api/admin/faqs/${id}/preview`,
      { method: 'POST', body: JSON.stringify({ probe_query: probeQuery || null }) },
      true,
    ),
  adminUpsertCategory: (payload: Partial<Category> & { name: string }) =>
    request<{ category: Category; categories: Category[] }>(
      '/api/admin/categories',
      { method: 'POST', body: JSON.stringify(payload) },
      true,
    ),
  adminRenameCategory: (oldName: string, new_name: string, description?: string, color?: string) =>
    request<{ categories: Category[]; index_stats: IndexStats }>(
      `/api/admin/categories/${encodeURIComponent(oldName)}`,
      { method: 'PUT', body: JSON.stringify({ new_name, description, color }) },
      true,
    ),
  adminDeleteCategory: (name: string, fallbackCategory?: string) =>
    request<{ deleted: boolean; categories: Category[]; index_stats: IndexStats }>(
      `/api/admin/categories/${encodeURIComponent(name)}${
        fallbackCategory ? `?fallback_category=${encodeURIComponent(fallbackCategory)}` : ''
      }`,
      { method: 'DELETE' },
      true,
    ),
  adminImportJson: (faqs: Array<Record<string, unknown>>, replace_existing: boolean) =>
    request<{ import_summary: { inserted: number; updated: number }; index_stats: IndexStats }>(
      '/api/admin/faqs/import/json',
      { method: 'POST', body: JSON.stringify({ faqs, replace_existing }) },
      true,
    ),
  adminImportCsv: (formData: FormData) =>
    request<{ import_summary: { inserted: number; updated: number }; index_stats: IndexStats }>(
      '/api/admin/faqs/import/csv',
      { method: 'POST', body: formData },
      true,
    ),
  adminExportDownload: async (format: 'json' | 'csv') => {
    const token = getStoredToken();
    const res = await fetch(`/api/admin/faqs/export?format=${format}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) throw new ApiError(res.status, 'Export failed');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `quill_faqs_export.${format}`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  },
  adminRebuildIndex: () =>
    request<{ index_stats: IndexStats }>('/api/admin/index/rebuild', { method: 'POST' }, true),
  adminLoadPack: (pack_id: string) =>
    request<{ loaded: Record<string, unknown>; index_stats: IndexStats }>(
      '/api/admin/packs/load',
      { method: 'POST', body: JSON.stringify({ pack_id }) },
      true,
    ),
  adminListFeedback: (filter?: 'up' | 'down') =>
    request<{ entries: FeedbackEntry[]; counts: { up: number; down: number; total: number } }>(
      `/api/admin/feedback${filter ? `?filter=${filter}` : ''}`,
      {},
      true,
    ),

  // Knowledge Gaps
  adminListGaps: (status = 'open', clusterThreshold = 0.83) =>
    request<{
      items: KnowledgeGapItem[];
      clusters: KnowledgeGapCluster[];
      counts: { open: number; resolved: number; dismissed: number };
    }>(`/api/admin/gaps?status=${status}&cluster_threshold=${clusterThreshold}`, {}, true),
  adminConvertGaps: (payload: {
    gap_ids: string[];
    category: string;
    question: string;
    answer: string;
    keywords: string[];
    variations: string[];
    source?: string;
  }) =>
    request<{ faq: FAQRecord; resolved_count: number; index_stats: IndexStats }>(
      '/api/admin/gaps/convert',
      { method: 'POST', body: JSON.stringify(payload) },
      true,
    ),
  adminDismissGaps: (gap_ids: string[]) =>
    request<{ dismissed_count: number }>(
      '/api/admin/gaps/dismiss',
      { method: 'POST', body: JSON.stringify({ gap_ids }) },
      true,
    ),
  adminDeleteGap: (id: string) =>
    request<{ deleted: boolean }>(`/api/admin/gaps/${id}`, { method: 'DELETE' }, true),

  // Analytics
  adminAnalytics: (days = 30) =>
    request<{ days: number; analytics: AnalyticsData }>(`/api/admin/analytics?days=${days}`, {}, true),

  // Settings
  adminGetSettings: () =>
    request<{ settings: AdminSettings; index_stats: IndexStats }>('/api/admin/settings', {}, true),
  adminUpdateSettings: (updates: Partial<AdminSettings>) =>
    request<{ settings: AdminSettings }>(
      '/api/admin/settings',
      { method: 'PUT', body: JSON.stringify(updates) },
      true,
    ),

  // Playground
  playgroundCompare: (payload: {
    query: string;
    threshold: number;
    top_k: number;
    enable_spellcheck: boolean;
    enable_abbreviations: boolean;
  }) =>
    request<PlaygroundCompareResponse>(
      '/api/admin/playground/compare',
      { method: 'POST', body: JSON.stringify(payload) },
      true,
    ),
  playgroundListEvalCases: () => request<{ cases: EvalCase[] }>('/api/admin/playground/eval-cases', {}, true),
  playgroundAddEvalCase: (payload: {
    query: string;
    expected_faq_id: string | null;
    should_match: boolean;
    language?: string;
    tag?: string;
  }) =>
    request<{ case: EvalCase }>(
      '/api/admin/playground/eval-cases',
      { method: 'POST', body: JSON.stringify(payload) },
      true,
    ),
  playgroundDeleteEvalCase: (id: string) =>
    request<{ deleted: boolean }>(`/api/admin/playground/eval-cases/${id}`, { method: 'DELETE' }, true),
  playgroundEvaluate: (threshold?: number) =>
    request<EvalRunResponse>(
      '/api/admin/playground/evaluate',
      { method: 'POST', body: JSON.stringify({ threshold: threshold ?? null }) },
      true,
    ),
};
