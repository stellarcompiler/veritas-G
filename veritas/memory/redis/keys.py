def agent1_key(claim_id: str) -> str:
    return f"agent1:claim:{claim_id}"

def agent2_key(claim_id: str) -> str:
    """Key for Agent 2 (Research) Output"""
    return f"veritas:run:{claim_id}:agent2:research"