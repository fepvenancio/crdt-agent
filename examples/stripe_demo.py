"""
Demo: StripeAgent analyzing real Stripe data with AI-powered insights.
"""

import asyncio
import logging
import sys

from dotenv import load_dotenv

from src.crdt.store import InMemoryCRDTStore
from src.agents.stripe_agent import StripeAgent
from src.llm.claude import ClaudeLLM

load_dotenv()
logging.basicConfig(level=logging.INFO, stream=sys.stderr)


async def run_stripe_demo():
    """Run StripeAgent on real Stripe data with AI-powered insights."""

    print("=" * 60)
    print("Stripe Agent Demo (with Claude AI)")
    print("=" * 60)
    print()

    # Create shared CRDT store
    store = InMemoryCRDTStore("stripe-analysis")

    # Create Claude LLM for AI-powered analysis
    try:
        llm = ClaudeLLM()
        print("Claude AI: Enabled")
    except ValueError:
        llm = None
        print("Claude AI: Disabled (no API key)")

    # Create Stripe agent with LLM
    agent = StripeAgent("stripe-agent-1", store, llm=llm)

    print("Starting Stripe analysis...")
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
        if finding.metadata:
            for key, value in finding.metadata.items():
                if key not in ["error"]:
                    print(f"   {key}: {value}")
        print()


if __name__ == "__main__":
    asyncio.run(run_stripe_demo())
