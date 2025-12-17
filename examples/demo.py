"""
Demo: Multiple agents analyzing data with CRDT coordination.

This example shows how multiple agents can work in parallel,
claim tasks without conflicts, and accumulate findings.
"""

import asyncio
import logging
from typing import List

from src.crdt.store import InMemoryCRDTStore
from src.agents.base import BaseAgent, Task, Finding

logging.basicConfig(level=logging.INFO)


class DataAnalysisAgent(BaseAgent):
    """
    Example agent that simulates data analysis.

    In a real implementation, this would connect to actual
    data sources like Stripe, PostgreSQL, or Google Sheets.
    """

    def __init__(self, agent_id: str, store, data_source: str):
        super().__init__(agent_id, store)
        self.data_source = data_source
        self._tasks = [
            Task.create(data_source, f"Analyze {data_source} metrics", priority=1),
            Task.create(data_source, f"Find {data_source} anomalies", priority=2),
            Task.create(data_source, f"Generate {data_source} report", priority=0),
        ]

    async def get_available_tasks(self) -> List[Task]:
        """Return tasks for this agent's data source."""
        return self._tasks

    async def analyze(self, task: Task) -> List[Finding]:
        """Simulate analysis work."""
        # Simulate some processing time
        await asyncio.sleep(0.2)

        # Generate mock findings
        findings = []

        if "metrics" in task.description.lower():
            findings.append(self.create_finding(
                finding_type="insight",
                content=f"[{self.data_source}] Key metrics show 15% growth MoM",
                confidence=0.9,
                metadata={"metric": "growth", "value": 0.15}
            ))

        if "anomalies" in task.description.lower():
            findings.append(self.create_finding(
                finding_type="anomaly",
                content=f"[{self.data_source}] Unusual spike detected on Tuesday",
                confidence=0.75,
                metadata={"day": "Tuesday", "severity": "medium"}
            ))

        if "report" in task.description.lower():
            findings.append(self.create_finding(
                finding_type="trend",
                content=f"[{self.data_source}] Overall trend is positive",
                confidence=0.85,
                metadata={"trend": "positive"}
            ))

        return findings


async def run_demo():
    """Run multiple agents analyzing different data sources."""

    print("=" * 60)
    print("CRDT Agents Demo")
    print("=" * 60)
    print()

    # Create shared CRDT store (in-memory for demo)
    store = InMemoryCRDTStore("demo-analysis")

    # Create agents for different data sources
    agents = [
        DataAnalysisAgent("agent-stripe", store, "Stripe"),
        DataAnalysisAgent("agent-postgres", store, "PostgreSQL"),
        DataAnalysisAgent("agent-sheets", store, "Sheets"),
    ]

    print(f"Starting {len(agents)} agents...")
    print()

    # Run all agents in parallel (each does 2 iterations)
    await asyncio.gather(*[
        agent.run(max_iterations=2) for agent in agents
    ])

    print()
    print("=" * 60)
    print("Results")
    print("=" * 60)
    print()

    # Get stats
    stats = store.get_stats()
    print(f"Total findings: {stats['findings_count']}")
    print(f"Tasks claimed: {stats['claimed_tasks']}")
    print()

    # Print all findings
    print("Findings:")
    print("-" * 40)
    for finding in store.get_findings():
        print(f"  [{finding.type.upper()}] {finding.content}")
        print(f"           Confidence: {finding.confidence:.0%}")
        print()

    # Show task claims (demonstrates FWW - first write wins)
    print("Task Claims (First-Write-Wins):")
    print("-" * 40)
    for task_id, agent_id in store.claims.items():
        print(f"  Task {task_id[:8]}... -> {agent_id['agent_id']}")


if __name__ == "__main__":
    asyncio.run(run_demo())
