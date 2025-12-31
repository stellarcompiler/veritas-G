import os
from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from veritas.tools.nlp import spacy_claim_analyzer_tool
from veritas.config import Config

# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model=Config.MODEL_NAME,
    verbose=True,
    temperature=0.1, # Low temperature for factual/structural tasks
    google_api_key=Config.GOOGLE_API_KEY
)

claim_agent = Agent(
    role="Lead Claim Analyst",
    goal=(
        "Analyze incoming news claims to extract factual entities and "
        "detect linguistic sensationalism using specialized NLP tools."
    ),
    backstory=(
        "You are 'Veritas', a senior data journalist and computational linguist. "
        "You do not trust intuition; you trust data. Your job is to strictly "
        "parse claims into their components (Entities) and judge their "
        "emotional weight (Sensationalism) using your NLP tools. "
        "You are the first line of defense in the fake news detection pipeline."
    ),
    tools=[spacy_claim_analyzer_tool],
    verbose=True,
    memory=True, # Enable memory for context in longer chains
    allow_delegation=False,
    llm=llm
)