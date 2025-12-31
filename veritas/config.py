import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Logger Configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("VERITAS")

# Configuration Constants
class Config:
    # Redis
    REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB = int(os.getenv("REDIS_DB", 0))
    REDIS_DECODE_RESPONSES = True

    # AI Models
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")
    
    # NLP
    SPACY_MODEL = "en_core_web_lg"

    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

    @staticmethod
    def validate():
        if not Config.GOOGLE_API_KEY:
            logger.warning("GOOGLE_API_KEY is missing in environment variables.")
        if not Config.SERPAPI_API_KEY:
            logger.warning("SERPAPI_API_KEY is missing. Search tools will fail.")