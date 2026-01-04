"""
State management for LangGraph Agent
Defines the shared state structure that flows through all nodes
"""

from typing import TypedDict, List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ExtractedEntities:
    """Structured entities extracted from resume or JD"""
    skills: List[str] = field(default_factory=list)
    experience_years: int = 0
    education_level: str = "Unknown"
    certifications: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    raw_text: str = ""


@dataclass
class CriteriaScore:
    """Score for a single evaluation criterion"""
    score: float  # 0-100
    reasoning: str
    weight: float
    weighted_score: float


class AgentState(TypedDict):
    """
    Shared state that flows through all LangGraph nodes
    Each node reads and updates this state
    """
    
    # Input documents
    resume_text: str
    jd_text: str
    
    # Extracted entities
    resume_entities: Optional[ExtractedEntities]
    jd_entities: Optional[ExtractedEntities]
    
    # Criteria evaluation scores
    skill_overlap_score: Optional[CriteriaScore]
    experience_match_score: Optional[CriteriaScore]
    education_fit_score: Optional[CriteriaScore]
    keyword_relevance_score: Optional[CriteriaScore]
    certifications_bonus_score: Optional[CriteriaScore]
    
    # Final results
    final_match_score: float
    classification: str  # "Strong Fit" | "Partial Fit" | "Weak Fit"
    
    # Improvement suggestions
    improvement_suggestions: List[Dict[str, Any]]
    
    # Full report
    final_report: Optional[Dict[str, Any]]
    
    # Processing metadata
    processing_status: str  # "initializing" | "extracting" | "evaluating" | "completed" | "error"
    error_message: Optional[str]
