import os
import json
import requests
from typing import Any, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class FilterCondition(BaseModel):
    column: str
    type: str
    value: Any
    value2: Optional[Any] = None


class FilterGroup(BaseModel):
    op: str  # "and" or "or"
    conditions: list[Any]  # FilterCondition or nested FilterGroup


class SearchPeopleInput(BaseModel):
    filters: Optional[dict] = Field(
        default=None,
        description="FilterGroup object with 'op' and 'conditions'. Cannot be used with lookalike_profile."
    )
    lookalike_profile: Optional[str] = Field(
        default=None,
        description="LinkedIn profile URL or public_id for lookalike search. Cannot be used with filters."
    )
    lookalike_use_case: Optional[str] = Field(
        default="sales",
        description="Context for lookalike: 'sales' or 'recruiter'"
    )
    offset: Optional[int] = Field(default=0, description="Pagination offset")
    count: Optional[int] = Field(default=25, description="Number of results (max 1000)")
    enrich_live: Optional[bool] = Field(default=True, description="Live data (1 credit) vs cached (0.25 credits)")


class SearchPeopleTool(BaseTool):
    name: str = "search_people"
    description: str = (
        "Search for professional profiles using the DataForB2B API. "
        "Supports 50+ filters: current_title, current_company, profile_country, "
        "skill, years_of_experience, current_company_size, current_company_has_funding, "
        "and many more. Returns profiles with experience, education, skills, and metrics. "
        "Use filters OR lookalike_profile, not both."
    )
    args_schema: type[BaseModel] = SearchPeopleInput

    def _run(
        self,
        filters: Optional[dict] = None,
        lookalike_profile: Optional[str] = None,
        lookalike_use_case: str = "sales",
        offset: int = 0,
        count: int = 25,
        enrich_live: bool = True,
    ) -> str:
        api_key = os.getenv("DATAFORB2B_API_KEY")
        if not api_key:
            return "Error: DATAFORB2B_API_KEY environment variable not set."

        payload: dict[str, Any] = {
            "offset": offset,
            "count": count,
            "enrich_live": enrich_live,
        }

        if lookalike_profile:
            payload["lookalike_profile"] = lookalike_profile
            payload["lookalike_use_case"] = lookalike_use_case
        elif filters:
            payload["filters"] = filters
        else:
            return "Error: Either 'filters' or 'lookalike_profile' must be provided."

        try:
            response = requests.post(
                "https://api.dataforb2b.ai/search/people",
                headers={"api_key": api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            return json.dumps({
                "total": data.get("total", 0),
                "count": data.get("count", 0),
                "credits_used": data.get("credits_used", 0),
                "results": data.get("results", []),
            })
        except requests.exceptions.HTTPError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.text}"
        except Exception as e:
            return f"Error: {str(e)}"
