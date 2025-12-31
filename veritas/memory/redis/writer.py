import json
import redis
from veritas.memory.redis.client import get_redis_connection
from veritas.memory.redis.keys import agent1_key, agent2_key
from veritas.config import logger

def store_agent1_output(claim_id: str, output: dict) -> str:
    """
    Stores the output of Agent 1 (Claim Analyst) into Redis.
    """
    if not isinstance(output, dict):
        raise TypeError(f"store_agent1_output expects dict, got {type(output)}")

    try:
        r = get_redis_connection()
        key = agent1_key(claim_id)

        mapping = {
            "entities": json.dumps(output.get("entities", [])),
            "sensationalism_score": output.get("sensationalism_score", 0),
            "analysis": output.get("analysis", "No analysis provided")
        }

        r.hset(key, mapping=mapping)
        r.expire(key, 1800)

        logger.info(f"[REDIS] Agent-1 memory stored at -> {key}")
        return key
    except Exception as e:
        logger.error(f"Redis write failed: {e}")
        return ""

def store_research_summary(claim_id: str, research_data: dict) -> str:
    """
    Stores the summarized research findings from Agent 2.
    Expected input: A dict containing a list of 'sources' or the full report structure.
    """
    try:
        r = get_redis_connection()
        key = agent2_key(claim_id)
        
        # We store the whole JSON blob for the research phase as it is hierarchical
        # (List of sources with summaries, dates, etc.)
        r.set(key, json.dumps(research_data))
        r.expire(key, 86400)

        logger.info(f"[REDIS] Agent-2 Research stored at -> {key}")
        return key

    except Exception as e:
        logger.error(f"Redis write failed (Research): {e}")
        return ""