import { Cpu } from 'lucide-react';
import type { AnswerIntelligence } from '../types';
import { MarkdownContent } from './MarkdownContent';

export function LocalSource({ info }: { info?: AnswerIntelligence | null }) {
  if (!info?.source_answer) return null;
  const lang = info.nlp_trace.detected_language;
  const view = lang === 'hi' ? 'मूल जवाब देखें' : lang === 'gu' ? 'મૂળ જવાબ જુઓ' : 'View original FAQ';
  return <details className="mt-4 text-[var(--ink-secondary)]">
    <summary className="cursor-pointer text-xs">
      <Cpu size={14} className="inline mx-1"/> FAQ · {view}
    </summary>
    <div className="mt-3 rounded-xl p-4 bg-[var(--bg-muted)]">
      {info.resolved_question && <p className="text-sm mb-3">Search topic “{info.resolved_question}”</p>}
      <MarkdownContent content={info.source_answer || ''}/>
    </div>
  </details>;
}
