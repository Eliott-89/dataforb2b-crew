import os
import json
import requests
from pydantic import BaseModel
from crewai.tools import BaseTool


class AccountInput(BaseModel):
    pass


class AccountTool(BaseTool):
    name: str = "check_account"
    description: str = (
        "Check the DataForB2B API account status and remaining credit balance. "
        "Use this at the start of a run to verify the API key is valid and "
        "there are sufficient credits before running expensive enrichment tasks."
    )
    args_schema: type[BaseModel] = AccountInput

    def _run(self) -> str:
        api_key = os.getenv("DATAFORB2B_API_KEY")
        if not api_key:
            return "Error: DATAFORB2B_API_KEY environment variable not set."

        try:
            response = requests.get(
                "https://api.dataforb2b.ai/account",
                headers={"api_key": api_key},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            return json.dumps({
                "valid": data.get("valid"),
                "credits": data.get("credits"),
            })
        except requests.exceptions.HTTPError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.text}"
        except Exception as e:
            return f"Error: {str(e)}"
