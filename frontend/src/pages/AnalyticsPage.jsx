import { useEffect, useMemo, useState } from 'react';
import GlassCard from '../components/GlassCard';
import MetricChip from '../components/MetricChip';
import { getStoredResults } from '../services/api';

export default function AnalyticsPage() {
  const [results, setResults] = useState([]);
  const [trends, setTrends] = useState([]);
  const [entities, setEntities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const data = await getStoredResults();
        if (active) {
          setResults(Array.isArray(data.results) ? data.results : []);
          setTrends(Array.isArray(data.trends) ? data.trends : []);
          setEntities(Array.isArray(data.entity_intelligence) ? data.entity_intelligence : []);
        }
      } catch (err) {
        if (active) setError(err.message || 'Unable to load analytics');
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => { active = false; };
  }, []);

  const totalPosts = results.length;
  const nlpOnly = results.filter((item) => isNlpOnly(item)).length;
  const llmUsed = results.filter((item) => isLlmRoute(item)).length;
  const nlpShare = totalPosts ? Math.round((nlpOnly / totalPosts) * 100) : 0;
  const llmShare = totalPosts ? Math.round((llmUsed / totalPosts) * 100) : 0;
  const avgConfidence = averagePercent(results.map((item) => item.confidence));
  const avgUrgency = averageNumber(results.map((item) => item.urgency_score));
  const avgImpact = averageNumber(results.map((item) => item.impact_score));

  const sentimentCounts = useSentimentCounts(results);
  const riskCounts = useDistribution(results, 'risk_level');
  const topicCounts = useDistribution(results, 'topic');
  const complaintCounts = useMemo(() => {
    const complaints = results.filter((item) => item.complaint_type);
    return distribution(complaints, 'complaint_type');
  }, [results]);

  const highRiskPosts = results.filter((item) => item.risk_level === 'HIGH').length;
  const urgentPosts = results.filter((item) => (item.urgency_score || 0) >= 75).length;
  const complaintPosts = results.filter((item) => item.complaint_type || item.intent === 'complaint').length;

  if (loading) {
    return (
      <GlassCard title="Social Media Intelligence Overview" subtitle="Loading analytics...">
        <p className="text-slate-300">Loading analytics...</p>
      </GlassCard>
    );
  }

  if (error) {
    return (
      <GlassCard title="Social Media Intelligence Overview" subtitle="Error loading data">
        <p className="text-rose-100">{error}</p>
      </GlassCard>
    );
  }

  return (
    <div className="space-y-8">
      <GlassCard title="Social Media Intelligence Overview" subtitle="Operational view of local NLP efficiency, safety risk, complaint categories, and detected trends.">
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
          <MetricChip label="Posts Analyzed" value={totalPosts} accent="cyan" />
          <MetricChip label="NLP Only" value={nlpOnly} accent="emerald" />
          <MetricChip label="LLM Required" value={llmUsed} accent="violet" />
          <MetricChip label="NLP Share" value={`${nlpShare}%`} accent="emerald" />
          <MetricChip label="Avg Confidence" value={`${avgConfidence}%`} accent="cyan" />
          <MetricChip label="Complaints" value={complaintPosts} accent="amber" />
        </div>
      </GlassCard>

      <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <GlassCard title="Smart Routing Efficiency" subtitle="The project story: most posts stay local, complex posts are escalated.">
          <div className="space-y-5">
            <ProgressRow label="Local NLP Processing" value={nlpOnly} total={totalPosts} accent="emerald" />
            <ProgressRow label="Advanced LLM Review" value={llmUsed} total={totalPosts} accent="violet" />
            <div className="rounded-lg border border-emerald-400/20 bg-emerald-400/10 p-4 text-sm text-emerald-100">
              {nlpShare}% of stored posts were handled locally. The router only escalated {llmShare}% for ambiguity, sarcasm, mixed sentiment, long text, or multi-topic signals.
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Risk And Community Scores" subtitle="Risk, urgency, and impact scores turn basic NLP labels into actionable intelligence.">
          <div className="grid gap-4 md:grid-cols-3">
            <MetricChip label="High Risk" value={highRiskPosts} accent="rose" />
            <MetricChip label="Urgent Posts" value={urgentPosts} accent="amber" />
            <MetricChip label="Avg Urgency" value={`${avgUrgency}/100`} accent={avgUrgency >= 75 ? 'rose' : avgUrgency >= 45 ? 'amber' : 'emerald'} />
            <MetricChip label="Avg Impact" value={`${avgImpact}/100`} accent="emerald" />
            <MetricChip label="Negative Posts" value={sentimentCounts.negative} accent="rose" />
            <MetricChip label="Mixed Posts" value={sentimentCounts.mixed} accent="amber" />
          </div>
        </GlassCard>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <GlassCard title="Audience Sentiment" subtitle="Positive, neutral, negative, and mixed public reaction.">
          <SentimentGrid data={sentimentCounts} />
        </GlassCard>

        <GlassCard title="Risk Distribution" subtitle="Moderation risk level across stored analyses.">
          <DistributionBars data={riskCounts} total={totalPosts} accent="rose" empty="No risk data available." />
        </GlassCard>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <GlassCard title="Most Discussed Topics" subtitle="Current topic distribution from stored JSON results.">
          <DistributionBars data={topicCounts} total={totalPosts} accent="cyan" empty="No topic data available." />
        </GlassCard>

        <GlassCard title="Complaint Categories" subtitle="Operational complaint buckets for teams to act on.">
          <DistributionBars data={complaintCounts} total={Math.max(complaintPosts, 1)} accent="amber" empty="No complaint categories detected." />
        </GlassCard>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.05fr_0.95fr]">
        <GlassCard title="Trend Detection" subtitle="Previous-vs-current comparison from stored analysis history.">
          <TrendList trends={trends} />
        </GlassCard>

        <GlassCard title="Entity Intelligence" subtitle="Brand and organization monitoring from mentions, sentiment, and complaints.">
          <EntityTable rows={entities} />
        </GlassCard>
      </div>
    </div>
  );
}

function SentimentGrid({ data }) {
  const total = data.positive + data.neutral + data.negative + data.mixed || 1;
  const rows = [
    ['Positive', data.positive, 'emerald'],
    ['Neutral', data.neutral, 'slate'],
    ['Negative', data.negative, 'rose'],
    ['Mixed', data.mixed, 'amber'],
  ];
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {rows.map(([label, value, accent]) => (
        <div key={label} className="rounded-lg border border-white/10 bg-slate-950/45 p-4">
          <div className="flex items-center justify-between gap-3">
            <p className="font-semibold text-slate-100">{label}</p>
            <p className={`text-sm ${accentText(accent)}`}>{Math.round((value / total) * 100)}%</p>
          </div>
          <p className="mt-2 text-2xl font-bold text-white">{value}</p>
        </div>
      ))}
    </div>
  );
}

function DistributionBars({ data, total, accent = 'cyan', empty }) {
  if (!data.length) return <p className="text-slate-400">{empty}</p>;
  return (
    <div className="space-y-3">
      {data.slice(0, 7).map((item) => {
        const pct = total ? Math.round((item.value / total) * 100) : 0;
        return (
          <div key={item.label} className="space-y-1">
            <div className="flex items-center justify-between gap-3 text-sm">
              <span className="font-medium capitalize text-slate-100">{item.label}</span>
              <span className="text-slate-300">{item.value} posts | {pct}%</span>
            </div>
            <div className="h-2 rounded-full bg-slate-800">
              <div className={`h-2 rounded-full ${barColor(accent)}`} style={{ width: `${pct}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}

function ProgressRow({ label, value, total, accent }) {
  const pct = total ? Math.round((value / total) * 100) : 0;
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between gap-3 text-sm">
        <span className="font-semibold text-slate-100">{label}</span>
        <span className={accentText(accent)}>{value} posts ({pct}%)</span>
      </div>
      <div className="h-3 rounded-full bg-slate-800">
        <div className={`h-3 rounded-full ${barColor(accent)}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

function TrendList({ trends }) {
  if (!trends?.length) return <p className="text-slate-300">No trend data available yet.</p>;
  return (
    <div className="space-y-3">
      {trends.slice(0, 6).map((item) => (
        <article key={item.topic} className="rounded-lg border border-white/10 bg-slate-950/45 p-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="font-semibold capitalize text-white">{item.topic}</p>
            <span className={`rounded-md border px-3 py-1 text-xs uppercase tracking-[0.16em] ${trendTone(item.direction)}`}>{item.direction}</span>
          </div>
          <p className="mt-2 text-sm text-slate-300">{item.summary}</p>
          <p className="mt-2 text-xs uppercase tracking-[0.18em] text-slate-500">Previous {item.previous_count} | Current {item.current_count}</p>
        </article>
      ))}
    </div>
  );
}

function EntityTable({ rows }) {
  if (!rows?.length) return <p className="text-slate-300">No entity intelligence available yet.</p>;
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
          {rows.slice(0, 8).map((item) => (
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

function useDistribution(items, key) {
  return useMemo(() => distribution(items, key), [items, key]);
}

function distribution(items, key) {
  const map = new Map();
  for (const item of items) {
    const label = item[key] || 'Unknown';
    map.set(label, (map.get(label) || 0) + 1);
  }
  return Array.from(map.entries())
    .map(([label, value]) => ({ label, value }))
    .sort((a, b) => b.value - a.value);
}

function useSentimentCounts(items) {
  return useMemo(() => {
    const counts = { positive: 0, neutral: 0, negative: 0, mixed: 0 };
    for (const item of items) {
      const sentiment = (item.sentiment || 'neutral').toLowerCase();
      if (sentiment === 'positive') counts.positive++;
      else if (sentiment === 'negative') counts.negative++;
      else if (sentiment === 'mixed') counts.mixed++;
      else counts.neutral++;
    }
    return counts;
  }, [items]);
}

function isNlpOnly(item) {
  return item.route === 'NLP_ONLY' || item.route === 'DONE' || item.llm_required === false;
}

function isLlmRoute(item) {
  return item.llm_required === true || item.route === 'SEND_TO_LLM' || item.route === 'SEND_TO_GEMINI';
}

function averagePercent(values) {
  const nums = values.filter((value) => typeof value === 'number');
  if (!nums.length) return 0;
  const avg = nums.reduce((sum, value) => sum + value, 0) / nums.length;
  return Math.round(avg <= 1 ? avg * 100 : avg);
}

function averageNumber(values) {
  const nums = values.filter((value) => typeof value === 'number');
  if (!nums.length) return 0;
  return Math.round(nums.reduce((sum, value) => sum + value, 0) / nums.length);
}

function barColor(accent) {
  const map = {
    cyan: 'bg-gradient-to-r from-cyan-400 to-blue-400',
    emerald: 'bg-gradient-to-r from-emerald-400 to-lime-400',
    violet: 'bg-gradient-to-r from-violet-400 to-fuchsia-400',
    rose: 'bg-gradient-to-r from-rose-400 to-red-400',
    amber: 'bg-gradient-to-r from-amber-300 to-orange-400',
  };
  return map[accent] || map.cyan;
}

function accentText(accent) {
  const map = {
    emerald: 'text-emerald-200',
    violet: 'text-violet-200',
    rose: 'text-rose-200',
    amber: 'text-amber-200',
    slate: 'text-slate-300',
  };
  return map[accent] || 'text-cyan-200';
}

function trendTone(direction) {
  if (direction === 'increased') return 'border-emerald-400/25 bg-emerald-400/10 text-emerald-100';
  if (direction === 'decreased') return 'border-rose-400/25 bg-rose-400/10 text-rose-100';
  return 'border-slate-400/20 bg-white/5 text-slate-200';
}
