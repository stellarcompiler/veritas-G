from crewai import Task
from veritas.agents.claim_agent import claim_agent
from veritas.agents.researcher_agent import researcher_agent

def create_claim_analysis_task(claim_text: str) -> Task:
    return Task(
        description=(
            f"Analyze the following claim:\n\n"
            f"CLAIM: '{claim_text}'\n\n"
            "1. You MUST use the `spacy_claim_analyzer_tool` to process this text.\n"
            "2. Extract the `entities`, `sensationalism_score`, and `analysis` from the tool's output.\n"
            "3. Do not add your own opinions. Trust the tool's output.\n"
        ),
        expected_output=(
            "A valid JSON object containing exactly these keys: "
            "'entities' (list of strings), 'sensationalism_score' (number), 'analysis' (string). "
            "Example: {\"entities\": [\"NASA\"], \"sensationalism_score\": 10, \"analysis\": \"Neutral.\"}\n"
            "IMPORTANT: Output ONLY the JSON. Do not wrap it in ```json code blocks."
        ),
        agent=claim_agent,
        human_input=False
    )

def create_research_task(context_task: Task) -> Task:
    return Task(
        description=(
            "You are the Senior Research Analyst. Verify the claim using the following strict workflow:\n\n"
            "1. **Search Strategy**: Use the `serp_search_tool` to find external evidence.\n"
            "   - Construct a query using the 'entities' and keywords from the Claim Analyst's output.\n"
            "   - Aim for reputable news sources or fact-checking websites.\n\n"
            "2. **Data Extraction (Iterative)**:\n"
            "   - From the search results, select the top 5 most relevant URLs.\n"
            "   - For EACH URL, call the `web_scraper_tool` to extract the DOM content.\n"
            "   - **CRITICAL**: Immediately pass the raw 'content' output from the scraper into the `content_summarizer_tool`.\n"
            "   - Do not attempt to analyze the raw HTML/text yourself; rely on the summarizer to extract facts.\n\n"
            "3. **Synthesis**: \n"
            "   - Collect all generated summaries.\n"
            "   - Compare the evidence against the original claim.\n"
        ),
        expected_output=(
            "A comprehensive research report containing:\n"
            "- The Search Query used.\n"
            "- A list of Verified Sources (URLs).\n"
            "- A concise summary of facts found for each source.\n"
        ),
        agent=researcher_agent,
        context=[context_task] # This passes the Claim Agent's output to the Researcher
    )