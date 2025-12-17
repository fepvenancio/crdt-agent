# CLAUDE.md - Claude Code Agent Instructions

## Project Overview

**CRDT Agents** is a framework for building distributed AI analysis systems using Conflict-free Replicated Data Types (CRDTs). Multiple AI agents can analyze different data sources in parallel, and their findings merge automatically without conflicts.

**Core Innovation**: Using CRDT data structures (proven in distributed databases) to coordinate AI agents without a central orchestrator. This provides fault tolerance, partition tolerance, and mathematically guaranteed conflict-free merging.

**Target Market**: B2B SaaS - companies that need AI-powered analysis across multiple data sources (Stripe, PostgreSQL, Google Sheets, CRMs, etc.)

## Project Context

This project evolved from `crdt-space-sim` (CRDT-based space robotics coordination). The same CRDT primitives that coordinate robots in space can coordinate AI agents analyzing business data.

**Stage**: MVP / Proof of concept

## Skills Required for This Project

### Core Technical Skills

| Skill | Proficiency | Purpose |
|-------|-------------|---------|
| Python (async) | Expert | Agent implementation, asyncio coordination |
| CRDT Theory | Strong | Understanding merge semantics, conflict resolution |
| Distributed Systems | Strong | Eventual consistency, partition tolerance |
| Redis | Intermediate | Distributed state store backend |
| LLM Integration | Intermediate | AI-powered analysis (OpenAI/Claude API) |
| FastAPI | Intermediate | REST API for agent management |

### Domain Knowledge

- **Data Analysis**: Understanding metrics, anomalies, trends
- **BI/Analytics**: How businesses use data across tools
- **SaaS Integrations**: Stripe, PostgreSQL, Google Sheets APIs

### Conceptual Understanding

- **G-Set**: Grow-only set - elements can only be added (findings)
- **G-Counter**: Grow-only counter - per-node increments (progress)
- **LWW-Register**: Last-Write-Wins - latest timestamp wins (status)
- **FWW-Map**: First-Write-Wins - first claim wins (task claims)

## Tech Stack

| Component | Choice | Reason |
|-----------|--------|--------|
| Language | Python 3.10+ | LLM ecosystem, async support |
| CRDT Store | Redis | Fast, distributed, pub/sub |
| LLM | OpenAI/Claude API | Analysis quality |
| API | FastAPI | Async, typed, fast |
| Testing | pytest + pytest-asyncio | Async test support |

## Code Standards

### Always Follow

```python
# Type hints required
async def analyze(self, task: Task) -> List[Finding]:
    """
    Analyze a task and return findings.

    CRDT properties maintained:
    - Findings added to G-Set (never lost)
    - Task claims use FWW (first claim wins)
    - Progress tracked via G-Counter
    """
    pass
```

### Naming Conventions

```python
# Classes: PascalCase
class BaseAgent:
    pass

# Functions: snake_case
async def get_available_tasks() -> List[Task]:
    pass

# Constants: SCREAMING_SNAKE_CASE
MAX_AGENTS = 10
SYNC_INTERVAL_MS = 100
```

## Project Structure

```
crdt-agents/
├── src/
│   ├── crdt/
│   │   ├── state.py      # G-Set, G-Counter, LWW, FWW implementations
│   │   └── store.py      # Redis-backed + InMemory stores
│   ├── agents/
│   │   └── base.py       # BaseAgent, Task, SimpleAgent
│   └── api/              # FastAPI endpoints (TODO)
├── tests/
│   ├── test_crdt.py      # CRDT property tests
│   └── test_agents.py    # Agent behavior tests
├── examples/
│   └── demo.py           # Multi-agent demo
├── requirements.txt
├── README.md
└── CLAUDE.md             # This file
```

## Key Files

| File | Purpose | Priority |
|------|---------|----------|
| `src/crdt/state.py` | Core CRDT implementations | Critical |
| `src/crdt/store.py` | Redis/memory store | Critical |
| `src/agents/base.py` | BaseAgent class | Critical |
| `tests/test_crdt.py` | CRDT property tests | High |

## CRDT Invariants

These must ALWAYS be true after any merge:

```python
# 1. Findings never decrease (G-Set)
assert len(merged.findings) >= len(original.findings)

# 2. Progress never decreases (G-Counter)
assert merged.get_progress(source) >= original.get_progress(source)

# 3. First claim wins (FWW-Map)
if task was claimed at t1 by agent1:
    claim at t2 > t1 by agent2 must fail

# 4. Merge is idempotent
state.merge(state) == state
```

## What's Next

### Phase 1: Core Infrastructure (Current)
- [x] CRDT state implementations (G-Set, G-Counter, LWW, FWW)
- [x] Redis-backed store
- [x] InMemory store for testing
- [x] BaseAgent class
- [x] Task/Finding data models
- [x] Unit tests for CRDT properties
- [ ] Run tests and verify

### Phase 2: Real Agents
- [ ] StripeAgent - revenue analysis
- [ ] PostgresAgent - database analysis
- [ ] SheetsAgent - spreadsheet analysis
- [ ] LLM integration for actual analysis

### Phase 3: API Layer
- [ ] FastAPI endpoints for agent management
- [ ] Endpoint to query findings
- [ ] Endpoint to view agent status/focus
- [ ] WebSocket for real-time updates

### Phase 4: Dashboard
- [ ] Web UI to connect data sources
- [ ] Real-time findings display
- [ ] Natural language queries
- [ ] Alert configuration

### Phase 5: Production
- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Multi-tenant support
- [ ] Enterprise security

## Commands Reference

```bash
# Run tests
cd crdt-agents
pytest tests/ -v

# Run demo
python -m examples.demo

# Type checking
mypy src/

# Lint
ruff check src/
```

## Do

- Write tests first when adding features
- Maintain CRDT invariants in all operations
- Use type hints everywhere
- Document merge semantics in docstrings
- Keep agents stateless (state lives in CRDT store)

## Don't

- Don't break CRDT properties
- Don't use mutable state in agents
- Don't bypass the CRDT store
- Don't use `print()` - use `logging`
- Don't hardcode values - use config

## Questions To Ask Me

1. "Should this preserve CRDT properties?"
2. "Which CRDT type is appropriate here?"
3. "Is this a first-write-wins or last-write-wins scenario?"
4. "Should I add tests for this?"

## Business Context

**Value Proposition**: "AI analyst that works across all your tools, never sleeps, never loses progress"

**Why CRDTs Win**:
| vs. Traditional BI | vs. Other AI Agents |
|--------------------|---------------------|
| Works across ALL sources | No central orchestrator |
| Never loses progress | Fault-tolerant by design |
| AI-powered insights | Scales horizontally |
| Real-time updates | Mathematically sound |

**Target Customer**: SaaS companies with data in 3+ systems who want AI-powered insights without building custom integrations.
