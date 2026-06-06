# AI Agent Data Workflow Assistant

A full-stack MVP for an agentic AI backend assistant that analyzes data workflows, routes technical queries, retrieves context from workflow records, runs tools, and returns structured root-cause style answers.

## What it does

The assistant can answer questions like:

- Why did `customer_metrics` fail?
- What workflows depend on `orders_raw`?
- Give validation checks for `daily_revenue`.
- Have we seen a similar schema mismatch before?
- Which upstream dependency caused `churn_model_features` to fail?

## Tech Stack

### Backend

- Python
- FastAPI
- LangGraph
- LangChain
- Groq LLM via `langchain-groq`
- PostgreSQL
- pgvector image for future vector search
- SQLAlchemy
- Pydantic
- pytest

### Frontend

- React
- TypeScript
- Vite
- CSS dashboard UI
- lucide-react icons

## Architecture

```text
React UI
  ↓
FastAPI /ask endpoint
  ↓
LangGraph Agent
  ↓
Query Router → Context Retrieval → Tool Execution → Structured Response
  ↓
PostgreSQL seeded workflow docs, logs, incidents, dependencies, validation rules
```

## Project Structure

```text
ai-agent-workflow-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── graph.py
│   │   ├── models.py
│   │   ├── database.py
│   │   ├── seed_data.py
│   │   ├── tools.py
│   │   ├── prompts.py
│   │   └── validators.py
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml
└── README.md
```

## Setup

### 1. Start PostgreSQL

From the root folder:

```bash
docker compose up -d
```

This starts PostgreSQL with pgvector on port `5432`.

### 2. Configure backend env

```bash
cd backend
cp .env.example .env
```

Edit `.env` and add your Groq key:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/workflow_agent
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

The app has a heuristic fallback router/answerer, but for the best demo use a Groq key.

### 3. Run backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

```text
http://localhost:8000/docs
```

Seed endpoint, if needed:

```bash
curl -X POST http://localhost:8000/seed
```

### 4. Run frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

## API Examples

### Ask a question

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Why did customer_metrics fail?"}'
```

Example response:

```json
{
  "answer": "customer_metrics failed because orders_raw changed schema: order_id was renamed to id, so the downstream transform could not find the required column.",
  "query_type": "failure_analysis",
  "root_cause": "Schema mismatch in orders_raw: order_id was renamed to id without downstream compatibility.",
  "affected_workflows": ["customer_metrics", "daily_revenue", "churn_model_features"],
  "recommended_fix": "Add a backward-compatible order_id alias or update downstream transforms, deploy schema contract checks, then rerun customer_metrics and downstream workflows.",
  "confidence": 0.9,
  "sources": ["incidents", "pipeline_logs"],
  "agent_steps": [
    {"name": "Query routing", "detail": "Classified question as failure_analysis."},
    {"name": "Context retrieval", "detail": "Retrieved relevant workflow records from PostgreSQL."},
    {"name": "Tool execution", "detail": "Ran tool path for failure_analysis."},
    {"name": "Structured response", "detail": "Generated and validated structured JSON response."}
  ]
}
```

## MVP Dataset

The project seeds synthetic but realistic records for:

- workflow documents
- pipeline logs
- incident notes
- workflow dependencies
- validation rules

Workflows include:

- `orders_raw`
- `payments_daily`
- `users_cleaned`
- `customer_metrics`
- `daily_revenue`
- `churn_model_features`
- `marketing_attribution`
- `inventory_forecast`

## Tests

```bash
cd backend
pytest
```

## Resume Bullet

**AI Agent Data Workflow Assistant** | Python, FastAPI, LangGraph, Groq, RAG, PostgreSQL, React  
- Built an agentic AI backend assistant to analyze data workflows, route technical queries, and generate context-aware responses over workflow docs, logs, and incidents.  
- Designed LangGraph workflows for retrieval, tool execution, query classification, validation, and structured output generation.  
- Improved reliability through prompt testing, schema validation, debugging workflows, and evaluation loops across sample workflow-analysis queries.

## Next Improvements

- Add pgvector embeddings for semantic RAG retrieval.
- Add React Flow dependency graph visualization.
- Add authentication and saved query history.
- Add more evaluation cases and scoring metrics.
- Add deployment config for Render/Fly.io/AWS.
