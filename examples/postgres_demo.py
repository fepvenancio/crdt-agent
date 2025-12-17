"""
Demo: PostgresAgent analyzing database with AI-powered insights.
"""

import asyncio
import logging
import sys

from dotenv import load_dotenv

from src.crdt.store import InMemoryCRDTStore
from src.agents.postgres_agent import PostgresAgent
from src.llm.claude import ClaudeLLM

load_dotenv()
logging.basicConfig(level=logging.INFO, stream=sys.stderr)


async def run_postgres_demo():
    """Run PostgresAgent on real PostgreSQL data."""

    print("=" * 60)
    print("PostgreSQL Agent Demo (with Claude AI)")
    print("=" * 60)
    print()

    # Create shared CRDT store
    store = InMemoryCRDTStore("postgres-analysis")

    # Create Claude LLM for AI-powered analysis
    try:
        llm = ClaudeLLM()
        print("Claude AI: Enabled")
    except ValueError:
        llm = None
        print("Claude AI: Disabled (no API key)")

    # Create Postgres agent with LLM
    agent = PostgresAgent("postgres-agent-1", store, llm=llm)

    print(f"Database: {agent.db_name}")
    print("Starting database analysis...")
    print()

    # Run agent (process all tasks including AI analysis)
    max_tasks = 5 if llm else 4
    await agent.run(max_iterations=max_tasks)

    print()
    print("=" * 60)
    print("Analysis Results")
    print("=" * 60)
    print()

    # Print findings
    for finding in store.get_findings():
        print(f"[{finding.type.upper()}] {finding.content}")
        print(f"   Confidence: {finding.confidence:.0%}")
        if finding.metadata and 'metrics' not in finding.metadata:
            for key, value in list(finding.metadata.items())[:5]:
                if not isinstance(value, (list, dict)) or len(str(value)) < 100:
                    print(f"   {key}: {value}")
        print()


if __name__ == "__main__":
    asyncio.run(run_postgres_demo())
