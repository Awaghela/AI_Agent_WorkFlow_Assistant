import { GitBranch } from 'lucide-react';
import type { AgentStep } from '../api';

type Props = {
  steps: AgentStep[];
};

export function AgentTimeline({ steps }: Props) {
  return (
    <section className="timeline-card">
      <h3><GitBranch size={18} /> Agent Execution Timeline</h3>
      {steps.length === 0 ? (
        <p className="muted">Agent steps will appear after analysis.</p>
      ) : (
        <div className="timeline">
          {steps.map((step, index) => (
            <div className="timeline-item" key={`${step.name}-${index}`}>
              <div className="step-index">{index + 1}</div>
              <div>
                <strong>{step.name}</strong>
                <p>{step.detail}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
