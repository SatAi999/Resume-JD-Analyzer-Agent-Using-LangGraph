"""
LangGraph Agent Nodes
Each node performs a specific step in the resume evaluation pipeline
"""

from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from agent.state import AgentState, ExtractedEntities, CriteriaScore
from config import Config
from utils.text_processor import (
    extract_skills,
    extract_keywords,
    extract_years_of_experience,
    extract_education_level,
    extract_certifications,
    calculate_overlap
)


# Helper function to get LLM based on provider
def _get_llm(temperature: float, max_tokens: int):
    """Get LLM instance based on configuration"""
    if Config.LLM_PROVIDER == "ollama":
        return ChatOllama(
            model=Config.OLLAMA_MODEL,
            base_url=Config.OLLAMA_BASE_URL,
            temperature=temperature,
            num_predict=max_tokens
        )
    else:  # openai
        return ChatOpenAI(
            model=Config.OPENAI_MODEL,
            temperature=temperature,
            api_key=Config.OPENAI_API_KEY,
            max_tokens=max_tokens
        )


# Initialize LLM instances with different temperatures
llm_extraction = _get_llm(Config.TEMPERATURE_EXTRACTION, Config.MAX_TOKENS_EXTRACTION)
llm_evaluation = _get_llm(Config.TEMPERATURE_EVALUATION, Config.MAX_TOKENS_EVALUATION)
llm_suggestions = _get_llm(Config.TEMPERATURE_SUGGESTIONS, Config.MAX_TOKENS_SUGGESTIONS)


def input_node(state: AgentState) -> AgentState:
    """
    Node 1: Input validation and initialization
    Validates that resume and JD text are provided
    """
    print("📥 Node 1: Input Validation")
    
    if not state.get("resume_text") or not state.get("jd_text"):
        state["processing_status"] = "error"
        state["error_message"] = "Resume and Job Description text are required"
        return state
    
    state["processing_status"] = "extracting"
    state["error_message"] = None
    state["final_match_score"] = 0.0
    state["classification"] = ""
    state["improvement_suggestions"] = []
    
    print("✅ Input validated successfully")
    return state


def entity_extraction_node(state: AgentState) -> AgentState:
    """
    Node 2: Extract and normalize entities from Resume and JD
    Uses hybrid approach: rule-based + LLM-enhanced extraction
    """
    print("🔍 Node 2: Entity Extraction")
    
    resume_text = state["resume_text"]
    jd_text = state["jd_text"]
    
    # Extract Resume Entities
    print("  Extracting resume entities...")
    resume_entities = ExtractedEntities(
        skills=extract_skills(resume_text),
        experience_years=extract_years_of_experience(resume_text),
        education_level=extract_education_level(resume_text),
        certifications=extract_certifications(resume_text),
        keywords=extract_keywords(resume_text),
        raw_text=resume_text
    )
    
    # LLM-based intelligent skill extraction for resume
    skill_extraction_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert technical recruiter with deep knowledge of technology, programming, and business skills.

TASK: Extract ALL relevant skills from the text. Include:
✅ Technical skills (Python, Java, AWS, Docker, React, etc.)
✅ Frameworks & libraries (Django, Spring Boot, TensorFlow, etc.)
✅ Tools & platforms (Git, Jenkins, Kubernetes, etc.)
✅ Soft skills (Leadership, Communication, Agile, etc.)
✅ Domain expertise (Machine Learning, Data Science, DevOps, etc.)
✅ Certifications as skills (AWS Certified, PMP, etc.)

EXCLUDE:
❌ Generic action verbs (Developed, Built, Achieved, Managed, Led)
❌ Company names (Google, Microsoft, Amazon as employers)
❌ Job titles (Senior Engineer, Manager, Analyst)
❌ Time periods (2020-2023, January, Present)
❌ Educational degrees (Bachelor, Master, PhD, B.Tech)
❌ Location names (Mumbai, Delhi, Bihar, California)
❌ Generic nouns (Project, Team, System, Platform, Experience)

IMPORTANT: Extract skills based on CONTEXT, not just capitalized words. For example:
- "Built REST APIs using Python and Django" → Extract: REST API, Python, Django (NOT: Built)
- "Achieved 99% uptime using AWS and Kubernetes" → Extract: AWS, Kubernetes (NOT: Achieved)
- "CGPA: 8.5" → Extract: Nothing (CGPA is not a skill)

Return ONLY a valid JSON array of skill strings. Example: ["Python", "AWS", "Machine Learning", "Docker"]"""),
        ("user", "Text to analyze:\n{text}\n\nExtract skills as JSON array:")
    ])
    
    try:
        print("  🤖 Using LLM for intelligent skill extraction...")
        chain = skill_extraction_prompt | llm_extraction
        result = chain.invoke({"text": resume_text[:4000]})  # Increased limit for better context
        
        # Parse LLM response
        import json
        content = result.content.strip()
        
        # Handle markdown code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        llm_skills = json.loads(content)
        
        # Clean and normalize LLM skills
        llm_skills = [skill.strip() for skill in llm_skills if skill.strip()]
        
        # Use LLM skills as primary source, merge with rule-based as fallback
        all_skills = list(set(llm_skills + resume_entities.skills))
        resume_entities.skills = sorted(all_skills, key=str.lower)
        
        print(f"  ✅ LLM extracted {len(llm_skills)} skills, combined with {len(resume_entities.skills)} total")
    except Exception as e:
        print(f"  ⚠️  LLM skill extraction failed, using rule-based fallback: {e}")
    
    state["resume_entities"] = resume_entities
    
    state["resume_entities"] = resume_entities
    
    # Extract JD Entities
    print("  Extracting job description entities...")
    jd_entities = ExtractedEntities(
        skills=extract_skills(jd_text),
        experience_years=extract_years_of_experience(jd_text),
        education_level=extract_education_level(jd_text),
        certifications=extract_certifications(jd_text),
        keywords=extract_keywords(jd_text),
        raw_text=jd_text
    )
    
    # LLM-based intelligent skill extraction for JD
    try:
        print("  🤖 Using LLM for JD skill extraction...")
        result = chain.invoke({"text": jd_text[:4000]})
        content = result.content.strip()
        
        # Handle markdown code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        llm_skills = json.loads(content)
        llm_skills = [skill.strip() for skill in llm_skills if skill.strip()]
        
        # Use LLM skills as primary source
        all_skills = list(set(llm_skills + jd_entities.skills))
        jd_entities.skills = sorted(all_skills, key=str.lower)
        
        print(f"  ✅ LLM extracted {len(llm_skills)} JD skills, combined with {len(jd_entities.skills)} total")
    except Exception as e:
        print(f"  ⚠️  LLM skill extraction failed for JD, using rule-based fallback: {e}")
    
    state["jd_entities"] = jd_entities
    
    print(f"✅ Extracted {len(resume_entities.skills)} resume skills, {len(jd_entities.skills)} JD skills")
    state["processing_status"] = "evaluating"
    return state


def criteria_evaluation_node(state: AgentState) -> AgentState:
    """
    Node 3: Evaluate candidate against multiple weighted criteria
    Each criterion returns a score (0-100) with reasoning
    """
    print("📊 Node 3: Criteria Evaluation")
    
    resume_entities = state["resume_entities"]
    jd_entities = state["jd_entities"]
    weights = Config.CRITERIA_WEIGHTS
    
    # Criterion 1: Skill Overlap (40%)
    print("  Evaluating skill overlap...")
    skill_overlap = calculate_overlap(resume_entities.skills, jd_entities.skills)
    
    # Use LLM for detailed skill analysis
    skill_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert technical recruiter. Analyze the skill match between a candidate and job requirements.
        Provide a detailed reasoning for the skill overlap score and assess the quality of the match."""),
        ("user", """Resume Skills: {resume_skills}
        JD Required Skills: {jd_skills}
        Calculated Overlap: {overlap}%
        
        Provide reasoning for this skill match score in 2-3 sentences. Be specific about strengths and gaps.""")
    ])
    
    try:
        chain = skill_prompt | llm_evaluation
        result = chain.invoke({
            "resume_skills": ", ".join(resume_entities.skills[:30]),
            "jd_skills": ", ".join(jd_entities.skills[:30]),
            "overlap": round(skill_overlap, 1)
        })
        skill_reasoning = result.content.strip()
    except Exception as e:
        skill_reasoning = f"Skill overlap calculated at {skill_overlap:.1f}% based on {len(set(resume_entities.skills) & set(jd_entities.skills))} matching skills."
    
    state["skill_overlap_score"] = CriteriaScore(
        score=skill_overlap,
        reasoning=skill_reasoning,
        weight=weights["skill_overlap"],
        weighted_score=skill_overlap * weights["skill_overlap"]
    )
    
    # Criterion 2: Experience Match (25%)
    print("  Evaluating experience match...")
    resume_exp = resume_entities.experience_years
    jd_exp = jd_entities.experience_years
    
    if jd_exp == 0:
        experience_score = 85.0 if resume_exp > 0 else 70.0
        exp_reasoning = f"Candidate has {resume_exp} years of experience. JD does not specify required experience."
    elif resume_exp >= jd_exp:
        experience_score = min(100.0, 80.0 + (resume_exp - jd_exp) * 5)
        exp_reasoning = f"Candidate exceeds requirement with {resume_exp} years vs {jd_exp} years required."
    else:
        gap = jd_exp - resume_exp
        experience_score = max(0, 80.0 - gap * 15)
        exp_reasoning = f"Candidate has {resume_exp} years, but JD requires {jd_exp} years. Gap of {gap} years."
    
    state["experience_match_score"] = CriteriaScore(
        score=experience_score,
        reasoning=exp_reasoning,
        weight=weights["experience_match"],
        weighted_score=experience_score * weights["experience_match"]
    )
    
    # Criterion 3: Education Fit (15%)
    print("  Evaluating education fit...")
    edu_hierarchy = {"phd": 5, "master's": 4, "bachelor's": 3, "associate": 2, "high school": 1, "unknown": 0}
    resume_edu_level = edu_hierarchy.get(resume_entities.education_level.lower(), 0)
    jd_edu_level = edu_hierarchy.get(jd_entities.education_level.lower(), 0)
    
    if jd_edu_level == 0:
        education_score = 75.0 if resume_edu_level > 0 else 60.0
        edu_reasoning = f"Candidate has {resume_entities.education_level} education. JD does not specify requirements."
    elif resume_edu_level >= jd_edu_level:
        education_score = 90.0 + (resume_edu_level - jd_edu_level) * 5
        edu_reasoning = f"Candidate meets/exceeds requirement: {resume_entities.education_level} vs {jd_entities.education_level} required."
    else:
        education_score = max(40, 70.0 - (jd_edu_level - resume_edu_level) * 15)
        edu_reasoning = f"Candidate has {resume_entities.education_level}, but JD prefers {jd_entities.education_level}."
    
    state["education_fit_score"] = CriteriaScore(
        score=education_score,
        reasoning=edu_reasoning,
        weight=weights["education_fit"],
        weighted_score=education_score * weights["education_fit"]
    )
    
    # Criterion 4: Keyword Relevance (10%)
    print("  Evaluating keyword relevance...")
    keyword_overlap = calculate_overlap(resume_entities.keywords, jd_entities.keywords)
    keyword_reasoning = f"Resume keywords match {keyword_overlap:.1f}% with JD. Strong alignment indicates good cultural and domain fit."
    
    state["keyword_relevance_score"] = CriteriaScore(
        score=keyword_overlap,
        reasoning=keyword_reasoning,
        weight=weights["keyword_relevance"],
        weighted_score=keyword_overlap * weights["keyword_relevance"]
    )
    
    # Criterion 5: Certifications Bonus (10%)
    print("  Evaluating certifications...")
    matching_certs = set([c.lower() for c in resume_entities.certifications]) & set([c.lower() for c in jd_entities.certifications])
    
    if jd_entities.certifications:
        cert_score = (len(matching_certs) / len(jd_entities.certifications)) * 100
    elif resume_entities.certifications:
        cert_score = 80.0  # Bonus for having certs even if not required
    else:
        cert_score = 60.0
    
    if matching_certs:
        cert_reasoning = f"Candidate has {len(matching_certs)} matching certification(s): {', '.join(matching_certs)}"
    elif resume_entities.certifications:
        cert_reasoning = f"Candidate has {len(resume_entities.certifications)} certifications, adding professional credibility."
    else:
        cert_reasoning = "No certifications listed on resume."
    
    state["certifications_bonus_score"] = CriteriaScore(
        score=cert_score,
        reasoning=cert_reasoning,
        weight=weights["certifications_bonus"],
        weighted_score=cert_score * weights["certifications_bonus"]
    )
    
    print("✅ All criteria evaluated")
    return state


def match_scoring_node(state: AgentState) -> AgentState:
    """
    Node 4: Aggregate scores and classify candidate fit
    """
    print("🎯 Node 4: Match Scoring & Classification")
    
    # Calculate final weighted score
    final_score = (
        state["skill_overlap_score"].weighted_score +
        state["experience_match_score"].weighted_score +
        state["education_fit_score"].weighted_score +
        state["keyword_relevance_score"].weighted_score +
        state["certifications_bonus_score"].weighted_score
    )
    
    state["final_match_score"] = round(final_score, 2)
    
    # Classify candidate
    if final_score >= Config.CLASSIFICATION_THRESHOLDS["strong_fit"]:
        classification = "Strong Fit"
        emoji = "🟢"
    elif final_score >= Config.CLASSIFICATION_THRESHOLDS["partial_fit"]:
        classification = "Partial Fit"
        emoji = "🟡"
    else:
        classification = "Weak Fit"
        emoji = "🔴"
    
    state["classification"] = classification
    
    print(f"✅ Final Score: {final_score:.2f}% - {emoji} {classification}")
    return state


def improvement_recommendation_node(state: AgentState) -> AgentState:
    """
    Node 5: Generate actionable improvement suggestions
    Based on gaps between Resume and JD
    """
    print("💡 Node 5: Generating Improvement Recommendations")
    
    resume_entities = state["resume_entities"]
    jd_entities = state["jd_entities"]
    
    suggestions = []
    
    # Skill gap analysis
    resume_skills_lower = set([s.lower() for s in resume_entities.skills])
    jd_skills_lower = set([s.lower() for s in jd_entities.skills])
    missing_skills = jd_skills_lower - resume_skills_lower
    
    if missing_skills:
        suggestions.append({
            "priority": "High",
            "category": "Skills",
            "title": "Add Missing Technical Skills",
            "description": f"Consider adding these skills from the JD to your resume: {', '.join(list(missing_skills)[:10])}",
            "impact": "Increases ATS match rate and recruiter attention"
        })
    
    # Experience gap
    exp_score = state["experience_match_score"].score
    if exp_score < 70:
        suggestions.append({
            "priority": "High",
            "category": "Experience",
            "title": "Highlight Relevant Experience",
            "description": f"JD requires {jd_entities.experience_years} years. Emphasize projects, internships, or relevant work that demonstrates equivalent experience.",
            "impact": "Compensates for experience gap"
        })
    
    # Education gap
    edu_score = state["education_fit_score"].score
    if edu_score < 70:
        suggestions.append({
            "priority": "Medium",
            "category": "Education",
            "title": "Address Education Requirements",
            "description": f"JD prefers {jd_entities.education_level}. Consider mentioning relevant coursework, certifications, or ongoing education.",
            "impact": "Shows commitment to continuous learning"
        })
    
    # Keyword optimization
    keyword_score = state["keyword_relevance_score"].score
    if keyword_score < 60:
        jd_keywords = set(jd_entities.keywords[:20])
        resume_keywords = set(resume_entities.keywords[:20])
        missing_keywords = jd_keywords - resume_keywords
        
        suggestions.append({
            "priority": "Medium",
            "category": "Keywords",
            "title": "Optimize for ATS Keywords",
            "description": f"Include these JD keywords naturally in your resume: {', '.join(list(missing_keywords)[:8])}",
            "impact": "Improves ATS parsing and keyword matching"
        })
    
    # Certifications
    cert_score = state["certifications_bonus_score"].score
    if cert_score < 60 and jd_entities.certifications:
        suggestions.append({
            "priority": "Medium",
            "category": "Certifications",
            "title": "Consider Relevant Certifications",
            "description": f"JD mentions: {', '.join(jd_entities.certifications)}. These would strengthen your application.",
            "impact": "Demonstrates specialized expertise"
        })
    
    # Use LLM for additional strategic suggestions
    suggestion_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a professional resume coach and recruiter. Provide 2-3 strategic, actionable suggestions 
        to improve this candidate's resume for the target job. Focus on framing, formatting, and strategic positioning."""),
        ("user", """Resume Highlights: {resume_summary}
        JD Requirements: {jd_summary}
        Current Match Score: {score}%
        
        Provide 2-3 brief, specific suggestions (1-2 sentences each).""")
    ])
    
    try:
        chain = suggestion_prompt | llm_suggestions
        result = chain.invoke({
            "resume_summary": f"Skills: {', '.join(resume_entities.skills[:15])}, {resume_entities.experience_years} years exp",
            "jd_summary": f"Requires: {', '.join(jd_entities.skills[:15])}, {jd_entities.experience_years} years exp",
            "score": state["final_match_score"]
        })
        
        llm_suggestions_text = result.content.strip()
        
        # Parse LLM suggestions
        for i, suggestion_text in enumerate(llm_suggestions_text.split('\n')):
            if suggestion_text.strip() and len(suggestion_text) > 20:
                suggestions.append({
                    "priority": "Low",
                    "category": "Strategic",
                    "title": f"Strategic Improvement #{i+1}",
                    "description": suggestion_text.strip().lstrip('1234567890.-•* '),
                    "impact": "Enhances overall presentation"
                })
    except Exception as e:
        print(f"  ⚠️  LLM suggestion generation failed: {e}")
    
    # Sort by priority
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    suggestions.sort(key=lambda x: priority_order.get(x["priority"], 3))
    
    state["improvement_suggestions"] = suggestions[:8]  # Limit to top 8
    
    print(f"✅ Generated {len(state['improvement_suggestions'])} improvement suggestions")
    return state


def report_node(state: AgentState) -> AgentState:
    """
    Node 6: Generate final structured report
    """
    print("📄 Node 6: Generating Final Report")
    
    report = {
        "summary": {
            "final_score": state["final_match_score"],
            "classification": state["classification"],
            "timestamp": "2026-01-05"  # Could use datetime.now()
        },
        "extracted_entities": {
            "resume": {
                "skills": state["resume_entities"].skills,
                "experience_years": state["resume_entities"].experience_years,
                "education_level": state["resume_entities"].education_level,
                "certifications": state["resume_entities"].certifications,
                "total_keywords": len(state["resume_entities"].keywords)
            },
            "job_description": {
                "skills": state["jd_entities"].skills,
                "experience_years": state["jd_entities"].experience_years,
                "education_level": state["jd_entities"].education_level,
                "certifications": state["jd_entities"].certifications,
                "total_keywords": len(state["jd_entities"].keywords)
            }
        },
        "criteria_scores": {
            "skill_overlap": {
                "score": state["skill_overlap_score"].score,
                "weight": state["skill_overlap_score"].weight,
                "weighted_score": state["skill_overlap_score"].weighted_score,
                "reasoning": state["skill_overlap_score"].reasoning
            },
            "experience_match": {
                "score": state["experience_match_score"].score,
                "weight": state["experience_match_score"].weight,
                "weighted_score": state["experience_match_score"].weighted_score,
                "reasoning": state["experience_match_score"].reasoning
            },
            "education_fit": {
                "score": state["education_fit_score"].score,
                "weight": state["education_fit_score"].weight,
                "weighted_score": state["education_fit_score"].weighted_score,
                "reasoning": state["education_fit_score"].reasoning
            },
            "keyword_relevance": {
                "score": state["keyword_relevance_score"].score,
                "weight": state["keyword_relevance_score"].weight,
                "weighted_score": state["keyword_relevance_score"].weighted_score,
                "reasoning": state["keyword_relevance_score"].reasoning
            },
            "certifications_bonus": {
                "score": state["certifications_bonus_score"].score,
                "weight": state["certifications_bonus_score"].weight,
                "weighted_score": state["certifications_bonus_score"].weighted_score,
                "reasoning": state["certifications_bonus_score"].reasoning
            }
        },
        "improvement_suggestions": state["improvement_suggestions"]
    }
    
    state["final_report"] = report
    state["processing_status"] = "completed"
    
    print("✅ Report generation complete")
    return state
