import os
import json
import requests
from typing import Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class TextToFiltersInput(BaseModel):
    query: str = Field(
        description=(
            "Natural language search query (min 3 chars). "
            "Examples: 'CTOs at funded SaaS startups in France', "
            "'50 fintech companies in London with Series A funding', "
            "'lookalike https://linkedin.com/in/some-profile'"
        )
    )
    category: str = Field(
        description="Search category: 'people' or 'company'"
    )
    lookalike_use_case: Optional[str] = Field(
        default="sales",
        description="For lookalike queries: 'sales' or 'recruiter'"
    )


class TextToFiltersTool(BaseTool):
    name: str = "text_to_filters"
    description: str = (
        "Convert a natural language description into structured DataForB2B API filters. "
        "Input: plain English target description + category ('people' or 'company'). "
        "Output: ready-to-use FilterGroup object for search_people or search_company tools. "
        "Also detects requested_count if a number is mentioned in the query. "
        "Cost: 1 credit per call."
    )
    args_schema: type[BaseModel] = TextToFiltersInput

    def _run(
        self,
        query: str,
        category: str,
        lookalike_use_case: str = "sales",
    ) -> str:
        api_key = os.getenv("DATAFORB2B_API_KEY")
        if not api_key:
            return "Error: DATAFORB2B_API_KEY environment variable not set."

        if category not in ("people", "company"):
            return "Error: category must be 'people' or 'company'."

        payload = {
            "query": query,
            "category": category,
            "lookalike_use_case": lookalike_use_case,
        }

        try:
            response = requests.post(
                "https://api.dataforb2b.ai/text-to-filters",
                headers={"api_key": api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            return json.dumps({
                "category": data.get("category"),
                "filters": data.get("filters"),
                "requested_count": data.get("requested_count"),
            })
        except requests.exceptions.HTTPError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.text}"
        except Exception as e:
            return f"Error: {str(e)}"
