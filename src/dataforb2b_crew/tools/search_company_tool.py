import os
import json
import requests
from typing import Any, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class SearchCompanyInput(BaseModel):
    filters: dict = Field(
        description=(
            "FilterGroup with 'op' ('and'/'or') and 'conditions' array. "
            "Available columns: name, domain, industry, keyword, employee_count, "
            "country_iso_code, city, region, founded_year, company_type, "
            "has_funding, funding_stage_normalized, last_funding_amount_usd, "
            "employee_growth_1m, employee_growth_6m, employee_growth_12m, "
            "follower_count, category."
        )
    )
    offset: Optional[int] = Field(default=0, description="Pagination offset")
    count: Optional[int] = Field(default=25, description="Number of results (max 1000)")
    enrich_live: Optional[bool] = Field(default=True, description="Live data (1 credit) vs cached (0.25 credits)")


class SearchCompanyTool(BaseTool):
    name: str = "search_company"
    description: str = (
        "Search for companies using the DataForB2B API with advanced filters. "
        "Filter by industry, employee count, country, funding stage, funding amount, "
        "employee growth (1m/6m/12m), founded year, company type, and more. "
        "Returns company data including headquarters, funding, growth metrics, and links."
    )
    args_schema: type[BaseModel] = SearchCompanyInput

    def _run(
        self,
        filters: dict,
        offset: int = 0,
        count: int = 25,
        enrich_live: bool = True,
    ) -> str:
        api_key = os.getenv("DATAFORB2B_API_KEY")
        if not api_key:
            return "Error: DATAFORB2B_API_KEY environment variable not set."

        payload: dict[str, Any] = {
            "filters": filters,
            "offset": offset,
            "count": count,
            "enrich_live": enrich_live,
        }

        try:
            response = requests.post(
                "https://api.dataforb2b.ai/search/company",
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
