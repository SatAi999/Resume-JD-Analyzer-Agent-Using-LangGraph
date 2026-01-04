"""
UI components for Streamlit dashboard
Reusable components for displaying results
"""

import streamlit as st
from typing import Dict, List, Any


def render_entity_comparison(resume_entities: Dict, jd_entities: Dict):
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("###  Resume Entities")
        
        st.metric(label="Skills Identified", value=len(resume_entities['skills']))
        st.metric(label="Years of Experience", value=resume_entities['experience_years'])
        st.metric(label="Education Level", value=resume_entities['education_level'])
        
        if resume_entities['certifications']:
            with st.expander(f" Certifications ({len(resume_entities['certifications'])})"):
                for cert in resume_entities['certifications']:
                    st.markdown(f" {cert}")
        
        if resume_entities['skills']:
            with st.expander(f" Skills ({len(resume_entities['skills'])})"):
                skills_text = ", ".join(resume_entities['skills'][:30])
                if len(resume_entities['skills']) > 30:
                    skills_text += f"... (+{len(resume_entities['skills']) - 30} more)"
                st.markdown(skills_text)
    
    with col2:
        st.markdown("###  Job Requirements")
        
        st.metric(label="Required Skills", value=len(jd_entities['skills']))
        st.metric(label="Required Experience", value=f"{jd_entities['experience_years']} years")
        st.metric(label="Preferred Education", value=jd_entities['education_level'])
        
        if jd_entities['certifications']:
            with st.expander(f" Preferred Certifications ({len(jd_entities['certifications'])})"):
                for cert in jd_entities['certifications']:
                    st.markdown(f" {cert}")
        
        if jd_entities['skills']:
            with st.expander(f" Required Skills ({len(jd_entities['skills'])})"):
                skills_text = ", ".join(jd_entities['skills'][:30])
                if len(jd_entities['skills']) > 30:
                    skills_text += f"... (+{len(jd_entities['skills']) - 30} more)"
                st.markdown(skills_text)


def render_criteria_scores(criteria_scores: Dict):
    st.markdown("###  Detailed Criteria Evaluation")
    
    for criterion, data in criteria_scores.items():
        with st.expander(
            f"**{criterion.replace('_', ' ').title()}** - "
            f"{data['score']:.1f}% (Weight: {data['weight']*100:.0f}%)"
        ):
            score = data['score']
            if score >= 75:
                color = ""
                status = "Excellent"
            elif score >= 50:
                color = ""
                status = "Good"
            else:
                color = ""
                status = "Needs Improvement"
            
            st.markdown(f"{color} **{status}** - Score: **{score:.1f}/100**")
            st.progress(score / 100)
            st.markdown("**Analysis:**")
            st.info(data['reasoning'])
            st.markdown(
                f"**Contribution to Final Score:** {data['weighted_score']:.2f} points "
                f"(out of {data['weight']*100:.0f} max)"
            )


def render_improvement_suggestions(suggestions: List[Dict[str, Any]]):
    st.markdown("###  Actionable Improvement Suggestions")
    
    if not suggestions:
        st.info("Great job! No major improvements needed.")
        return
    
    high_priority = [s for s in suggestions if s['priority'] == 'High']
    medium_priority = [s for s in suggestions if s['priority'] == 'Medium']
    low_priority = [s for s in suggestions if s['priority'] == 'Low']
    
    if high_priority:
        st.markdown("#### 🔴 High Priority")
        for i, suggestion in enumerate(high_priority, 1):
            with st.container():
                st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 15px; border-left: 4px solid #dc3545; margin-bottom: 10px; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <h4 style="margin-top: 0; color: #212529;">{i}. {suggestion['title']}</h4>
                    <p style="color: #495057;"><strong>Category:</strong> {suggestion['category']}</p>
                    <p style="color: #212529;">{suggestion['description']}</p>
                    <p style="color: #6c757d;"><em>💡 Impact: {suggestion['impact']}</em></p>
                </div>
                """, unsafe_allow_html=True)
    
    if medium_priority:
        st.markdown("#### 🟡 Medium Priority")
        for i, suggestion in enumerate(medium_priority, 1):
            with st.container():
                st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 15px; border-left: 4px solid #ffc107; margin-bottom: 10px; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <h4 style="margin-top: 0; color: #212529;">{i}. {suggestion['title']}</h4>
                    <p style="color: #495057;"><strong>Category:</strong> {suggestion['category']}</p>
                    <p style="color: #212529;">{suggestion['description']}</p>
                    <p style="color: #6c757d;"><em>💡 Impact: {suggestion['impact']}</em></p>
                </div>
                """, unsafe_allow_html=True)
    
    if low_priority:
        st.markdown("#### 🔵 Low Priority / Strategic")
        for i, suggestion in enumerate(low_priority, 1):
            with st.container():
                st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 15px; border-left: 4px solid #17a2b8; margin-bottom: 10px; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <h4 style="margin-top: 0; color: #212529;">{i}. {suggestion['title']}</h4>
                    <p style="color: #495057;"><strong>Category:</strong> {suggestion['category']}</p>
                    <p style="color: #212529;">{suggestion['description']}</p>
                    <p style="color: #6c757d;"><em>💡 Impact: {suggestion['impact']}</em></p>
                </div>
                """, unsafe_allow_html=True)


def render_summary_card(final_score: float, classification: str):
    emoji_map = {
        "Strong Fit": "",
        "Partial Fit": "",
        "Weak Fit": ""
    }
    
    color_map = {
        "Strong Fit": "#d4edda",
        "Partial Fit": "#fff3cd",
        "Weak Fit": "#f8d7da"
    }
    
    emoji = emoji_map.get(classification, "")
    bg_color = color_map.get(classification, "#e9ecef")
    
    st.markdown(f"""
    <div style="background-color: {bg_color}; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px;">
        <h1 style="margin: 0; font-size: 3em;">{emoji}</h1>
        <h2 style="margin: 10px 0;">{classification}</h2>
        <h1 style="margin: 10px 0; font-size: 2.5em;">{final_score:.1f}%</h1>
        <p style="margin: 0; font-size: 1.1em;">Overall Match Score</p>
    </div>
    """, unsafe_allow_html=True)


def render_export_buttons(report: Dict):
    import json
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        json_str = json.dumps(report, indent=2, default=str)
        st.download_button(
            label=" Download JSON",
            data=json_str,
            file_name="resume_analysis_report.json",
            mime="application/json",
            width='stretch'
        )
    
    with col2:
        suggestions_text = "RESUME IMPROVEMENT SUGGESTIONS\n" + "="*50 + "\n\n"
        for i, suggestion in enumerate(report.get('improvement_suggestions', []), 1):
            suggestions_text += f"{i}. [{suggestion['priority']}] {suggestion['title']}\n"
            suggestions_text += f"   Category: {suggestion['category']}\n"
            suggestions_text += f"   {suggestion['description']}\n"
            suggestions_text += f"   Impact: {suggestion['impact']}\n\n"
        
        st.download_button(
            label=" Download Suggestions",
            data=suggestions_text,
            file_name="improvement_suggestions.txt",
            mime="text/plain",
            width='stretch'
        )
    
    with col3:
        st.button(
            " Copy Summary",
            width='stretch',
            help="Click to copy summary to clipboard",
            on_click=lambda: st.toast("Summary copied!")
        )
