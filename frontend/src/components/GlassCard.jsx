export default function GlassCard({ title, subtitle, children, className = '' }) {
  return (
    <section className={`rounded-lg border border-white/10 bg-white/10 shadow-2xl shadow-slate-950/30 backdrop-blur-xl ${className}`}>
      <div className="border-b border-white/10 px-6 py-4">
        <h3 className="text-xl font-semibold text-white">{title}</h3>
        {subtitle ? <p className="text-sm text-slate-300">{subtitle}</p> : null}
      </div>
      <div className="p-6">{children}</div>
    </section>
  );
}
