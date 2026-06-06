import { useEffect, useState } from 'react';
import { askAgent, fetchWorkflows, type AgentResponse } from './api';
import { AgentTimeline } from './components/AgentTimeline';
import { AnalysisCard } from './components/AnalysisCard';
import { DependencyMap } from './components/DependencyMap';
import { QueryPanel } from './components/QueryPanel';
import { WorkflowSidebar } from './components/WorkflowSidebar';

const defaultWorkflows = [
  'orders_raw',
  'payments_daily',
  'users_cleaned',
  'customer_metrics',
  'daily_revenue',
  'churn_model_features',
  'marketing_attribution',
  'inventory_forecast',
];

export default function App() {
  const [question, setQuestion] = useState('Why did customer_metrics fail?');
  const [response, setResponse] = useState<AgentResponse | null>(null);
  const [workflows, setWorkflows] = useState<string[]>(defaultWorkflows);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchWorkflows().then((items) => {
      if (items.length) setWorkflows(items);
    });
  }, []);

  async function handleSubmit() {
    if (question.trim().length < 3) return;
    setLoading(true);
    setError(null);
    try {
      const result = await askAgent(question.trim());
      setResponse(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <WorkflowSidebar workflows={workflows} onSelect={setQuestion} />
      <main className="main-area">
        <QueryPanel
          question={question}
          loading={loading}
          onQuestionChange={setQuestion}
          onSubmit={handleSubmit}
        />
        <div className="dashboard-grid">
          <div className="left-column">
            <AnalysisCard response={response} error={error} />
            <AgentTimeline steps={response?.agent_steps ?? []} />
          </div>
          <DependencyMap />
        </div>
      </main>
    </div>
  );
}
