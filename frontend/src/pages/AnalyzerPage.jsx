import { useState } from 'react';
import GlassCard from '../components/GlassCard';
import MetricChip from '../components/MetricChip';
import { analyzePost, loadSamplePosts } from '../services/api';

export default function AnalyzerPage() {
  const [text, setText] = useState('');
  const [comments, setComments] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleAnalyze = async () => {
    if (!text.trim()) {
      setError('Please enter a post text to analyze.');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const mergedText = [text.trim(), comments.trim() ? `Comments:\n${comments.trim()}` : '']
        .filter(Boolean)
        .join('\n\n');
      const payload = { post_id: `frontend-${Date.now()}`, text: mergedText };
      const data = await analyzePost(payload);
      setResult(data);
    } catch (err) {
      setError(err.message || 'Unexpected analysis error');
    } finally {
      setLoading(false);
    }
  };

  const handleSample = async () => {
    setLoading(true);
    setError('');
    try {
      const sample = await loadSamplePosts();
      const first = sample.posts?.[0];
      if (first) {
        setText(first.summary || first.text || '');
        setComments((first.comments || []).join(' \n'));
        setResult(first);
      }
    } catch (err) {
      setError(err.message || 'Unable to load sample');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setText('');
    setComments('');
    setResult(null);
    setError('');
  };

  return (
    <div className="space-y-8">
      <GlassCard title="Post Analyzer" subtitle="Analyze a post with local NLP first, then escalate only when the smart router finds complex signals.">
        <div className="grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
          <div className="space-y-4">
            <label className="block text-sm text-slate-200">Post Text</label>
            <textarea value={text} onChange={(e) => setText(e.target.value)} rows={7} className="w-full rounded-lg border border-white/10 bg-slate-950/70 p-4 text-slate-100 outline-none ring-0 transition focus:border-cyan-400/60" placeholder="Paste a post or article snippet..." />

            <label className="block text-sm text-slate-200">Comments</label>
            <textarea value={comments} onChange={(e) => setComments(e.target.value)} rows={5} className="w-full rounded-lg border border-white/10 bg-slate-950/70 p-4 text-slate-100 outline-none transition focus:border-cyan-400/60" placeholder="Add comments or reactions to enrich the analysis." />

            <div className="flex flex-wrap gap-3">
              <button onClick={handleAnalyze} disabled={loading} className="rounded-md bg-cyan-400 px-5 py-3 font-semibold text-slate-950 transition hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-70">{loading ? 'Analyzing...' : 'Analyze'}</button>
              <button onClick={handleClear} className="rounded-md border border-white/10 bg-white/5 px-5 py-3 font-semibold text-slate-100 transition hover:bg-white/10">Clear</button>
              <button onClick={handleSample} className="rounded-md border border-emerald-400/25 bg-emerald-400/10 px-5 py-3 font-semibold text-emerald-100 transition hover:bg-emerald-400/20">Load Sample</button>
            </div>
            {error ? <p className="rounded-lg border border-rose-400/30 bg-rose-500/10 p-3 text-sm text-rose-100">{error}</p> : null}
          </div>

          <section className="rounded-lg border border-white/10 bg-slate-950/40 p-5">
            <p className="text-xs uppercase tracking-[0.22em] text-cyan-200">Quick Intelligence</p>
            {!result ? (
              <p className="mt-3 text-slate-300">Run an analysis to populate risk, urgency, impact, and routing signals.</p>
            ) : (
              <div className="mt-4 grid gap-4 sm:grid-cols-2 xl:grid-cols-1">
                <MetricChip label="Risk Level" value={result.risk_level || 'LOW'} accent={riskAccent(result.risk_level)} />
                <MetricChip label="Urgency" value={scoreLabel(result.urgency_score, result.urgency_label)} accent={scoreAccent(result.urgency_score)} />
                <MetricChip label="Impact" value={scoreLabel(result.impact_score, result.impact_label)} accent="emerald" />
                <MetricChip label="Route" value={result.route || 'NLP_ONLY'} accent={result.llm_required ? 'violet' : 'cyan'} />
              </div>
            )}
          </section>
        </div>
      </GlassCard>

      {result && (
        <div className="grid gap-6 xl:grid-cols-2">
          <GlassCard title="Intelligence Brief" subtitle="AI-ready insight generated from NLP scores, trend history, and routing context.">
            <div className="space-y-4">
              <InfoBlock label="Summary" value={result.summary} />
              <InfoBlock label="AI Insight" value={result.insight} />
              <InfoBlock label="Recommendation" value={result.recommendation || result.recommendations} />
              {result.trend ? <InfoBlock label="Trend Detection" value={result.trend.summary} /> : null}
            </div>
          </GlassCard>

          <GlassCard title="Analyzer Output" subtitle="Core NLP labels plus V2 intelligence fields.">
            <div className="grid gap-4 md:grid-cols-2">
              <MetricChip label="Language" value={result.language || 'unknown'} accent="cyan" />
              <MetricChip label="Sentiment" value={result.sentiment || 'neutral'} accent={sentimentAccent(result.sentiment)} />
              <MetricChip label="Emotion" value={result.emotion || 'neutral'} accent="blue" />
              <MetricChip label="Topic" value={result.topic || 'general'} accent="emerald" />
              <MetricChip label="Intent" value={result.intent || 'statement'} accent="violet" />
              <MetricChip label="Complaint Type" value={result.complaint_type || 'None'} accent={result.complaint_type ? 'amber' : 'slate'} />
            </div>
          </GlassCard>

          <GlassCard title="Risk And Scores" subtitle="Explainable operational scoring for moderation and community response.">
            <div className="grid gap-4 md:grid-cols-2">
              <MetricChip label="Risk Score" value={`${numberOrZero(result.risk_score)}/100`} accent={riskAccent(result.risk_level)} />
              <MetricChip label="Urgency Score" value={`${numberOrZero(result.urgency_score)}/100`} accent={scoreAccent(result.urgency_score)} />
              <MetricChip label="Impact Score" value={`${numberOrZero(result.impact_score)}/100`} accent="emerald" />
              <MetricChip label="Confidence" value={formatConfidence(result.confidence)} accent="cyan" />
            </div>
            <div className="mt-5 flex flex-wrap gap-2">
              {(result.risk_factors?.length ? result.risk_factors : ['no_risk_factor']).map((item) => (
                <span key={item} className="rounded-md border border-white/10 bg-white/5 px-3 py-2 text-xs uppercase tracking-[0.16em] text-slate-200">{humanize(item)}</span>
              ))}
            </div>
          </GlassCard>

          <GlassCard title="Smart Router" subtitle="The router targets local NLP for clear cases and LLM review for ambiguity or complex language.">
            <div className="grid gap-4 md:grid-cols-2">
              <MetricChip label="Need LLM" value={result.llm_required ? 'YES' : 'NO'} accent={result.llm_required ? 'violet' : 'emerald'} />
              <MetricChip label="Routing Score" value={`${numberOrZero(result.routing_score)}/100`} accent={result.llm_required ? 'violet' : 'cyan'} />
              <MetricChip label="Provider" value={result.llm_provider || 'NLP_ONLY'} accent="blue" />
              <MetricChip label="Model" value={result.model || 'Local NLP'} accent="slate" />
            </div>
            <div className="mt-5 space-y-3">
              <p className="text-sm text-slate-300">Routing reasons</p>
              <div className="flex flex-wrap gap-2">
                {(result.routing_reasons || []).map((item) => (
                  <span key={item} className="rounded-md border border-cyan-400/20 bg-cyan-400/10 px-3 py-2 text-xs uppercase tracking-[0.16em] text-cyan-100">{humanize(item)}</span>
                ))}
              </div>
            </div>
            <SignalGrid signals={result.routing_signals} />
          </GlassCard>

          <GlassCard title="Entity Intelligence" subtitle="Mention-level brand and organization intelligence from stored analyses.">
            <EntityTable rows={result.entity_intelligence} entities={result.entities} />
          </GlassCard>

          <GlassCard title="Raw JSON Response" subtitle="Full backend payload for project defense and debugging.">
            <JSONViewer data={result} />
          </GlassCard>
        </div>
      )}
    </div>
  );
}

function InfoBlock({ label, value }) {
  return (
    <article className="rounded-lg border border-white/10 bg-slate-950/50 p-4">
      <p className="text-xs uppercase tracking-[0.22em] text-slate-300">{label}</p>
      <p className="mt-2 text-sm leading-6 text-slate-100">{value || 'No data available.'}</p>
    </article>
  );
}

function SignalGrid({ signals }) {
  const entries = Object.entries(signals || {});
  if (!entries.length) return null;
  return (
    <div className="mt-5 grid gap-2 sm:grid-cols-2">
      {entries.map(([key, value]) => (
        <div key={key} className="flex items-center justify-between rounded-md border border-white/10 bg-white/5 px-3 py-2 text-sm">
          <span className="text-slate-300">{humanize(key)}</span>
          <span className={value ? 'font-semibold text-amber-200' : 'text-emerald-200'}>{value ? 'Detected' : 'Clear'}</span>
        </div>
      ))}
    </div>
  );
}

function EntityTable({ rows, entities }) {
  const data = rows?.length
    ? rows
    : (entities || []).map((name) => ({ name, mentions: 1, positive: 0, negative: 0, mixed: 0, complaints: 0 }));

  if (!data.length) {
    return <p className="text-slate-300">No entity detected in this post.</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full text-left text-sm">
        <thead className="text-xs uppercase tracking-[0.18em] text-slate-400">
          <tr>
            <th className="pb-3 pr-4">Entity</th>
            <th className="pb-3 pr-4">Mentions</th>
            <th className="pb-3 pr-4">Positive</th>
            <th className="pb-3 pr-4">Negative</th>
            <th className="pb-3">Complaints</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-white/10 text-slate-100">
          {data.map((item) => (
            <tr key={item.name}>
              <td className="py-3 pr-4 font-semibold">{item.name}</td>
              <td className="py-3 pr-4">{item.mentions || 0}</td>
              <td className="py-3 pr-4">{item.positive || 0}</td>
              <td className="py-3 pr-4">{item.negative || 0}</td>
              <td className="py-3">{item.complaints || 0}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function JSONViewer({ data }) {
  const [expanded, setExpanded] = useState(false);

  const copy = async () => {
    await navigator.clipboard.writeText(JSON.stringify(data, null, 2));
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-3">
        <button onClick={() => setExpanded((prev) => !prev)} className="rounded-md border border-white/10 bg-white/5 px-4 py-2 text-sm text-slate-100 hover:bg-white/10">{expanded ? 'Hide Raw JSON' : 'Show Raw JSON'}</button>
        <button onClick={copy} className="rounded-md border border-cyan-400/20 bg-cyan-400/10 px-4 py-2 text-sm text-cyan-100 hover:bg-cyan-400/20">Copy JSON</button>
      </div>
      {expanded ? <pre className="max-h-[380px] overflow-auto rounded-lg border border-white/10 bg-slate-950/80 p-4 text-xs text-emerald-100">{JSON.stringify(data, null, 2)}</pre> : <p className="text-sm text-slate-300">JSON viewer collapsed.</p>}
    </div>
  );
}

function riskAccent(level) {
  if (level === 'HIGH') return 'rose';
  if (level === 'MEDIUM') return 'amber';
  return 'emerald';
}

function scoreAccent(score) {
  if ((score || 0) >= 75) return 'rose';
  if ((score || 0) >= 45) return 'amber';
  return 'emerald';
}

function sentimentAccent(sentiment) {
  if (sentiment === 'negative') return 'rose';
  if (sentiment === 'mixed') return 'amber';
  if (sentiment === 'positive') return 'emerald';
  return 'slate';
}

function scoreLabel(score, label) {
  return typeof score === 'number' ? `${score} ${label || ''}`.trim() : label || 'N/A';
}

function numberOrZero(value) {
  return typeof value === 'number' ? value : 0;
}

function formatConfidence(value) {
  if (typeof value !== 'number') return 'N/A';
  return value <= 1 ? `${Math.round(value * 100)}%` : `${Math.round(value)}%`;
}

function humanize(value) {
  return String(value || '').replaceAll('_', ' ');
}
