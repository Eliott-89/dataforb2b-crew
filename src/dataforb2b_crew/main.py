#!/usr/bin/env python
"""DataForB2B Crew — entry points."""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def run() -> None:
    """Run the DataForB2B Lead Intelligence Crew with default inputs."""
    from .crew import DataForB2BCrew

    inputs = {
        "target_description": (
            "CTOs and VP Engineering at funded B2B SaaS startups in France "
            "with 50 to 500 employees"
        ),
        "search_mode": "both",
        "max_people": 25,
        "max_companies": 25,
        "enrich_people_count": 10,
        "enrich_companies_count": 10,
    }

    Path("output").mkdir(exist_ok=True)

    result = DataForB2BCrew().crew().kickoff(inputs=inputs)
    print("\n" + "=" * 60)
    print("CREW FINISHED")
    print("=" * 60)
    print(result)


def train() -> None:
    """Train the crew for N iterations."""
    from .crew import DataForB2BCrew

    n_iterations = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    filename = sys.argv[2] if len(sys.argv) > 2 else "training_data.pkl"

    inputs = {
        "target_description": "VP Sales at Series B SaaS companies in the US",
        "search_mode": "both",
        "max_people": 10,
        "max_companies": 10,
        "enrich_people_count": 5,
        "enrich_companies_count": 5,
    }

    Path("output").mkdir(exist_ok=True)

    DataForB2BCrew().crew().train(
        n_iterations=n_iterations,
        filename=filename,
        inputs=inputs,
    )


def replay() -> None:
    """Replay from a specific task ID."""
    from .crew import DataForB2BCrew

    task_id = sys.argv[1] if len(sys.argv) > 1 else None
    if not task_id:
        print("Usage: replay <task_id>")
        sys.exit(1)

    Path("output").mkdir(exist_ok=True)
    DataForB2BCrew().crew().replay(task_id=task_id)


def test() -> None:
    """Test the crew with a specific LLM model."""
    from .crew import DataForB2BCrew

    n_iterations = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    model = sys.argv[2] if len(sys.argv) > 2 else "gpt-4o-mini"

    inputs = {
        "target_description": "Head of Data at tech companies in London",
        "search_mode": "people",
        "max_people": 5,
        "max_companies": 0,
        "enrich_people_count": 3,
        "enrich_companies_count": 0,
    }

    Path("output").mkdir(exist_ok=True)

    DataForB2BCrew().crew().test(
        n_iterations=n_iterations,
        openai_model_name=model,
        inputs=inputs,
    )


if __name__ == "__main__":
    run()
