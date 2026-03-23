import os
import json
import requests
from typing import Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class EnrichProfileInput(BaseModel):
    profile_identifier: str = Field(
        description=(
            "LinkedIn profile identifier. Accepts: full URL "
            "(https://linkedin.com/in/johndoe), public_id (johndoe), "
            "or encoded ID (prof_xxx format)."
        )
    )
    enrich_profile: Optional[bool] = Field(
        default=True,
        description="Retrieve full profile data (1 credit)"
    )
    enrich_work_email: Optional[bool] = Field(
        default=True,
        description="Find professional/work email (3 credits)"
    )
    enrich_personal_email: Optional[bool] = Field(
        default=False,
        description="Find personal email (1 credit)"
    )
    enrich_phone: Optional[bool] = Field(
        default=False,
        description="Find phone number (10 credits) — expensive, use sparingly"
    )
    enrich_github: Optional[bool] = Field(
        default=False,
        description="Find GitHub profile (1 credit)"
    )


class EnrichProfileTool(BaseTool):
    name: str = "enrich_profile"
    description: str = (
        "Enrich a LinkedIn profile with contact data using the DataForB2B API. "
        "Retrieves full profile (experience, education, skills), professional email, "
        "personal email, phone number, and/or GitHub profile. "
        "Credit costs: full profile=1, personal email=1, work email=3, phone=10, github=1. "
        "At least one enrichment flag must be True."
    )
    args_schema: type[BaseModel] = EnrichProfileInput

    def _run(
        self,
        profile_identifier: str,
        enrich_profile: bool = True,
        enrich_work_email: bool = True,
        enrich_personal_email: bool = False,
        enrich_phone: bool = False,
        enrich_github: bool = False,
    ) -> str:
        api_key = os.getenv("DATAFORB2B_API_KEY")
        if not api_key:
            return "Error: DATAFORB2B_API_KEY environment variable not set."

        if not any([enrich_profile, enrich_work_email, enrich_personal_email, enrich_phone, enrich_github]):
            return "Error: At least one enrichment flag must be True."

        payload = {
            "profile_identifier": profile_identifier,
            "enrich_profile": enrich_profile,
            "enrich_work_email": enrich_work_email,
            "enrich_personal_email": enrich_personal_email,
            "enrich_phone": enrich_phone,
            "enrich_github": enrich_github,
        }

        try:
            response = requests.post(
                "https://api.dataforb2b.ai/enrich/profile",
                headers={"api_key": api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=30,
            )
            response.raise_for_status()
            return json.dumps(response.json())
        except requests.exceptions.HTTPError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.text}"
        except Exception as e:
            return f"Error: {str(e)}"
