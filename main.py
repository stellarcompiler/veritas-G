import json
import re
import uuid
from crewai import Crew, Process
from veritas.agents.claim_agent import claim_agent
from veritas.agents.researcher_agent import researcher_agent
from veritas.tasks import create_claim_analysis_task, create_research_task
from veritas.memory.redis.writer import store_agent1_output, store_research_summary
from veritas.config import Config, logger

def clean_json_output(output_str: str) -> dict:
    if isinstance(output_str, dict):
        return output_str
    # Remove markdown code blocks if present
    cleaned = re.sub(r"```(json)?", "", str(output_str)).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logger.error("Failed to clean JSON output.")
        return {}

def run_veritas(claim_text: str):
    logger.info("Initializing Veritas Crew...")
    Config.validate()

    run_id = str(uuid.uuid4())[:8]
    logger.info(f"Run ID: {run_id} | Claim: {claim_text[:50]}...")

    # 1. Define Tasks
    analysis_task = create_claim_analysis_task(claim_text)
    research_task = create_research_task(analysis_task)

    # 2. Define Crew (Sequential Process: Claim -> Research)
    crew = Crew(
        agents=[claim_agent, researcher_agent],
        tasks=[analysis_task, research_task],
        process=Process.sequential,
        verbose=True
    )

    # 3. Execution
    try:
        result_raw = crew.kickoff()
        
        logger.info("Crew execution complete. Processing results...")
        
        # ---------------------------------------------------------
        # 4. Handle Agent 1 Output (Claim Analysis)
        # ---------------------------------------------------------
        # Access the specific task output
        claim_output_raw = analysis_task.output.raw_output if hasattr(analysis_task, 'output') else ""
        parsed_claim_result = clean_json_output(claim_output_raw)
        
        if parsed_claim_result:
            store_agent1_output(claim_id=run_id, output=parsed_claim_result)
        
        # ---------------------------------------------------------
        # 5. Handle Agent 2 Output (Research & Summaries)
        # ---------------------------------------------------------
        # The 'result_raw' variable usually contains the final task's output
        # But we can also explicitly access research_task.output
        research_output_raw = research_task.output.raw_output if hasattr(research_task, 'output') else str(result_raw)
        
        # We try to parse it if it's JSON, otherwise wrap it
        parsed_research_result = clean_json_output(research_output_raw)
        if not parsed_research_result:
            # Fallback if the agent didn't output strict JSON
            parsed_research_result = {"raw_report": research_output_raw}

        store_research_summary(claim_id=run_id, research_data=parsed_research_result)

        print("\n" + "="*40)
        print(f"✅ VERITAS RUN COMPLETE (ID: {run_id})")
        print("="*40)
        print(f"Claim Analysis: {parsed_claim_result.get('analysis', 'N/A')}")
        print("-" * 20)
        print("Research Verdict:")
        print(result_raw)
        print("="*40 + "\n")

    except Exception as e:
        logger.error(f"An unexpected error occurred during execution: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Example usage
    sample_claim = (
        "Scientists at a secret lab claimed that crows in Mumbai have learned to mimic mobile phone notifications to steal unattended devices. Viral posts insist the birds coordinate attacks during rush hour, though no official study or authority has confirmed the phenomenon."
    )
    run_veritas(sample_claim)