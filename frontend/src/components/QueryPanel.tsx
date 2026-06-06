import { Send, Sparkles } from 'lucide-react';
import { FormEvent } from 'react';

const suggestions = [
  'Why did customer_metrics fail?',
  'What workflows depend on orders_raw?',
  'Give validation checks for daily_revenue',
  'Have we seen a similar schema mismatch before?',
  'Which upstream dependency caused churn_model_features to fail?',
];

type Props = {
  question: string;
  loading: boolean;
  onQuestionChange: (value: string) => void;
  onSubmit: () => void;
};

export function QueryPanel({ question, loading, onQuestionChange, onSubmit }: Props) {
  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <section className="query-card">
      <div className="hero-copy">
        <div className="eyebrow"><Sparkles size={16} /> LangGraph + Groq Agent</div>
        <h2>Ask your data workflows anything.</h2>
        <p>Analyze failures, trace dependencies, generate validation checks, and search incidents from one structured AI backend.</p>
      </div>

      <form onSubmit={handleSubmit} className="query-form">
        <textarea
          value={question}
          onChange={(event) => onQuestionChange(event.target.value)}
          placeholder="Example: Why did customer_metrics fail?"
        />
        <button type="submit" disabled={loading || question.trim().length < 3}>
          <Send size={18} />
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </form>

      <div className="suggestions">
        {suggestions.map((item) => (
          <button key={item} onClick={() => onQuestionChange(item)}>
            {item}
          </button>
        ))}
      </div>
    </section>
  );
}
