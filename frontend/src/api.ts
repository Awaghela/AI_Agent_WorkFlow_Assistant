export type AgentStep = {
  name: string;
  detail: string;
};

export type AgentResponse = {
  answer: string;
  query_type: string;
  root_cause: string | null;
  affected_workflows: string[];
  recommended_fix: string | null;
  confidence: number;
  sources: string[];
  agent_steps: AgentStep[];
  raw_context?: string | null;
};

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000';

export async function askAgent(question: string): Promise<AgentResponse> {
  const response = await fetch(`${API_BASE}/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || 'Failed to ask agent');
  }

  return response.json();
}

export async function fetchWorkflows(): Promise<string[]> {
  const response = await fetch(`${API_BASE}/workflows`);
  if (!response.ok) return [];
  return response.json();
}
