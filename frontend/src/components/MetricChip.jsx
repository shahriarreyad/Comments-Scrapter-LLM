export default function MetricChip({ label, value, accent = 'cyan' }) {
  const toneMap = {
    cyan: 'from-cyan-400/20 to-sky-500/10 text-cyan-100 border-cyan-400/20',
    violet: 'from-violet-400/20 to-fuchsia-500/10 text-violet-100 border-violet-400/20',
    emerald: 'from-emerald-400/20 to-lime-500/10 text-emerald-100 border-emerald-400/20',
    rose: 'from-rose-400/20 to-pink-500/10 text-rose-100 border-rose-400/20',
    amber: 'from-amber-400/20 to-yellow-500/10 text-amber-100 border-amber-400/20',
    blue: 'from-blue-400/20 to-indigo-500/10 text-blue-100 border-blue-400/20',
    slate: 'from-slate-400/10 to-slate-700/20 text-slate-100 border-slate-400/20'
  };

  return (
    <article className={`rounded-lg border bg-gradient-to-br ${toneMap[accent] || toneMap.cyan} p-4 shadow-lg shadow-slate-950/20`}>
      <p className="text-xs uppercase tracking-[0.22em] text-slate-300">{label}</p>
      <p className="mt-2 break-words text-2xl font-semibold leading-tight text-white">{value}</p>
    </article>
  );
}
