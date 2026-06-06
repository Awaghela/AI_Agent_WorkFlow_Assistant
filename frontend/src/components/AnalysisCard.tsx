import { AlertTriangle, CheckCircle2, Database, Wrench } from 'lucide-react';
import type { AgentResponse } from '../api';

type Props = {
  response: AgentResponse | null;
  error: string | null;
};

function ConfidenceBar({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  return (
    <div className="confidence-wrap">
      <div className="confidence-label"><span>Confidence</span><strong>{pct}%</strong></div>
      <div className="confidence-track"><div style={{ width: `${pct}%` }} /></div>
    </div>
  );
}

export function AnalysisCard({ response, error }: Props) {
  if (error) {
    return <section className="analysis-card error-card"><AlertTriangle /> {error}</section>;
  }

  if (!response) {
    return (
      <section className="analysis-card empty-state">
        <Database size={36} />
        <h3>No analysis yet</h3>
        <p>Ask a question to see structured root cause, affected workflows, fixes, sources, and agent steps.</p>
      </section>
    );
  }

  return (
    <section className="analysis-card">
      <div className="card-header">
        <div>
          <span className="tag">{response.query_type}</span>
          <h3>Structured Analysis</h3>
        </div>
        <CheckCircle2 className="success-icon" />
      </div>

      <div className="answer-box">{response.answer}</div>

      <div className="grid-two">
        <div className="info-block">
          <h4><AlertTriangle size={16} /> Root Cause</h4>
          <p>{response.root_cause || 'Not applicable for this query.'}</p>
        </div>
        <div className="info-block">
          <h4><Wrench size={16} /> Recommended Fix</h4>
          <p>{response.recommended_fix || 'No fix required.'}</p>
        </div>
      </div>

      <div className="info-block">
        <h4>Affected Workflows</h4>
        <div className="chip-row">
          {response.affected_workflows.length > 0
            ? response.affected_workflows.map((workflow) => <span key={workflow}>{workflow}</span>)
            : <span>None detected</span>}
        </div>
      </div>

      <ConfidenceBar value={response.confidence} />

      <div className="info-block">
        <h4>Sources</h4>
        <div className="chip-row source-row">
          {response.sources.map((source) => <span key={source}>{source}</span>)}
        </div>
      </div>
    </section>
  );
}
