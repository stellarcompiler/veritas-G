import json
from crewai_tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from veritas.config import Config, logger

# Initialize local LLM instance for this tool
llm_summarizer = ChatGoogleGenerativeAI(
    model="gemma-3-1b-it",
    temperature=0.1,
    google_api_key=Config.GOOGLE_API_KEY
)

@tool("content_summarizer_tool")
def content_summarizer_tool(content: str) -> str:
    """
    Takes raw text content and returns a dense, minimal-token summary 
    focusing on factual claims, dates, and entities.
    """
    if not content or len(content) < 50:
        return "Content too short to summarize."

    # Parse if it's a JSON string from the scraper
    try:
        if content.strip().startswith("{"):
            data = json.loads(content)
            text_to_summarize = data.get("content", "")
        else:
            text_to_summarize = content
    except:
        text_to_summarize = content

    prompt = (
        "Summarize the following text efficiently. "
        "Focus ONLY on: factual claims, key entities, dates, and verifyable events. "
        "Ignore fluff, ads, and navigation text.\n\n"
        f"TEXT: {text_to_summarize[:10000]}"
    )
    
    try:
        response = llm_summarizer.invoke(prompt)
        return response.content
    except Exception as e:
        logger.error(f"Summarization failed: {e}")
        return "Summarization failed."