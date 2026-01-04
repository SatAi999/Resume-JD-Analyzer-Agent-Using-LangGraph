"""
LangGraph Agent Graph Builder
Orchestrates the multi-node evaluation pipeline
"""

from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import (
    input_node,
    entity_extraction_node,
    criteria_evaluation_node,
    match_scoring_node,
    improvement_recommendation_node,
    report_node
)


def create_resume_analyzer_graph():
    """
    Create and compile the LangGraph workflow
    
    Returns:
        Compiled StateGraph ready for execution
    """
    
    # Initialize graph with AgentState
    workflow = StateGraph(AgentState)
    
    # Add nodes to the graph
    workflow.add_node("input_validation", input_node)
    workflow.add_node("entity_extraction", entity_extraction_node)
    workflow.add_node("criteria_evaluation", criteria_evaluation_node)
    workflow.add_node("match_scoring", match_scoring_node)
    workflow.add_node("improvement_recommendations", improvement_recommendation_node)
    workflow.add_node("report_generation", report_node)
    
    # Define the sequential flow
    workflow.set_entry_point("input_validation")
    
    # Add conditional edge from input validation
    def check_input_status(state: AgentState):
        if state.get("processing_status") == "error":
            return "end"
        return "continue"
    
    workflow.add_conditional_edges(
        "input_validation",
        check_input_status,
        {
            "continue": "entity_extraction",
            "end": END
        }
    )
    
    # Sequential flow for successful processing
    workflow.add_edge("entity_extraction", "criteria_evaluation")
    workflow.add_edge("criteria_evaluation", "match_scoring")
    workflow.add_edge("match_scoring", "improvement_recommendations")
    workflow.add_edge("improvement_recommendations", "report_generation")
    workflow.add_edge("report_generation", END)
    
    # Compile the graph
    app = workflow.compile()
    
    return app


# Create the graph instance
resume_analyzer_agent = create_resume_analyzer_graph()


def analyze_resume(resume_text: str, jd_text: str) -> dict:
    """
    Main entry point for resume analysis
    
    Args:
        resume_text: Full text of the resume
        jd_text: Full text of the job description
        
    Returns:
        Complete analysis report as dictionary
    """
    
    # Initialize state
    initial_state = {
        "resume_text": resume_text,
        "jd_text": jd_text,
        "resume_entities": None,
        "jd_entities": None,
        "skill_overlap_score": None,
        "experience_match_score": None,
        "education_fit_score": None,
        "keyword_relevance_score": None,
        "certifications_bonus_score": None,
        "final_match_score": 0.0,
        "classification": "",
        "improvement_suggestions": [],
        "final_report": None,
        "processing_status": "initializing",
        "error_message": None
    }
    
    print("\n" + "="*60)
    print("🚀 RESUME/JD ANALYZER AGENT - STARTING ANALYSIS")
    print("="*60 + "\n")
    
    # Execute the graph
    result = resume_analyzer_agent.invoke(initial_state)
    
    print("\n" + "="*60)
    print("✅ ANALYSIS COMPLETE")
    print("="*60 + "\n")
    
    # Return the final report
    if result.get("processing_status") == "error":
        return {
            "error": result.get("error_message", "Unknown error occurred"),
            "status": "error"
        }
    
    return result.get("final_report", {})
