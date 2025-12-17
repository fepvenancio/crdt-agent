# CRDT Agents

**AI-powered business analyst that works across all your tools, never sleeps, never loses progress.**

## The Idea

Most companies have data scattered across multiple tools - Stripe for payments, PostgreSQL for app data, Google Sheets for manual tracking. Getting insights requires:
- Building custom integrations
- Setting up data warehouses
- Hiring analysts or learning BI tools

**CRDT Agents** is an always-on AI analyst that:
- Connects directly to your data sources (no ETL setup)
- Proactively finds insights, anomalies, and trends
- Uses Claude AI to generate actionable business recommendations
- Coordinates multiple agents without a central orchestrator

### Why CRDTs?

Agents coordinate using Conflict-free Replicated Data Types - the same technology used in distributed databases. This means:
- **No single point of failure** - agents work independently
- **Never lose findings** - data only accumulates, never lost
- **Fault tolerant** - network issues don't cause conflicts

## Current Status

| Component | Status | Description |
|-----------|--------|-------------|
| CRDT Core | ✅ Done | G-Set, G-Counter, LWW-Register, FWW-Map |
| StripeAgent | ✅ Done | Revenue, churn, MRR, payment anomalies |
| PostgresAgent | ✅ Done | Schema analysis, data quality, growth trends |
| Claude AI | ✅ Done | AI-powered insights for all agents |
| SheetsAgent | ⬜ Planned | Google Sheets integration |
| API Layer | ⬜ Planned | REST API for querying findings |

## Quick Start

### 1. Install Dependencies

```bash
git clone <repo>
cd crdt-agents
pip install -r requirements.txt
```

### 2. Set Up Environment

Create a `.env` file:

```bash
# Required for StripeAgent
STRIPE_API_KEY=sk_test_your_key_here

# Required for PostgresAgent
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Required for AI-powered insights
ANTHROPIC_API_KEY=sk-ant-your_key_here
```

### 3. Run the Agents

**Stripe Analysis:**
```bash
# Seed test data (optional, for new Stripe accounts)
python scripts/seed_stripe_data.py

# Run analysis
python -m examples.stripe_demo
```

**PostgreSQL Analysis:**
```bash
# Seed test data (optional)
python scripts/seed_postgres_data.py

# Run analysis
python -m examples.postgres_demo
```

**Basic Demo (no external services):**
```bash
python -m examples.demo
```

## Example Output

### StripeAgent with Claude AI

```
[INSIGHT] 30-day revenue: $538.97 from 11 successful charges. Average charge: $49.00
[INSIGHT] Customer base: 6 total customers, 3 with active subscriptions
[INSIGHT] Current MRR: $89.97 from 3 active subscriptions
[ANOMALY] Detected 1 unusually large charges (>3x average of $49.00)

[INSIGHT] AI Analysis:
## Key Business Insights
- Strong payment reliability - 0% failure rate
- Revenue concentration risk - Only 6 customers generating $539 revenue
- Low subscription adoption - Only 50% of customers on recurring plans

## Recommendations
- Convert existing customers to subscriptions
- Implement customer success programs to maintain 0% churn
- Develop acquisition strategy to reduce concentration risk
```

### PostgresAgent with Claude AI

```
[INSIGHT] Database 'neondb' has 4 tables: events, products, subscriptions, users
[INSIGHT] Total rows across all tables: 739. Largest table: events (654 rows)
[ANOMALY] Data quality issues found: 2 columns with >50% NULL values

[INSIGHT] AI Analysis:
## Database Health Insights
- Event-heavy usage: 88% of data in events table
- Potential bottleneck risk as events scale

## Optimization Opportunities
- Implement event data partitioning
- Add data retention policy
- Create indexed views for common queries
```

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CRDT STATE STORE                         │
│                                                                 │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐   │
│  │  G-Set    │  │ G-Counter │  │    LWW    │  │    FWW    │   │
│  │ (findings)│  │ (progress)│  │  (focus)  │  │  (claims) │   │
│  └───────────┘  └───────────┘  └───────────┘  └───────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         │                    │                    │
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  StripeAgent    │  │  PostgresAgent  │  │  SheetsAgent    │
│                 │  │                 │  │   (planned)     │
│  - Revenue      │  │  - Schema       │  │                 │
│  - Churn/MRR    │  │  - Data quality │  │  - Manual data  │
│  - Anomalies    │  │  - Growth       │  │  - Overrides    │
│  - AI insights  │  │  - AI insights  │  │                 │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │                    │                    │
         └────────────────────┼────────────────────┘
                              ▼
                    ┌─────────────────┐
                    │   Claude AI     │
                    │                 │
                    │ Smart analysis  │
                    │ Recommendations │
                    └─────────────────┘
```

## Project Structure

```
crdt-agents/
├── src/
│   ├── crdt/
│   │   ├── state.py           # G-Set, G-Counter, LWW, FWW implementations
│   │   └── store.py           # InMemory + Redis stores
│   ├── agents/
│   │   ├── base.py            # BaseAgent class
│   │   ├── stripe_agent.py    # Stripe revenue analysis
│   │   └── postgres_agent.py  # PostgreSQL database analysis
│   └── llm/
│       └── claude.py          # Claude AI integration
├── scripts/
│   ├── seed_stripe_data.py    # Create Stripe test data
│   └── seed_postgres_data.py  # Create Postgres test data
├── examples/
│   ├── demo.py                # Basic multi-agent demo
│   ├── stripe_demo.py         # Stripe analysis demo
│   └── postgres_demo.py       # PostgreSQL analysis demo
├── tests/
│   ├── test_crdt.py           # CRDT property tests
│   └── test_agents.py         # Agent behavior tests
├── requirements.txt
├── .env                       # Your API keys (git-ignored)
└── README.md
```

## Development

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_crdt.py -v

# Type checking
mypy src/

# Lint
ruff check src/
```

## CRDT Types Used

| Type | Use Case | Property |
|------|----------|----------|
| **G-Set** | Findings | Add-only, never lose data |
| **G-Counter** | Progress tracking | Only increments, sum across agents |
| **LWW-Register** | Agent focus/status | Latest timestamp wins |
| **FWW-Map** | Task claims | First claim wins |

## Running Multiple Agents Together

```python
import asyncio
from src.crdt.store import InMemoryCRDTStore
from src.agents.stripe_agent import StripeAgent
from src.agents.postgres_agent import PostgresAgent
from src.llm.claude import ClaudeLLM

async def main():
    # Shared state store
    store = InMemoryCRDTStore("analysis")
    llm = ClaudeLLM()

    # Create agents
    agents = [
        StripeAgent("stripe-1", store, llm=llm),
        PostgresAgent("postgres-1", store, llm=llm),
    ]

    # Run in parallel - findings automatically merge
    await asyncio.gather(*[agent.run(max_iterations=5) for agent in agents])

    # All findings from all agents
    for finding in store.get_findings():
        print(f"[{finding.type}] {finding.content}")

asyncio.run(main())
```

## Roadmap

- [ ] **SheetsAgent** - Google Sheets integration
- [ ] **API Layer** - FastAPI endpoints for querying findings
- [ ] **Dashboard** - Web UI to view insights
- [ ] **Alerts** - Slack/email notifications for anomalies
- [ ] **Cross-source correlation** - "Churn spiked when error rate increased"

## License

MIT
