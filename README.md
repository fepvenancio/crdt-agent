# CRDT Agents

**AI agents that coordinate using Conflict-free Replicated Data Types (CRDTs)**

> Multiple AI agents analyzing your data in parallel, never losing progress, never conflicting.

## What is this?

CRDT Agents is a framework for building distributed AI analysis systems. Multiple agents can work on different data sources (Stripe, PostgreSQL, Google Sheets, etc.) simultaneously, and their findings are automatically merged without conflicts.

### Key Benefits

- **No central orchestrator** - Agents coordinate through CRDT state, no single point of failure
- **Never lose progress** - Findings accumulate monotonically (G-Set)
- **First-come-first-served** - Task claims use First-Write-Wins semantics
- **Fault tolerant** - Network partitions don't cause data loss or conflicts

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CRDT STATE STORE                         │
│                                                                 │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐   │
│  │  G-Set    │  │ G-Counter │  │    LWW    │  │    FWW    │   │
│  │ (findings)│  │ (progress)│  │  (focus)  │  │  (claims) │   │
│  └───────────┘  └───────────┘  └───────────┘  └───────────┘   │
│                                                                 │
│                    Redis Backend (distributed)                  │
└─────────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         │                    │                    │
         ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  Agent: Stripe  │  │ Agent: Postgres │  │ Agent: Sheets   │
│                 │  │                 │  │                 │
│  - Revenue      │  │  - User data    │  │  - Manual data  │
│  - Churn        │  │  - Events       │  │  - Overrides    │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

## Installation

```bash
pip install -r requirements.txt
```

For Redis (required for distributed mode):
```bash
# macOS
brew install redis

# Ubuntu/Debian
sudo apt install redis-server

# Docker
docker run -d -p 6379:6379 redis
```

## Quick Start

```python
import asyncio
from src.crdt.store import InMemoryCRDTStore
from src.agents.base import BaseAgent, Task, Finding
from typing import List

class MyAnalysisAgent(BaseAgent):
    """Custom agent that analyzes data."""

    async def get_available_tasks(self) -> List[Task]:
        return [
            Task.create("my-source", "Analyze revenue trends"),
            Task.create("my-source", "Find anomalies in user behavior"),
        ]

    async def analyze(self, task: Task) -> List[Finding]:
        # Your analysis logic here
        return [
            self.create_finding(
                finding_type="insight",
                content=f"Analysis of {task.description}: Found interesting pattern",
                confidence=0.85
            )
        ]

async def main():
    store = InMemoryCRDTStore()
    agent = MyAnalysisAgent("agent-1", store)

    # Run for 3 iterations
    await agent.run(max_iterations=3)

    # Get all findings
    for finding in store.get_findings():
        print(f"[{finding.type}] {finding.content}")

asyncio.run(main())
```

## CRDT Types Used

| Type | Use Case | Property |
|------|----------|----------|
| **G-Set** | Findings | Add-only, never lose data |
| **G-Counter** | Progress tracking | Only increments, sum across agents |
| **LWW-Register** | Agent focus/status | Latest timestamp wins |
| **FWW-Map** | Task claims | First claim wins |

## Project Structure

```
crdt-agents/
├── src/
│   ├── crdt/
│   │   ├── state.py      # Core CRDT implementations
│   │   └── store.py      # Redis-backed store
│   ├── agents/
│   │   └── base.py       # BaseAgent class
│   └── api/              # FastAPI endpoints (coming soon)
├── tests/
├── examples/
│   └── demo.py
├── requirements.txt
└── README.md
```

## Running Multiple Agents

```python
import asyncio
from src.crdt.store import CRDTStore

# All agents connect to same Redis
store = CRDTStore("redis://localhost:6379", "my-analysis")

# Create multiple agents
agents = [
    StripeAgent("stripe-1", store),
    PostgresAgent("pg-1", store),
    SheetsAgent("sheets-1", store),
]

# Run in parallel
await asyncio.gather(*[agent.run() for agent in agents])

# Findings are automatically merged via CRDT semantics
print(f"Total findings: {store.finding_count()}")
```

## Why CRDTs?

Traditional distributed systems require:
- Central coordinator (single point of failure)
- Consensus protocols (slow, complex)
- Conflict resolution logic (error-prone)

CRDTs provide:
- **Mathematically guaranteed** merge without conflicts
- **Eventual consistency** without coordination
- **Partition tolerance** - works even when agents can't communicate

## License

MIT
