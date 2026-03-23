# DataForB2B Lead Intelligence Crew

> A CrewAI template that transforms a natural language ICP description into a fully enriched, scored B2B lead report — powered by the [DataForB2B API](https://docs.dataforb2b.ai).

## What it does

1. **ICP Analysis** — Converts your target description into structured API filters using NLP
2. **People Research** — Finds matching professionals (50+ filters: title, company, country, skills, experience...)
3. **Company Research** — Finds matching companies (industry, funding stage, headcount growth, location...)
4. **Data Enrichment** — Enriches top leads with verified professional email and full company intelligence
5. **Lead Scoring** — Scores, ranks, and delivers an actionable report with outreach recommendations

## Use cases

- **Outbound prospecting** — Build a targeted lead list from a one-line ICP description
- **Account-Based Marketing** — Identify best-fit companies by funding stage and growth signals
- **Lookalike targeting** — Find people similar to your best customers via LinkedIn profile URL
- **Market research** — Map a market segment (companies + key decision-makers) in minutes

## Requirements

- Python 3.10–3.13
- [UV](https://docs.astral.sh/uv/) (dependency manager)
- [DataForB2B API key](https://dataforb2b.ai) — get yours at dataforb2b.ai
- OpenAI API key (or any LLM supported by CrewAI)

## Setup

```bash
# 1. Clone and enter the directory
cd dataforb2b_crew

# 2. Copy env file and fill in your keys
cp .env.example .env

# 3. Install dependencies
crewai install
# or: uv sync
```

`.env`:
```
DATAFORB2B_API_KEY=your_dataforb2b_key
OPENAI_API_KEY=your_openai_key
```

## Run

```bash
# Default run (CTOs at funded SaaS startups in France)
crewai run

# Or customize inputs directly in src/dataforb2b_crew/main.py
```

### Input parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `target_description` | string | — | Natural language ICP description |
| `search_mode` | string | `"both"` | `"people"`, `"company"`, or `"both"` |
| `max_people` | int | `25` | Max profiles to retrieve |
| `max_companies` | int | `25` | Max companies to retrieve |
| `enrich_people_count` | int | `10` | How many profiles to enrich (costs credits) |
| `enrich_companies_count` | int | `10` | How many companies to enrich (costs credits) |

### Example inputs

```python
# Outbound: SDR targeting
inputs = {
    "target_description": "VP Sales at B2B SaaS companies in the US with Series A or B funding",
    "search_mode": "both",
    "max_people": 50,
    "max_companies": 25,
    "enrich_people_count": 20,
    "enrich_companies_count": 10,
}

# ABM: account list
inputs = {
    "target_description": "fintech startups in London with 50-200 employees raised in the last 2 years",
    "search_mode": "company",
    "max_companies": 100,
    "enrich_companies_count": 20,
}

# Lookalike
inputs = {
    "target_description": "lookalike https://www.linkedin.com/in/your-best-customer",
    "search_mode": "people",
    "max_people": 25,
    "enrich_people_count": 10,
}
```

## Output

The crew writes two files to `output/`:

- **`output/lead_report.md`** — Scored and ranked lead report with executive summary and outreach tips
- **`output/leads.json`** — Structured JSON with all enriched data, ready for CRM import

## Agents

| Agent | Role | Tools |
|---|---|---|
| ICP Analyst | Converts description → API filters | `text_to_filters`, `check_account` |
| People Researcher | Searches matching profiles | `search_people` |
| Company Researcher | Searches matching companies | `search_company` |
| Data Enricher | Enriches contact & company data | `enrich_profile`, `enrich_company` |
| Lead Analyst | Scores, ranks, writes final report | — |

## API Endpoints covered

| Endpoint | Tool | Description |
|---|---|---|
| `POST /text-to-filters` | `TextToFiltersTool` | NLP → structured filters |
| `POST /search/people` | `SearchPeopleTool` | Search professionals |
| `POST /search/company` | `SearchCompanyTool` | Search companies |
| `POST /enrich/profile` | `EnrichProfileTool` | Profile + email + phone |
| `POST /enrich/company` | `EnrichCompanyTool` | Full company intelligence |
| `GET /account` | `AccountTool` | Credits & API key validation |

## Other commands

```bash
crewai train 5 training_data.pkl   # Train for 5 iterations
crewai replay <task_id>            # Replay from a specific task
crewai test 1 gpt-4o-mini          # Test with a specific model
```

## License

MIT
