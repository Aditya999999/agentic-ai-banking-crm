# Agentic AI for Banking CRM

An agentic CRM assistant for Relationship Managers. It accepts a natural-language campaign request, extracts the intent, queries banking customer data, scores high-potential customers, recommends a product, and generates personalized WhatsApp outreach drafts.

## Architecture

```text
React RM Workbench
        |
        v
FastAPI /api/v1/process-query
        |
        v
LangGraph CRM workflow state
  1. parse_intent_node      -> structured product/timeframe/demographic criteria
  2. generate_sql_node      -> read-only PostgreSQL query
  3. retrieve_data_node     -> DB tool execution
  4. repair_sql_node        -> one-shot SQL repair if the DB tool reports an error
  5. score_leads_node       -> transparent conversion heuristics and reason codes
  6. generate_messages_node -> personalized WhatsApp drafts
        |
        v
PostgreSQL banking schema
```

## Execution Flow

1. The RM selects a ready-to-use campaign prompt or enters a custom request.
2. FastAPI sends the request into the compiled LangGraph workflow.
3. The LLM extracts structured campaign criteria and generates a read-only SQL query.
4. The database tool retrieves customer, account, and transaction signals.
5. If SQL execution fails, the graph sends the failed SQL and DB error to a repair node and retries once.
6. The scoring node ranks customers by credit score, income, and balance signals.
7. Each scored customer includes reason codes such as `Excellent credit score`, `Premium annual income`, and `High account balance`.
8. The message node creates product-aware WhatsApp drafts with eligibility caveats.
9. The UI displays extracted intent, qualified leads, scores, product fit, reason codes, and copyable messages.

## Tool Design

- `query_database_tool`: LangChain tool wrapper around SQLAlchemy.
- `execute_read_only_query`: blocks destructive SQL keywords and returns rows as dictionaries.
- `repair_sql_node`: uses DB error feedback to repair one failed generated query.
- `CRMState`: typed shared state passed through the LangGraph nodes.
- Frontend prompt library: provides common RM workflows for personal loans, credit cards, fixed deposits, wealth advisory, and home loans.
- Demo fallback mode: deterministic seeded response for demos when the LLM provider or database is unavailable.

## Key Design Decisions

- LangGraph is used to make the agent flow explicit and inspectable.
- SQL execution is isolated behind a tool instead of letting the UI access the database.
- Lead scoring uses transparent heuristics so evaluators can understand why customers were selected.
- Reason codes are surfaced in the API/UI to make lead selection explainable.
- SQL repair is modeled as a graph step to demonstrate agentic recovery instead of a hidden helper.
- A demo fallback button keeps video walkthroughs reliable even if external services are down.
- WhatsApp generation is template-driven and product-aware to avoid hardcoded output for only one query.
- The UI is built as an enterprise workbench rather than a one-off demo form.

## Trade-offs and Limitations

- Scoring is heuristic, not a trained ML model.
- SQL is LLM-generated, so production hardening should add stricter SQL validation and query allow-listing.
- The mock schema is intentionally small for demo purposes.
- WhatsApp messages are compliance-conscious drafts, but real deployment would need legal/compliance review.
- Current backend expects a configured PostgreSQL database and Groq API key.

## Setup

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Set these values in `backend/.env`:

```text
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=postgresql://user:password@localhost:5432/banking_crm
```

Create and seed the database:

```bash
createdb -U postgres banking_crm
psql -U postgres -d banking_crm -f db/schema.sql
psql -U postgres -d banking_crm -f db/seed.sql
```

Run the API:

```bash
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173/`.

## API

- `GET /api/v1/health`
- `POST /api/v1/process-query`

Example request:

```json
{
  "query": "Find high-value customers likely to convert for a personal loan this month and generate personalized WhatsApp messages.",
  "use_demo_data": false
}
```

Use deterministic demo fallback:

```json
{
  "query": "Find affluent customers suitable for wealth advisory and draft WhatsApp messages.",
  "use_demo_data": true
}
```

Example response shape:

```json
{
  "extracted_criteria": {
    "product": "personal loan",
    "timeframe": "this month",
    "target_demographic": "high-value customers"
  },
  "scored_customers": [
    {
      "customer_id": 1,
      "name": "Priya Raman",
      "credit_score": 810,
      "annual_income": 155000,
      "conversion_probability": 100,
      "recommended_product": "personal loan",
      "reason_codes": [
        "Excellent credit score",
        "Premium annual income",
        "High account balance"
      ]
    }
  ],
  "messages": [
    {
      "customer_name": "Priya Raman",
      "product": "personal loan",
      "whatsapp_message": "Hi Priya,..."
    }
  ],
  "demo_mode": false
}
```

## Demo Video Checklist

- Show the ready-to-use campaign prompt library.
- Run the personal loan prompt end to end.
- Explain extracted intent, SQL/tool execution, scoring, reason codes, and WhatsApp generation.
- Click the copy button and show it changes to `Copied`.
- Run one non-loan scenario, such as fixed deposit or wealth advisory.
- Briefly show demo fallback mode for reliability.

## Assignment Coverage

- Retrieves customer and transaction data through a database tool.
- Identifies high-value customers using scoring heuristics.
- Estimates likelihood of conversion with visible scores.
- Explains why each customer was selected with reason codes.
- Recommends suitable products based on RM intent.
- Generates personalized WhatsApp messages.
- Includes SQL error repair and demo fallback for stronger walkthrough reliability.
- Provides modular orchestration, tool usage, state handling, and documentation.
