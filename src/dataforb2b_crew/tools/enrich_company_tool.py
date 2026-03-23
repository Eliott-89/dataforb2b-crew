import os
import json
import requests
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class EnrichCompanyInput(BaseModel):
    company_identifier: str = Field(
        description=(
            "Company identifier. Accepts: universal name (e.g. 'google'), "
            "full LinkedIn URL (https://linkedin.com/company/google), "
            "short URL, website domain (google.com), or encoded ID."
        )
    )


class EnrichCompanyTool(BaseTool):
    name: str = "enrich_company"
    description: str = (
        "Get comprehensive company data from DataForB2B API. "
        "Returns: basic info (name, description, industry, founded year), "
        "metrics (employee count, follower count, active job postings), "
        "funding details (stage, total raised, all funding rounds, investors), "
        "growth signals (1m/6m/12m headcount growth, recent hires), "
        "locations (headquarters + all offices), and social links. "
        "Cost: 1 credit per request."
    )
    args_schema: type[BaseModel] = EnrichCompanyInput

    def _run(self, company_identifier: str) -> str:
        api_key = os.getenv("DATAFORB2B_API_KEY")
        if not api_key:
            return "Error: DATAFORB2B_API_KEY environment variable not set."

        try:
            response = requests.post(
                "https://api.dataforb2b.ai/enrich/company",
                headers={"api_key": api_key, "Content-Type": "application/json"},
                json={"company_identifier": company_identifier},
                timeout=30,
            )
            response.raise_for_status()
            return json.dumps(response.json())
        except requests.exceptions.HTTPError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.text}"
        except Exception as e:
            return f"Error: {str(e)}"
