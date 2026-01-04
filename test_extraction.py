"""
Test the improved skill and certification extraction
"""

from utils.text_processor import extract_skills, extract_certifications

# Sample resume text with noise
sample_resume = """
John Doe
Software Developer
Email: john@email.com
Bihar, India

EDUCATION
Bachelor of Computer Application
Artificial Intelligence Cimage Professional College
CGPA: 8.5

EXPERIENCE
Business Developer Intern - Tech Corp
- Achieved significant growth in sales
- Built backend projects using Python and Django
- Developed CRUD APIs with FastAPI
- Collaborated with teams on React frontend
- Created Campus Skill Exchange Platform
- Designed Civic Supplies Distribution System
- Implemented Credit Card Fraud Detection using Machine Learning

SKILLS
Python, Django, Flask, FastAPI, React, JavaScript, TypeScript
PostgreSQL, MongoDB, Redis, Docker, Kubernetes, AWS
Git, Jenkins, CI/CD, REST API, GraphQL
Deep Learning, TensorFlow, PyTorch, Pandas, NumPy
Agile, Scrum, Backend Development

CERTIFICATIONS
AWS Certified Solutions Architect - Associate (2023)
Python Professional Certification (2022)
Certified Scrum Master (2021)

PROJECTS
- Code Identifier using NLP
- Blockchain Technology Research
- Analytics Dashboard with Plotly
"""

print("=" * 70)
print("🧪 TESTING IMPROVED SKILL EXTRACTION")
print("=" * 70)

skills = extract_skills(sample_resume)
print(f"\n✅ Extracted {len(skills)} valid skills:")
print(", ".join(skills))

print("\n" + "=" * 70)
print("🧪 TESTING IMPROVED CERTIFICATION EXTRACTION")
print("=" * 70)

certs = extract_certifications(sample_resume)
print(f"\n✅ Extracted {len(certs)} certifications:")
for cert in certs:
    print(f"  • {cert}")

print("\n" + "=" * 70)
print("🎯 RESULTS SUMMARY")
print("=" * 70)

# Words that SHOULD NOT appear
bad_words = [
    'AI', 'Achieved', 'Analytics', 'Api', 'Artificial Intelligence', 
    'Bachelor', 'Backend Projects', 'Bihar', 'Blockchain Technology',
    'Bombay', 'Buddy', 'Built', 'Business Developer Intern', 
    'CERTIFICATIONS', 'CGPA', 'CRUD', 'Campus Skill Exchange Platform',
    'Civic Supplies Distribution System', 'Code Identifier', 
    'Collaborated', 'Computer Application', 'Contributed', 'Created',
    'Credit Card Fraud Detection', 'Dec', 'Designed', 'Developed'
]

found_bad = [word for word in bad_words if word.lower() in [s.lower() for s in skills]]

if found_bad:
    print(f"\n⚠️  Still found {len(found_bad)} invalid terms:")
    print(", ".join(found_bad))
else:
    print("\n✅ No invalid terms found!")

print("\n✅ TEST COMPLETE!")
