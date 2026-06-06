type Props = {
  workflows: string[];
  onSelect: (question: string) => void;
};

export function WorkflowSidebar({ workflows, onSelect }: Props) {
  return (
    <aside className="sidebar">
      <div className="brand-block">
        <div className="logo-dot">AI</div>
        <div>
          <h1>Workflow Agent</h1>
          <p>Data pipeline intelligence</p>
        </div>
      </div>

      <section className="side-card">
        <h2>Demo Workflows</h2>
        <div className="workflow-list">
          {workflows.map((workflow) => (
            <button
              key={workflow}
              className="workflow-pill"
              onClick={() => onSelect(`Summarize ${workflow}`)}
            >
              {workflow}
            </button>
          ))}
        </div>
      </section>

      <section className="side-card muted-card">
        <h2>MVP Data</h2>
        <p>Workflow docs, logs, incidents, dependencies, and validation rules are seeded into PostgreSQL.</p>
      </section>
    </aside>
  );
}
