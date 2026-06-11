import { useState } from 'react';
import AnalyzerPage from './pages/AnalyzerPage';
import AnalyticsPage from './pages/AnalyticsPage';

export default function App() {
  const [tab, setTab] = useState('analyzer');

  return (
    <main className="min-h-screen px-4 py-8 text-slate-100 md:px-8 lg:px-10">
      <div className="mx-auto flex max-w-7xl flex-col gap-8">
        <header className="rounded-lg border border-white/10 bg-white/10 p-6 shadow-2xl shadow-slate-950/30 backdrop-blur-xl">
          <p className="text-sm uppercase tracking-[0.28em] text-cyan-200">News Scraper LLM</p>
          <div className="mt-3 flex flex-wrap items-end justify-between gap-4">
            <div>
              <h1 className="text-3xl font-semibold text-white md:text-4xl">Social Media Intelligence Engine</h1>
              <p className="mt-2 max-w-3xl text-slate-300">Hybrid NLP and AI routing for sentiment, risk, urgency, complaints, trends, and entity intelligence.</p>
            </div>
            <div className="rounded-lg border border-emerald-400/20 bg-emerald-400/10 px-4 py-3 text-sm text-emerald-100">FastAPI backend | React intelligence console</div>
          </div>
        </header>

        <nav className="flex flex-wrap gap-3 rounded-lg border border-white/10 bg-white/10 p-3 shadow-2xl shadow-slate-950/30 backdrop-blur-xl">
          <button onClick={() => setTab('analyzer')} className={`rounded-md px-4 py-3 text-sm font-semibold transition ${tab === 'analyzer' ? 'bg-cyan-400 text-slate-950' : 'bg-white/5 text-slate-100 hover:bg-white/10'}`}>Analyzer</button>
          <button onClick={() => setTab('analytics')} className={`rounded-md px-4 py-3 text-sm font-semibold transition ${tab === 'analytics' ? 'bg-cyan-400 text-slate-950' : 'bg-white/5 text-slate-100 hover:bg-white/10'}`}>Analytics</button>
        </nav>

        {tab === 'analyzer' ? <AnalyzerPage /> : <AnalyticsPage />}
      </div>
    </main>
  );
}
