from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from .tools import (
    SearchPeopleTool,
    SearchCompanyTool,
    EnrichProfileTool,
    EnrichCompanyTool,
    TextToFiltersTool,
    AccountTool,
)


@CrewBase
class DataForB2BCrew:
    """B2B Lead Intelligence Crew powered by DataForB2B API.

    Transforms a natural language ICP description into a fully enriched,
    scored, and ranked lead report — people and companies.
    """

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # ── Tools ──────────────────────────────────────────────────────────────

    @property
    def _search_people(self) -> SearchPeopleTool:
        return SearchPeopleTool()

    @property
    def _search_company(self) -> SearchCompanyTool:
        return SearchCompanyTool()

    @property
    def _enrich_profile(self) -> EnrichProfileTool:
        return EnrichProfileTool()

    @property
    def _enrich_company(self) -> EnrichCompanyTool:
        return EnrichCompanyTool()

    @property
    def _text_to_filters(self) -> TextToFiltersTool:
        return TextToFiltersTool()

    @property
    def _account(self) -> AccountTool:
        return AccountTool()

    # ── Agents ─────────────────────────────────────────────────────────────

    @agent
    def icp_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["icp_analyst"],
            tools=[self._text_to_filters, self._account],
            verbose=True,
        )

    @agent
    def people_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["people_researcher"],
            tools=[self._search_people],
            verbose=True,
        )

    @agent
    def company_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["company_researcher"],
            tools=[self._search_company],
            verbose=True,
        )

    @agent
    def data_enricher(self) -> Agent:
        return Agent(
            config=self.agents_config["data_enricher"],
            tools=[self._enrich_profile, self._enrich_company],
            verbose=True,
        )

    @agent
    def lead_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["lead_analyst"],
            tools=[],
            verbose=True,
        )

    # ── Tasks ──────────────────────────────────────────────────────────────

    @task
    def icp_analysis_task(self) -> Task:
        return Task(config=self.tasks_config["icp_analysis_task"])

    @task
    def people_research_task(self) -> Task:
        return Task(config=self.tasks_config["people_research_task"])

    @task
    def company_research_task(self) -> Task:
        return Task(config=self.tasks_config["company_research_task"])

    @task
    def enrichment_task(self) -> Task:
        return Task(config=self.tasks_config["enrichment_task"])

    @task
    def lead_analysis_task(self) -> Task:
        return Task(config=self.tasks_config["lead_analysis_task"])

    # ── Crew ───────────────────────────────────────────────────────────────

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
