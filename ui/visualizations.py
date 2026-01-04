"""
Visualization components for Streamlit dashboard
Charts, graphs, and visual elements for resume analysis
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List


def create_criteria_radar_chart(criteria_scores: Dict) -> go.Figure:
    categories = []
    scores = []
    
    for criterion, data in criteria_scores.items():
        label = criterion.replace('_', ' ').title()
        categories.append(label)
        scores.append(data['score'])
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=categories,
        fill='toself',
        name='Score',
        line=dict(color='rgb(0, 123, 255)', width=2),
        fillcolor='rgba(0, 123, 255, 0.3)'
    ))
    
    fig.add_trace(go.Scatterpolar(
        r=[75] * len(categories),
        theta=categories,
        fill='none',
        name='Strong Fit Threshold',
        line=dict(color='rgb(40, 167, 69)', dash='dash', width=2)
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                ticksuffix='%'
            )
        ),
        showlegend=True,
        title="Multi-Criteria Evaluation Radar",
        height=500,
        font=dict(size=12)
    )
    
    return fig


def create_weighted_bar_chart(criteria_scores: Dict) -> go.Figure:
    categories = []
    weighted_scores = []
    colors = []
    
    for criterion, data in criteria_scores.items():
        label = criterion.replace('_', ' ').title()
        categories.append(label)
        weighted_scores.append(data['weighted_score'])
        
        if data['score'] >= 75:
            colors.append('rgb(40, 167, 69)')
        elif data['score'] >= 50:
            colors.append('rgb(255, 193, 7)')
        else:
            colors.append('rgb(220, 53, 69)')
    
    fig = go.Figure([go.Bar(
        x=weighted_scores,
        y=categories,
        orientation='h',
        marker=dict(color=colors),
        text=[f"{score:.1f}" for score in weighted_scores],
        textposition='auto',
    )])
    
    fig.update_layout(
        title="Weighted Score Contributions",
        xaxis_title="Weighted Score Contribution",
        yaxis_title="Criterion",
        height=400,
        showlegend=False,
        xaxis=dict(range=[0, 50])
    )
    
    return fig


def create_gauge_chart(final_score: float, classification: str) -> go.Figure:
    if classification == "Strong Fit":
        color = "green"
    elif classification == "Partial Fit":
        color = "yellow"
    else:
        color = "red"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=final_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"<b>{classification}</b><br><span style='font-size:0.8em'>Overall Match Score</span>"},
        delta={'reference': 75, 'increasing': {'color': "green"}},
        gauge={
            'axis': {'range': [None, 100], 'ticksuffix': '%'},
            'bar': {'color': color},
            'steps': [
                {'range': [0, 50], 'color': "rgba(220, 53, 69, 0.2)"},
                {'range': [50, 75], 'color': "rgba(255, 193, 7, 0.2)"},
                {'range': [75, 100], 'color': "rgba(40, 167, 69, 0.2)"}
            ],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': final_score
            }
        }
    ))
    
    fig.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=80, b=20)
    )
    
    return fig


def create_skill_comparison_chart(resume_skills: List[str], jd_skills: List[str]) -> go.Figure:
    resume_set = set([s.lower() for s in resume_skills])
    jd_set = set([s.lower() for s in jd_skills])
    
    matching = resume_set & jd_set
    resume_only = resume_set - jd_set
    jd_only = jd_set - resume_set
    
    labels = ['Matching Skills', 'Resume Only', 'JD Only']
    values = [len(matching), len(resume_only), len(jd_only)]
    colors = ['rgb(40, 167, 69)', 'rgb(0, 123, 255)', 'rgb(255, 193, 7)']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=colors),
        hole=.3,
        textinfo='label+value+percent'
    )])
    
    fig.update_layout(
        title="Skills Overlap Analysis",
        height=400
    )
    
    return fig


def create_priority_heatmap(suggestions: List[Dict]) -> go.Figure:
    if not suggestions:
        return None
    
    categories = list(set([s['category'] for s in suggestions]))
    priorities = ['High', 'Medium', 'Low']
    
    matrix = [[0 for _ in categories] for _ in priorities]
    
    for suggestion in suggestions:
        cat_idx = categories.index(suggestion['category'])
        pri_idx = priorities.index(suggestion['priority'])
        matrix[pri_idx][cat_idx] += 1
    
    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=categories,
        y=priorities,
        colorscale=[[0, 'rgb(255,255,255)'], [1, 'rgb(220, 53, 69)']],
        text=matrix,
        texttemplate='%{text}',
        showscale=False
    ))
    
    fig.update_layout(
        title="Improvement Priority Matrix",
        height=300
    )
    
    return fig


def get_classification_emoji(classification: str) -> str:
    emojis = {
        "Strong Fit": "",
        "Partial Fit": "",
        "Weak Fit": ""
    }
    return emojis.get(classification, "")


def get_priority_color(priority: str) -> str:
    colors = {
        "High": "#dc3545",
        "Medium": "#ffc107",
        "Low": "#17a2b8"
    }
    return colors.get(priority, "#6c757d")
