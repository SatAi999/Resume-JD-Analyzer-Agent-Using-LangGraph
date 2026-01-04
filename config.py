"""
Configuration management for Resume/JD Analyzer Agent
Centralized settings for models, weights, and thresholds
"""

import os
from typing import Dict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Central configuration for the Resume/JD Analyzer"""
    
    # LLM Provider Configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # "openai" or "ollama"
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Ollama Configuration (for local Llama models)
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")  # or llama2, llama3, etc.
    
    # LangSmith Configuration (Optional)
    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY", "")
    LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "resume-jd-analyzer")
    
    # File Upload Settings
    MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    SUPPORTED_FORMATS = ["pdf", "docx", "txt"]
    
    # Scoring Criteria Weights (Must sum to 100%)
    CRITERIA_WEIGHTS: Dict[str, float] = {
        "skill_overlap": 0.40,      # 40%
        "experience_match": 0.25,   # 25%
        "education_fit": 0.15,      # 15%
        "keyword_relevance": 0.10,  # 10%
        "certifications_bonus": 0.10 # 10%
    }
    
    # Classification Thresholds
    CLASSIFICATION_THRESHOLDS = {
        "strong_fit": 75,    # >= 75% is Strong Fit
        "partial_fit": 50,   # 50-74% is Partial Fit
        # < 50% is Weak Fit
    }
    
    # LLM Temperature Settings
    TEMPERATURE_EXTRACTION = 0.0  # Deterministic for entity extraction
    TEMPERATURE_EVALUATION = 0.3  # Slightly creative for evaluation
    TEMPERATURE_SUGGESTIONS = 0.7 # More creative for recommendations
    
    # Token Limits
    MAX_TOKENS_EXTRACTION = 2000
    MAX_TOKENS_EVALUATION = 1500
    MAX_TOKENS_SUGGESTIONS = 2000
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration settings"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set. Please check .env file")
        
        # Validate weights sum to 1.0
        weights_sum = sum(cls.CRITERIA_WEIGHTS.values())
        if not (0.99 <= weights_sum <= 1.01):  # Allow small floating point errors
            raise ValueError(f"Criteria weights must sum to 1.0, got {weights_sum}")
        
        return True


# Validate on import
Config.validate()
