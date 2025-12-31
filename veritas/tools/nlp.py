from crewai_tools import tool
import spacy
import json
from veritas.config import Config, logger

# Global model cache
_nlp_model = None

def get_nlp_model():
    """Lazy load the SpaCy model to prevent import bottlenecks."""
    global _nlp_model
    if _nlp_model is None:
        try:
            logger.info(f"Loading SpaCy model: {Config.SPACY_MODEL}...")
            _nlp_model = spacy.load(Config.SPACY_MODEL)
            logger.info("SpaCy model loaded successfully.")
        except OSError:
            logger.error(f"Model '{Config.SPACY_MODEL}' not found. Please run: python -m spacy download {Config.SPACY_MODEL}")
            raise
    return _nlp_model

INTENSIFIERS = {
    "very", "extremely", "highly", "deeply", "incredibly",
    "absolutely", "totally", "completely", "utterly",
    "unbelievably", "insanely", "literally", "massive"
}

@tool("spacy_claim_analyzer_tool")
def spacy_claim_analyzer_tool(claim: str) -> str:
    """
    Analyzes a claim using SpaCy linguistic structure to extract named entities
    and compute a sensationalism score based on grammar, syntax, and word choice.
    Returns a JSON string with 'entities', 'sensationalism_score', and 'analysis'.
    """
    if not claim or not claim.strip():
        return json.dumps({"error": "No text provided.", "sensationalism_score": 0})

    try:
        nlp = get_nlp_model()
        doc = nlp(claim)

        # 1. Named Entity Extraction
        entities = list(set([ent.text for ent in doc.ents])) # Deduplicate

        # 2. Structural Metrics
        token_count = len(doc) if len(doc) > 0 else 1
        
        adj_count = sum(1 for t in doc if t.pos_ == "ADJ")
        adv_count = sum(1 for t in doc if t.pos_ == "ADV")
        
        intensifier_count = sum(1 for t in doc if t.lemma_.lower() in INTENSIFIERS)
        exclamation_score = min(claim.count("!") * 10, 30)

        # Imperative detection
        imperative_score = 0
        for sent in doc.sents:
            if sent[0].pos_ == "VERB" and sent[0].tag_ == "VB":
                imperative_score += 10

        # Short sentence punchiness
        short_sentence_bonus = sum(5 for sent in doc.sents if len(sent) <= 6)

        # Entity density
        entity_density = len(doc.ents) / token_count
        entity_score = min(entity_density * 40, 20)

        # 3. Density-Based Emotion Score
        modifier_density = (adj_count + adv_count) / token_count
        modifier_score = min(modifier_density * 60, 30)
        intensifier_score = min(intensifier_count * 8, 20)

        # 4. Final Sensationalism Score
        raw_score = (
            modifier_score + 
            intensifier_score + 
            exclamation_score + 
            imperative_score + 
            short_sentence_bonus + 
            entity_score
        )
        sensationalism_score = min(int(raw_score), 100)

        # 5. Qualitative Interpretation
        if sensationalism_score < 30:
            analysis = "Neutral and informational."
        elif sensationalism_score < 60:
            analysis = "Moderately emotive or headline-style."
        else:
            analysis = "Highly sensationalized and emotionally amplified."

        result = {
            "entities": entities,
            "sensationalism_score": sensationalism_score,
            "analysis": analysis
        }
        
        logger.info(f"Analyzed claim: score={sensationalism_score}")
        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Error in spacy_claim_analyzer_tool: {e}")
        return json.dumps({"error": str(e)})