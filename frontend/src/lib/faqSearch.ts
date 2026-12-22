import type { AnswerIntelligence, Category, FAQRecord } from '../types';

type Language = 'en' | 'hi' | 'gu';
export type Dataset = {
  categories: Category[];
  faqs: FAQRecord[];
  topics: Record<string, string>;
  details: Record<string, Record<string, string>>;
  passages: Record<string, string[]>;
};

const stopwords = new Set('a an the i my we you your our do does is are on at in to for of and or get can could should how what when where why which please tell me it this that about will'.split(' '));
const expansions: Record<string, string> = { attn: 'attendance', sem: 'semester', req: 'required', renewal: 'renew', requirement: 'required', hw: 'how', ug: 'undergraduate', pg: 'postgraduate', wifi: 'wifi', hallticket: 'hall ticket' };
const unknownTopics = /\b(?:instagram|netflix|weather|forecast|recipe|cookies|pizza|harvard)\b|मौसम|रेसिपी|હવામાન|રેસીપી/u;
const normalize = (text: string) => text.normalize('NFKC').toLowerCase()
  .replace(/wi[ -]?fi/gu, 'wifi').replace(/\s+/gu, ' ').trim();
const asciiDigits = (text: string) => text.replace(/[०-९]/gu, c => String(c.charCodeAt(0) - 0x966))
  .replace(/[૦-૯]/gu, c => String(c.charCodeAt(0) - 0xae6));
const key = (text: string) => normalize(asciiDigits(text)).replace(/[.?!।]+$/u, '').trim();
const stem = (token: string) => token.length > 4 ? token.replace(/ies$/u, 'y').replace(/s$/u, '') : token;
const tokens = (text: string) => (key(text).replace(/\b(?:no objection|permission) certificate\b/gu, 'noc').match(/[\p{L}\p{M}\p{N}%]+/gu) ?? [])
  .flatMap(t => (expansions[t] ?? t).split(' ')).filter(t => !stopwords.has(t)).map(stem);

function withinOneEdit(a: string, b: string) {
  if (Math.abs(a.length - b.length) > 1) return false;
  if (a.length > b.length) [a, b] = [b, a];
  let i = 0;
  while (i < a.length && a[i] === b[i]) i++;
  return a.slice(i + (a.length === b.length ? 1 : 0)) === b.slice(i + 1);
}

export function makeFaqSearch(data: Dataset) {
  const faqs = [...data.faqs].sort((a, b) => a.category.localeCompare(b.category) || a.id.localeCompare(b.id));
  const records = new Map(faqs.map(f => [f.id, f]));
  const frequency = new Map<string, number>();
  const documents = faqs.flatMap(faq => {
    const phrases = [faq.question, ...faq.variations, faq.keywords.join(' ')];
    const words = new Set(phrases.flatMap(tokens));
    for (const word of words) frequency.set(word, (frequency.get(word) ?? 0) + 1);
    return phrases.map(phrase => ({ faq, phrase, tokens: tokens(phrase) }));
  });
  const vocab = [...frequency.keys()].filter(t => /^[a-z]{4,}$/u.test(t));
  const idf = (word: string) => 1 + Math.log((faqs.length + 1) / ((frequency.get(word) ?? 0) + 1));
  const vector = (words: string[]) => {
    const weights = new Map([...new Set(words)].map(word => [word, idf(word)]));
    const norm = Math.hypot(...weights.values()) || 1;
    return new Map([...weights].map(([word, weight]) => [word, weight / norm]));
  };
  const indexed = documents.map(doc => ({ ...doc, vector: vector(doc.tokens) }));
  const topicPatterns = Object.entries(data.topics).map(([id, pattern]) => [id, new RegExp(pattern, 'u')] as const);
  const details = (id: string, query: string) => {
    for (const [name, pattern] of Object.entries(data.details[id] ?? {})) {
      const match = new RegExp(pattern, 'u').exec(query);
      if (match) return name === 'tier' ? 'tier' + match[1] : name;
    }
  };
  const categories = data.categories.map(category => ({
    ...category, faq_count: faqs.filter(f => f.category === category.name).length,
  }));
  const popular = ['adm-02', 'sch-02', 'fac-02', 'aca-01', 'exm-01', 'int-02']
    .map(id => records.get(id)).filter((f): f is FAQRecord => Boolean(f));

  function ask(question: string, previous?: { previous_faq_id?: string; previous_question?: string }) {
    const start = performance.now();
    const query = key(question);
    const lang: Language = /[\u0a80-\u0aff]/u.test(question) ? 'gu' : /[\u0900-\u097f]/u.test(question) ? 'hi' : 'en';
    const languageName = { en: 'English', hi: 'Hindi', gu: 'Gujarati' }[lang];
    const original = tokens(question);
    const corrections: AnswerIntelligence['nlp_trace']['typo_corrections'] = [];
    const repaired = original.map(token => {
      if (frequency.has(token) || !/^[a-z]{4,}$/u.test(token)) return token;
      const alternatives = vocab.filter(word => withinOneEdit(token, word));
      if (alternatives.length !== 1) return token;
      corrections.push({ from: token, to: alternatives[0], similarity: 1 - 1 / Math.max(token.length, alternatives[0].length) });
      return alternatives[0];
    });
    const qVector = vector(repaired);
    const byFaq = new Map<string, { faq: FAQRecord; score: number; phrase: string; common: string[] }>();
    for (const doc of indexed) {
      const common = [...qVector.keys()].filter(token => doc.vector.has(token));
      const score = common.reduce((sum, token) => sum + qVector.get(token)! * doc.vector.get(token)!, 0);
      if (score > (byFaq.get(doc.faq.id)?.score ?? 0)) byFaq.set(doc.faq.id, { faq: doc.faq, score, phrase: doc.phrase, common });
    }
    const ranked = [...byFaq.values()].sort((a, b) => b.score - a.score);
    const exact = faqs.find(f => key(f.question) === query) ?? faqs.find(f => f.variations.some(v => key(v) === query));
    const explicit = topicPatterns.filter(([, pattern]) => pattern.test(query));
    const topicId = explicit.find(([id]) => details(id, query))?.[0] ?? explicit[0]?.[0];
    const prior = previous?.previous_faq_id ? records.get(previous.previous_faq_id) : undefined;
    const priorDetail = prior && details(prior.id, query);
    const shortFollowup = query.split(' ').length <= 9 && priorDetail &&
      (/^(?:and\b|what about|what if|how about|और |अगर |અને |જો )|भी|પણ/u.test(query)
        || /^(?:કેટલા દિવસ|कितने दिन|how many|how long)|device|डिवाइस|ડિવાઇસ|પાસવર્ડ/u.test(query));
    const contextual = !!prior && !!shortFollowup && (!topicId || topicId === prior.id);
    const best = ranked[0];
    const threshold = 0.42;
    const termCount = qVector.size;
    const meaningful = best && best.score >= threshold &&
      (best.common.length >= 2 || (termCount === 1 && best.score >= 0.56));
    const nativeDetail = topicId && details(topicId, query);
    const knownEnglish = topicId && ['fac-01', 'fac-02', 'adm-02', 'sch-02'].includes(topicId) &&
      nativeDetail && !/refund|cancel|reset|forgot|journal|fine|apply for|appeal/u.test(query);
    const routed = topicId && ((lang !== 'en' && nativeDetail) || knownEnglish)
      ? records.get(topicId) : undefined;
    const faq = exact ?? (unknownTopics.test(query) ? undefined
      : contextual ? prior : routed ?? (meaningful ? best.faq : undefined));
    const picked = faq ? byFaq.get(faq.id) : undefined;
    let detail = faq && details(faq.id, query);
    if (faq?.id === 'sch-02') {
      if (detail === 'backlog' && contextual && previous?.previous_question) {
        const previousTier = details(faq.id, key(previous.previous_question));
        if (previousTier?.startsWith('tier')) detail = previousTier.replace('tier', 'backlog');
      }
      if (detail === 'renew') detail = 'scholarship';
    }
    const sectionKeys = !detail ? [] : ({
      hours: ['weekday', 'sunday'], borrow: ['undergrad', 'graduate'], dates: ['fall', 'spring'],
      download: ['when', 'download'],
    } as Record<string, string[]>)[detail] ?? [detail];
    const localized = (!exact || lang !== 'en') && sectionKeys.map(v => data.passages[v]?.[{ en: 0, hi: 1, gu: 2 }[lang]])
      .filter(Boolean).join('\n\n');
    const score = exact ? 1 : picked?.score ?? best?.score ?? 0;
    const related = ranked.filter(item => item.faq.id !== faq?.id && item.score >= 0.25).slice(0, 4)
      .map(item => ({ faq_id: item.faq.id, question: item.faq.question, category: item.faq.category, semantic_score: item.score, hybrid_score: item.score, source: item.faq.source }));
    const unknown = {
      en: 'I couldn’t find a reliable answer in the FAQs. Try naming the campus topic or adding more detail.',
      hi: 'मुझे इस सवाल का भरोसेमंद जवाब नहीं मिला। कृपया विषय या कुछ और जानकारी जोड़ें।',
      gu: 'મને આ પ્રશ્નનો વિશ્વસનીય જવાબ મળ્યો નથી. કૃપા કરીને વિષય અથવા થોડી વધુ વિગતો ઉમેરો.',
    };
    const mode = exact ? 'exact_question' : contextual ? 'contextual_search' : routed && faq ? 'faq_topic' : 'tfidf_cosine';
    const intelligence: AnswerIntelligence = {
      matched: Boolean(faq), matched_faq: faq ?? null, semantic_score: score, keyword_score: (picked?.common.length ?? 0) / (termCount || 1),
      hybrid_score: score, threshold_applied: threshold, scoring_mode: mode, matching_keywords: picked?.common ?? [],
      matched_variation: picked?.phrase ?? null, related_questions: related, follow_up_suggestions: related,
      latency_ms: performance.now() - start, knowledge_source: faq?.source ?? 'No reliable FAQ match',
      source_answer: localized && faq ? faq.answer : undefined,
      resolved_question: contextual && faq ? faq.question : undefined,
      nlp_trace: {
        original_query: question, normalized_query: query, core_query: query, corrected_query: repaired.join(' '),
        expanded_query: repaired.join(' '), detected_language: lang, language_name: languageName,
        tokens: original, filtered_tokens: repaired, lemmas: repaired, stems: repaired, typo_corrections: corrections,
        expanded_abbreviations: [],
      },
    };
    return { query: question, answer: faq ? localized || faq.answer : unknown[lang], matched: Boolean(faq), intelligence };
  }

  return {
    ask,
    browse(params?: { category?: string; search?: string; semantic?: boolean }) {
      const query = key(params?.search ?? '');
      return {
        categories, popular_faqs: popular, total_faqs: faqs.length,
        faqs: faqs.filter(f => (!params?.category || params.category === 'All' || f.category === params.category)
          && (!query || [f.question, f.answer, ...f.keywords, ...f.variations].some(text => key(text).includes(query)))),
      };
    },
  };
}
