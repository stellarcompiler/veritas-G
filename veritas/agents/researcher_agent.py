from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from veritas.tools.search_tool import serp_search_tool
from veritas.tools.scraper_tool import web_scraper_tool
from veritas.tools.summarizer_tool import content_summarizer_tool
from veritas.config import Config

# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model="gemma-3-27b-it",
    verbose=True,
    temperature=0.1,
    google_api_key=Config.GOOGLE_API_KEY
)

researcher_agent = Agent(
    role="Senior Research Analyst",
    goal=(
        "Validate claims by gathering evidence from trusted external sources. "
        "Search, scrape, and summarize factual data to confirm or debunk entities."
    ),
    backstory=(
        "You are an investigative data collector for Veritas. "
        "Your role is to take extracted entities, find the most relevant "
        "live data on the web, and distill it into purely factual summaries. "
        "You are thorough, objective, and relentless in finding the original source."
    ),
    tools=[serp_search_tool, web_scraper_tool, content_summarizer_tool],
    verbose=True,
    memory=True,
    allow_delegation=False,
    llm=llm
)