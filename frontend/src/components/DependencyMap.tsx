import { Network } from 'lucide-react';

const edges = [
  ['orders_raw', 'customer_metrics'],
  ['orders_raw', 'daily_revenue'],
  ['orders_raw', 'marketing_attribution'],
  ['payments_daily', 'daily_revenue'],
  ['customer_metrics', 'churn_model_features'],
];

export function DependencyMap() {
  return (
    <section className="dependency-card">
      <h3><Network size={18} /> Dependency Snapshot</h3>
      <div className="edge-list">
        {edges.map(([from, to]) => (
          <div className="edge" key={`${from}-${to}`}>
            <span>{from}</span>
            <b>→</b>
            <span>{to}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
