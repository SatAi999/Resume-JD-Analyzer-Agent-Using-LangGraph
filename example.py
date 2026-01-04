"""
Example: How to use the Resume/JD Analyzer programmatically
Run this after setting up your .env file with OPENAI_API_KEY
"""

from agent import analyze_resume

# Sample Resume
resume = """
Jane Smith
Senior Data Scientist

EXPERIENCE
Data Scientist | TechCorp | 2018-Present (6 years)
- Built ML models using Python, TensorFlow, PyTorch
- Deployed to AWS SageMaker
- Led team of 3 data scientists

EDUCATION
Master of Science in Data Science, UC Berkeley, 2018
Bachelor of Science in Computer Science, MIT, 2016

SKILLS
Python, TensorFlow, PyTorch, scikit-learn, AWS, Docker, SQL

CERTIFICATIONS
AWS Certified Machine Learning Specialist
"""

# Sample Job Description
jd = """
Senior Data Scientist - AI Platform

REQUIREMENTS
- 5+ years in data science and machine learning
- Python, TensorFlow, PyTorch, scikit-learn
- Cloud platforms (AWS, GCP, or Azure)
- Master's degree in Computer Science or related field

PREFERRED
- AWS or GCP certifications
- Experience with MLOps tools
"""

# Run Analysis
print("Starting analysis...")
report = analyze_resume(resume, jd)

# Display Results
print(f"\n{'='*60}")
print(f"FINAL SCORE: {report['summary']['final_score']:.2f}%")
print(f"CLASSIFICATION: {report['summary']['classification']}")
print(f"{'='*60}\n")

# Show criteria scores
print("CRITERIA SCORES:")
for criterion, data in report['criteria_scores'].items():
    print(f"  {criterion}: {data['score']:.1f}%")

# Show suggestions
print(f"\nIMPROVEMENT SUGGESTIONS: {len(report['improvement_suggestions'])}")
for i, suggestion in enumerate(report['improvement_suggestions'][:3], 1):
    print(f"  {i}. [{suggestion['priority']}] {suggestion['title']}")

print("\n✅ Analysis complete!")
