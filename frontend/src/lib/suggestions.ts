import type { FAQRecord } from '../types';

const words = (text: string): string[] => text.normalize('NFKC').toLowerCase().match(/[\p{L}\p{M}\p{N}]+/gu) ?? [];
const common = new Set(['how', 'does', 'are', 'where', 'when', 'what', 'the', 'can', 'for', 'and', 'with', 'get', 'from', 'you', 'about']);

// Search the already loaded public FAQ list without sending partial drafts to the server.
export function suggestFaqs(input: string, records: FAQRecord[]) {
  const terms = [...new Set(words(input).filter(t => t.length >= 3 && !common.has(t)))];
  if (!terms.length || terms.length > 10) return [];
  return records.map(faq => {
    const title = words(faq.question);
    const aliases = words([...faq.keywords, ...faq.variations, faq.category].join(' '));
    let score = 0;
    for (const t of terms) {
      if (title.includes(t)) score += 4;
      else if (title.some(w => w.startsWith(t))) score += 3;
      else if (aliases.some(w => w.startsWith(t))) score += 1;
      else return { faq, score: 0 };
    }
    return { faq, score };
  }).filter(item => item.score > 0).sort((a, b) => b.score - a.score).slice(0, 3).map(item => item.faq);
}
