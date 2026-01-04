"""
🎯 Resume / Job Description Analyzer Agent
Enterprise-grade Streamlit Dashboard with LangGraph Backend
"""

import streamlit as st
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agent import analyze_resume
from utils.document_parser import parse_document, validate_file_size
from ui.visualizations import (
    create_criteria_radar_chart,
    create_weighted_bar_chart,
    create_gauge_chart,
    create_skill_comparison_chart
)
from ui.components import (
    render_entity_comparison,
    render_criteria_scores,
    render_improvement_suggestions,
    render_summary_card,
    render_export_buttons
)
from config import Config


# Page Configuration
st.set_page_config(
    page_title="Resume/JD Analyzer | AI-Powered",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)


def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🎯 Resume / JD Analyzer Agent</h1>
        <p style="font-size: 1.2em;">AI-Powered Recruitment Intelligence</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.title("About")
        st.info("""
        **Resume/JD Analyzer** uses LangGraph to:
        
        ✅ Extract entities  
        ✅ Evaluate across 5 criteria  
        ✅ Generate suggestions  
        ✅ Provide AI insights  
        """)
        
        st.divider()
        st.markdown("### ⚙️ Configuration")
        if Config.LLM_PROVIDER == "ollama":
            st.caption(f"🦙 Model: {Config.OLLAMA_MODEL}")
            st.caption(f"🔗 Ollama: {Config.OLLAMA_BASE_URL}")
        else:
            st.caption(f"🤖 Model: {Config.OPENAI_MODEL}")
        
        st.divider()
        st.markdown("### 📊 Criteria Weights")
        for criterion, weight in Config.CRITERIA_WEIGHTS.items():
            st.caption(f"• {criterion.replace('_', ' ').title()}: {weight*100:.0f}%")
    
    # Initialize session state
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
        st.session_state.report = None
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload & Analyze", "📊 Results", "📚 How It Works"])
    
    with tab1:
        render_upload_tab()
    
    with tab2:
        render_results_tab()
    
    with tab3:
        render_how_it_works_tab()


def render_upload_tab():
    st.markdown("## Upload Documents")
    
    col1, col2 = st.columns(2)
    
    # Resume Upload
    with col1:
        st.markdown("### 📄 Resume")
        resume_method = st.radio(
            "Choose method:",
            ["Upload File", "Paste Text"],
            key="resume_method",
            horizontal=True
        )
        
        resume_text = None
        
        if resume_method == "Upload File":
            resume_file = st.file_uploader(
                "Upload Resume (PDF, DOCX, TXT)",
                type=['pdf', 'docx', 'txt'],
                key="resume_file"
            )
            
            if resume_file:
                try:
                    file_content = resume_file.read()
                    validate_file_size(file_content, Config.MAX_FILE_SIZE_MB)
                    resume_text = parse_document(file_content, resume_file.name)
                    st.success(f"✅ {resume_file.name}")
                except Exception as e:
                    st.error(f"❌ {str(e)}")
        else:
            resume_text = st.text_area(
                "Paste Resume Text",
                height=300,
                key="resume_text_input"
            )
    
    # JD Upload
    with col2:
        st.markdown("### 📋 Job Description")
        jd_method = st.radio(
            "Choose method:",
            ["Upload File", "Paste Text"],
            key="jd_method",
            horizontal=True
        )
        
        jd_text = None
        
        if jd_method == "Upload File":
            jd_file = st.file_uploader(
                "Upload JD (PDF, DOCX, TXT)",
                type=['pdf', 'docx', 'txt'],
                key="jd_file"
            )
            
            if jd_file:
                try:
                    file_content = jd_file.read()
                    validate_file_size(file_content, Config.MAX_FILE_SIZE_MB)
                    jd_text = parse_document(file_content, jd_file.name)
                    st.success(f"✅ {jd_file.name}")
                except Exception as e:
                    st.error(f"❌ {str(e)}")
        else:
            jd_text = st.text_area(
                "Paste JD Text",
                height=300,
                key="jd_text_input"
            )
    
    st.divider()
    
    # Analyze Button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
    
    with col_btn2:
        analyze_button = st.button(
            "🚀 Analyze Resume vs Job Description",
            type="primary",
            width='stretch',
            disabled=not (resume_text and jd_text and len(str(resume_text)) > 10 and len(str(jd_text)) > 10)
        )
    
    # Run Analysis
    if analyze_button:
        with st.spinner("🔄 Running analysis..."):
            try:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("📥 Validating...")
                progress_bar.progress(20)
                
                status_text.text("🔍 Extracting entities...")
                progress_bar.progress(40)
                
                report = analyze_resume(resume_text, jd_text)
                
                progress_bar.progress(80)
                status_text.text("💡 Generating suggestions...")
                
                progress_bar.progress(100)
                
                st.session_state.analysis_complete = True
                st.session_state.report = report
                
                progress_bar.empty()
                status_text.empty()
                
                st.success("✅ Analysis Complete! View results in the 'Results' tab.")
                st.balloons()
            
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")


def render_results_tab():
    if not st.session_state.analysis_complete or not st.session_state.report:
        st.info("👈 Upload documents and run analysis first")
        return
    
    report = st.session_state.report
    
    if report.get('status') == 'error':
        st.error(f"❌ {report.get('error')}")
        return
    
    # Summary
    summary = report['summary']
    render_summary_card(summary['final_score'], summary['classification'])
    
    # Visualizations
    col1, col2 = st.columns([1, 1])
    
    with col1:
        gauge_fig = create_gauge_chart(summary['final_score'], summary['classification'])
        st.plotly_chart(gauge_fig, width='stretch')
    
    with col2:
        radar_fig = create_criteria_radar_chart(report['criteria_scores'])
        st.plotly_chart(radar_fig, width='stretch')
    
    st.divider()
    
    # Weighted bar
    bar_fig = create_weighted_bar_chart(report['criteria_scores'])
    st.plotly_chart(bar_fig, width='stretch')
    
    st.divider()
    
    # Entity comparison
    st.markdown("## 🔍 Entity Analysis")
    render_entity_comparison(
        report['extracted_entities']['resume'],
        report['extracted_entities']['job_description']
    )
    
    st.divider()
    
    # Skills
    skill_fig = create_skill_comparison_chart(
        report['extracted_entities']['resume']['skills'],
        report['extracted_entities']['job_description']['skills']
    )
    st.plotly_chart(skill_fig, width='stretch')
    
    st.divider()
    
    # Detailed scores
    render_criteria_scores(report['criteria_scores'])
    
    st.divider()
    
    # Suggestions
    render_improvement_suggestions(report['improvement_suggestions'])
    
    st.divider()
    
    # Export
    st.markdown("### 📥 Export Results")
    render_export_buttons(report)


def render_how_it_works_tab():
    st.markdown("## 🧠 How It Works")
    
    st.markdown("""
    This analyzer uses **LangGraph** to orchestrate a 6-node evaluation pipeline:
    
    ```
    [1] Input Validation
           ↓
    [2] Entity Extraction (Skills, Experience, Education)
           ↓
    [3] Criteria Evaluation (5 weighted dimensions)
           ↓
    [4] Match Scoring & Classification
           ↓
    [5] Improvement Recommendations
           ↓
    [6] Report Generation
    ```
    """)
    
    st.divider()
    
    st.markdown("### ⚖️ Scoring Criteria")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **1. Skill Overlap (40%)**  
        Matches resume vs JD skills
        
        **2. Experience Match (25%)**  
        Compares years of experience
        
        **3. Education Fit (15%)**  
        PhD > Master's > Bachelor's
        """)
    
    with col2:
        st.markdown("""
        **4. Keyword Relevance (10%)**  
        ATS-style keyword matching
        
        **5. Certifications (10%)**  
        Professional credentials bonus
        """)
    
    st.divider()
    
    st.markdown("### 🎯 Classifications")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.success("**🟢 Strong Fit**  \n≥75%  \nInterview ready")
    
    with col2:
        st.warning("**🟡 Partial Fit**  \n50-74%  \nNeeds development")
    
    with col3:
        st.error("**🔴 Weak Fit**  \n<50%  \nSignificant gaps")


if __name__ == "__main__":
    main()
