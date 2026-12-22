export interface Category {
  name: string;
  description: string;
  color: string;
  icon: string;
  display_order: number;
  faq_count?: number;
}

export interface FAQRecord {
  id: string;
  category: string;
  question: string;
  answer: string;
  keywords: string[];
  variations: string[];
  source: string;
  is_demo: boolean;
  is_verified: boolean;
  language: string;
  view_count: number;
  match_count: number;
  created_at: string;
  updated_at: string;
  search_semantic_score?: number;
  search_hybrid_score?: number;
}

export interface NLPTrace {
  original_query: string;
  normalized_query: string;
  core_query: string;
  corrected_query: string;
  expanded_query: string;
  detected_language: 'en' | 'hi' | 'gu' | string;
  language_name: string;
  tokens: string[];
  filtered_tokens: string[];
  lemmas: string[];
  stems: string[];
  typo_corrections: Array<{ from: string; to: string; similarity: number }>;
  expanded_abbreviations: Array<{ abbr: string; expanded: string }>;
  foreign_oov_tokens?: string[];
}

export interface RelatedQuestion {
  faq_id: string;
  question: string;
  category: string;
  semantic_score: number;
  hybrid_score: number;
  source?: string;
}

export interface FollowUpSuggestion {
  faq_id: string;
  question: string;
  category: string;
}

export interface AnswerIntelligence {
  localized_passage?: boolean;
  source_answer?: string;
  resolved_question?: string;
  matched: boolean;
  ambiguous?: boolean;
  disambiguation_options?: RelatedQuestion[];
  cross_encoder_score?: number | null;
  matched_faq: {
    id: string;
    question: string;
    category: string;
    source: string;
    is_demo: boolean;
    is_verified: boolean;
  } | null;
  semantic_score: number;
  keyword_score: number;
  hybrid_score: number;
  threshold_applied: number;
  scoring_mode: string;
  matching_keywords: string[];
  matched_variation: string | null;
  related_questions: RelatedQuestion[];
  follow_up_suggestions: FollowUpSuggestion[];
  latency_ms: number;
  knowledge_source: string;
  nlp_trace: NLPTrace;
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant';
  content: string;
  matched: boolean | null;
  matched_faq_id: string | null;
  matched_faq_question: string | null;
  matched_category: string | null;
  knowledge_source: string | null;
  semantic_score: number | null;
  keyword_score: number | null;
  hybrid_score: number | null;
  threshold_applied: number | null;
  latency_ms: number | null;
  detected_language: string | null;
  intelligence: AnswerIntelligence | null;
  feedback: 'up' | 'down' | null;
  feedback_note: string | null;
  feedback_at: string | null;
  created_at: string;
}

export interface ConversationSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count?: number;
  last_message?: string | null;
}

export interface ConversationDetail extends ConversationSummary {
  messages: ChatMessage[];
}

export interface PublicSettings {
  assistant_name: string;
  organization_name: string;
  similarity_threshold: number;
  enable_multilingual: boolean;
  active_pack: string;
  supported_languages: Array<{ code: string; label: string }>;
}

export interface AdminSettings {
  similarity_threshold: number;
  top_k_results: number;
  enable_spellcheck: boolean;
  enable_abbreviations: boolean;
  enable_multilingual: boolean;
  organization_name: string;
  assistant_name: string;
  active_pack: string;
}

export interface IndexStats {
  total_faqs?: number;
  total_passages?: number;
  cache_hits?: number;
  cache_misses?: number;
  rebuild_ms?: number;
  model_name?: string;
  embedding_dim?: number;
  last_indexed_at?: string;
}

export interface KnowledgeGapItem {
  id: string;
  question: string;
  normalized_question: string;
  detected_language: string;
  best_candidate_faq_id: string | null;
  best_candidate_question: string | null;
  best_score: number;
  threshold_applied: number;
  status: 'open' | 'resolved' | 'dismissed';
  resolved_faq_id: string | null;
  conversation_id: string | null;
  created_at: string;
  resolved_at: string | null;
}

export interface KnowledgeGapCluster {
  cluster_id: string;
  representative_question: string;
  count: number;
  languages: string[];
  avg_best_score: number;
  items: KnowledgeGapItem[];
}

export interface AnalyticsData {
  total_questions: number;
  matched_questions: number;
  unanswered_questions: number;
  match_rate: number | null;
  avg_semantic_score: number | null;
  avg_latency_ms: number | null;
  thumbs_up: number;
  thumbs_down: number;
  satisfaction_rate: number | null;
  open_knowledge_gaps: number;
  top_faqs: Array<{
    faq_id: string;
    question: string;
    category: string;
    count: number;
    avg_semantic_score: number;
  }>;
  popular_categories: Array<{
    category: string;
    count: number;
    avg_semantic_score: number;
  }>;
  volume_over_time: Array<{
    date: string;
    total: number;
    matched: number;
    unanswered: number;
    avg_latency_ms: number;
  }>;
  language_distribution: Array<{
    language: string;
    count: number;
  }>;
}

export interface PlaygroundCandidate {
  faq_id: string;
  category: string;
  question: string;
  answer: string;
  source: string;
  semantic_score: number;
  keyword_score: number;
  hybrid_score: number;
  matched_variation: string;
  matching_keywords: string[];
}

export interface PlaygroundCompareResponse {
  query: string;
  matched: boolean;
  ambiguous?: boolean;
  disambiguation_options?: RelatedQuestion[];
  cross_encoder_score?: number | null;
  best_match: PlaygroundCandidate | null;
  candidates: PlaygroundCandidate[];
  semantic_top: PlaygroundCandidate[];
  keyword_top: PlaygroundCandidate[];
  nlp_trace: NLPTrace;
  threshold_requested: number;
  threshold_applied: number;
  scoring_mode: string;
  latency_ms: number;
}

export interface EvalCase {
  id: string;
  query: string;
  expected_faq_id: string | null;
  should_match: boolean;
  language: string;
  tag: string;
  created_at: string;
}

export interface EvalRunResponse {
  threshold_used: number;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  accuracy: number;
  avg_latency_ms: number;
  total_batch_ms: number;
  results: Array<{
    id: string;
    query: string;
    tag: string;
    language: string;
    should_match: boolean;
    expected_faq_id: string | null;
    actual_matched: boolean;
    actual_faq_id: string | null;
    actual_question: string | null;
    semantic_score: number;
    keyword_score: number;
    hybrid_score: number;
    threshold_applied: number;
    latency_ms: number;
    passed: boolean;
  }>;
}

export interface FeedbackEntry {
  id: string;
  conversation_id: string;
  matched_faq_id: string | null;
  matched_faq_question: string | null;
  matched_category: string | null;
  semantic_score: number | null;
  hybrid_score: number | null;
  feedback: 'up' | 'down';
  feedback_note: string | null;
  feedback_at: string | null;
  user_question: string | null;
}
