import { LocalSource } from '../components/LocalSource';
import { useEffect, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  ArrowRight, ArrowUp, ArrowUpRight, Award, BookOpen, BriefcaseBusiness, Building2,
  ChevronDown, FileCheck2, Globe2, GraduationCap, Landmark, LibraryBig, LoaderCircle,
  Menu, MessageCircle, Moon, Plus, ShieldCheck, Sparkles, Sun, Users, X,
} from 'lucide-react';
import { QuillLogo } from '../components/QuillLogo';
import { MarkdownContent } from '../components/MarkdownContent';
import { AnswerIntelligencePanel } from '../components/AnswerIntelligencePanel';
import { useTheme } from '../context/ThemeContext';
import { publicDemo } from '../lib/publicDemo';
import { ApiError, api } from '../lib/api';
import { suggestFaqs } from '../lib/suggestions';

const icons = [GraduationCap, BookOpen, FileCheck2, Award, BriefcaseBusiness, Building2, Landmark, Users];
const languages = {
  en: ['English', 'Ask about admissions, scholarships, campus life…', 'Ask a question…'],
  hi: ['हिन्दी', 'प्रवेश, छात्रवृत्ति या परिसर के बारे में पूछें…', 'अपना सवाल पूछें…'],
  gu: ['ગુજરાતી', 'પ્રવેશ, શિષ્યવૃત્તિ કે કેમ્પસ વિશે પૂછો…', 'તમારો પ્રશ્ન પૂછો…'],
};
const shortcutLabels = {
  en: ['Admission dates', 'Scholarship renewal', 'Campus Wi-Fi'],
  hi: ['प्रवेश की तारीख', 'छात्रवृत्ति नवीनीकरण', 'कैंपस वाईफाई'],
  gu: ['પ્રવેશની તારીખ', 'શિષ્યવૃત્તિ રિન્યૂઅલ', 'કેમ્પસ વાઈફાઈ'],
};
const examples = {
  en: ['When can I apply for admission?', 'How can I renew my scholarship?', 'How do I connect to campus Wi-Fi?'],
  hi: ['प्रवेश कब शुरू होते हैं?', 'छात्रवृत्ति जारी रखने के लिए कितना सीजीपीए चाहिए?', 'हॉस्टल में वाईफाई कैसे कनेक्ट करें?'],
  gu: ['પ્રવેશ ક્યારે શરૂ થાય છે?', 'સ્કોલરશિપ રિન્યૂ કરવા માટે કેટલો સીજીપીએ જરૂરી છે?', 'કેમ્પસમાં વાઈફાઈ કેવી રીતે જોડવું?'],
};
type Overview = Awaited<ReturnType<typeof api.explorerOverview>>;
type Result = Awaited<ReturnType<typeof api.demoQuery>>;

export function LandingPage() {
  const { theme, toggleTheme } = useTheme();
  const [data, setData] = useState<Overview>();
  const [offline, setOffline] = useState(false);
  const [followUp, setFollowUp] = useState('');
  const [params] = useSearchParams();
  const [draft, setDraft] = useState(() => publicDemo ? params.get('q')?.slice(0, 2000) ?? '' : '');
  const [language, setLanguage] = useState<keyof typeof languages>('en');
  const [multi, setMulti] = useState(true);
  const [context, setContext] = useState<{ previous_faq_id: string; previous_question: string }>();
  const [result, setResult] = useState<Result>();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [menu, setMenu] = useState(false);
  const [focused, setFocused] = useState(false);
  const input = useRef<HTMLTextAreaElement>(null);
  const answer = useRef<HTMLDivElement>(null);
  const campus = !data || data.faqs.some(f => f.id === 'adm-02' && f.is_demo);
  const prompts = !data ? [] : campus ? examples[language] : data?.popular_faqs.slice(0, 3).map(f => f.question);
  const suggestions = focused && data ? suggestFaqs(draft, data.faqs) : [];

  useEffect(() => {
    api.explorerOverview().then(setData).catch(() => setOffline(true));
    api.publicSettings().then(s => setMulti(s.enable_multilingual)).catch(() => setMulti(false));
    function shortcut(e: KeyboardEvent) {
      if (e.key === 'Escape') { setMenu(false); setFocused(false); }
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        input.current?.focus();
      }
    }
    window.addEventListener('keydown', shortcut);
    return () => window.removeEventListener('keydown', shortcut);
  }, []);

  useEffect(() => {
    if (result || error) answer.current?.scrollIntoView({block: 'start'});
  }, [result, error]);

  async function ask(question: string) {
    const query = question.trim();
    if (!query || busy) return;
    setFocused(false);
    setBusy(true);
    setError('');
    setDraft(query);
    try {
      const previous = result?.intelligence.matched_faq ? {
        previous_faq_id: result.intelligence.matched_faq.id,
        previous_question: result.query,
      } : undefined;
      const response = await api.demoQuery(query, previous);
      setContext(previous);
      setResult(response);
      const detected = response.intelligence.nlp_trace.detected_language;
      if (multi && (detected === 'en' || detected === 'hi' || detected === 'gu')) setLanguage(detected);
      setFollowUp('');
    } catch (error) {
      setError(error instanceof ApiError && error.status === 429
        ? 'Quill is answering other questions. Please try again shortly.'
        : 'Unable to reach Quill. Please try again.');
    } finally {
      setBusy(false);
    }
  }

  return <div className="home">
    <header className="home-header">
      <div className="home-bar">
        <Link to="/" aria-label="Quill home"><QuillLogo /></Link>
        <nav className={menu ? 'expanded' : ''}>
          <Link to="/" aria-current="page" onClick={() => setMenu(false)}>Home</Link>
          {!publicDemo && <Link to="/chat"><MessageCircle size={17}/>AI Chat</Link>}
          <Link to="/explorer"><LibraryBig size={17}/>FAQ Library</Link>
        </nav>
        <div className="home-actions">
          <button className="theme-switch" onClick={toggleTheme} aria-label="Toggle theme">
            {theme === 'light' ? <Moon size={19}/> : <Sun size={19}/>}
          </button>
          {!publicDemo && <Link to="/admin/knowledge" className="admin-link"><ShieldCheck size={17}/>Admin</Link>}
          <button className="mobile-nav" aria-label="Toggle navigation" aria-expanded={menu} onClick={() => setMenu(!menu)}>
            {menu ? <X/> : <Menu/>}
          </button>
        </div>
      </div>
    </header>
    <main>
      <section className="campus">
        <div className="hero-inner">
          <div className="hero-label"><Sparkles size={16} fill="currentColor"/> {campus ? 'AI campus assistant' : 'AI knowledge assistant'}</div>
          <h1>How can I <em>help you?</em></h1>
          <p>{campus ? 'Get instant answers to your university questions.' : 'Find answers from your FAQ library.'}</p>
          <form className="ask-box" onSubmit={e => {e.preventDefault(); ask(draft);}}
            onBlur={e => {if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false);}}>
            <textarea ref={input} rows={2} aria-label="Ask Quill" maxLength={2000} value={draft}
              readOnly={busy} placeholder={languages[language][campus ? 1 : 2]} onFocus={() => setFocused(true)}
              onChange={e => {setDraft(e.target.value); setFocused(true);}}
              onKeyDown={e => {
                if(e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault(); ask(draft);
                }
              }}/>
            <div className="ask-controls">
              <label className="language"><Globe2 size={16}/>{languages[language][0]}{multi && <ChevronDown size={14}/>}
                <select aria-label="Question language" disabled={!multi} value={language}
                  onChange={e => setLanguage(e.target.value as keyof typeof languages)}>
                  {Object.entries(languages).map(([id, labels]) => <option key={id} value={id}>{labels[0]}</option>)}
                </select>
              </label>
              <button type="submit" aria-label="Ask Quill" className="ask-submit" disabled={busy}
                onClick={() => {if (!draft.trim()) input.current?.focus();}}>
                {busy ? <LoaderCircle className="animate-spin" size={20}/> : <ArrowUp size={22}/>}
              </button>
            </div>
            {suggestions.length > 0 && !busy && <div className="quick-results">
              {suggestions.map(f => <button key={f.id} type="button" onClick={() => ask(f.question)}>{f.question}<ArrowUpRight size={16}/></button>)}
            </div>}
          </form>
          <div className="try-row">
            {prompts?.map((q, index) => <button disabled={busy} key={q} onClick={() => ask(q)} title={q}>
              <span>{campus ? shortcutLabels[language][index] : q}</span><ArrowUpRight size={14}/>
            </button>)}
          </div>
        </div>
      </section>
      <div className="home-content">
        <div ref={answer} aria-live="polite">
          {error && <p className="my-6 text-red-500">{error}</p>}
          {result && <section className="answer-box surface-card animate-fade-slide">
            <div className="flex justify-between items-start gap-4">
              <h2>{result.query}</h2>
              <button aria-label="Close answer" disabled={busy} onClick={() => {setFollowUp('');setResult(undefined);setDraft('');input.current?.focus();}}><X size={20}/></button>
            </div>
            <p className="my-3 text-sm text-[var(--accent-ink)]">{result.intelligence.matched_faq?.category ?? 'No reliable match'}{result.intelligence.matched_faq?.is_demo && ' · Sample FAQ'}</p>
            <MarkdownContent content={result.answer}/>
            <LocalSource info={result.intelligence}/>
            <AnswerIntelligencePanel intelligence={result.intelligence} onSelectRelated={ask}/>
            {result.matched && <form className="chat-composer flex gap-2 mt-5 items-center" onSubmit={e => {e.preventDefault(); ask(followUp);}}>
              <input className="flex-1 min-w-0 px-3 focus:outline-none" aria-label="Ask a follow-up" placeholder={language === 'hi' ? 'इस बारे में और पूछें…' : language === 'gu' ? 'આ વિશે વધુ પૂછો…' : 'Ask a follow-up…'} maxLength={2000}
                value={followUp} disabled={busy} onChange={e => setFollowUp(e.target.value)}/>
              <button className="ask-submit disabled:opacity-60" disabled={busy || !followUp.trim()} aria-label="Send follow-up">
                {busy ? <LoaderCircle className="animate-spin" size={18}/> : <ArrowUp size={18}/>}
              </button>
            </form>}
            {!publicDemo && <Link className="blue-link mt-5" state={context} to={'/chat?q=' + encodeURIComponent(result.query)}>Continue in chat <ArrowRight size={16}/></Link>}
          </section>}
        </div>
        <section className="topic-section">
          <div className="section-title"><h2>Explore topics</h2><Link className="blue-link" to="/explorer">View all FAQs <ArrowRight size={16}/></Link></div>
          {offline && <p role="alert">The library is offline. <button className="blue-link" onClick={() => window.location.reload()}>Retry</button></p>}
          <div className="topic-grid">
            {!data && !offline && icons.map((_, i) => <div className="topic-card animate-pulse" key={i}/>)}
            {data?.categories.map((c,i) => {
              const Icon = icons[i % icons.length];
              return <Link className="topic-card" key={c.name} to={'/explorer?category=' + encodeURIComponent(c.name)}>
                <span className="topic-icon"><Icon size={24} strokeWidth={1.8}/></span>
                <span><strong>{c.name}</strong><small>{c.faq_count} {c.faq_count === 1 ? 'question' : 'questions'}</small></span>
                <ArrowUpRight size={17} className="topic-arrow"/>
              </Link>;
            })}
          </div>
        </section>
        {!!data?.popular_faqs.length && <section className="popular">
          <h2>Popular questions</h2>
          {data.popular_faqs.map(f => <details key={f.id}>
            <summary>{f.question}<Plus size={18}/></summary>
            <MarkdownContent content={f.answer}/>
            {publicDemo ? <button className="blue-link my-4" disabled={busy} onClick={() => ask(f.question)}>Ask Quill <ArrowRight size={15}/></button> : <Link className="blue-link my-4" to={'/chat?q=' + encodeURIComponent(f.question)}>Open in chat <ArrowRight size={15}/></Link>}
          </details>)}
        </section>}
        <footer><QuillLogo/>{data?.faqs.some(f => f.is_demo) && <span>Includes sample FAQs for demonstration</span>}{!publicDemo && <Link to="/settings">Settings</Link>}</footer>
      </div>
    </main>
  </div>;
}
