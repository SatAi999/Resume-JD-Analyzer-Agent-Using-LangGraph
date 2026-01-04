"""
Test LLM-based intelligent skill extraction
This tests the REAL power of using Llama for contextual understanding
"""

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
import json

# Test resume text with challenging cases
test_text = """
Senior Software Engineer | Python & Cloud Expert

EXPERIENCE:
• Developed scalable REST APIs using Python, Django, and FastAPI
• Built microservices architecture on AWS (EC2, S3, Lambda, RDS)
• Achieved 99.9% uptime through Kubernetes orchestration and Docker containerization
• Led team of 5 engineers using Agile and Scrum methodologies
• Implemented CI/CD pipelines with Jenkins, GitLab CI, and Terraform
• Created machine learning models using TensorFlow and PyTorch for NLP tasks
• Managed PostgreSQL and MongoDB databases (10M+ records)
• CGPA: 8.5/10

SKILLS:
Python, JavaScript, React, Node.js, AWS, Docker, Kubernetes, Machine Learning

EDUCATION:
Bachelor of Technology in Computer Science
Delhi University, Bihar Campus
"""

# Initialize Llama
llm = ChatOllama(
    model="llama2",
    base_url="http://localhost:11434",
    temperature=0.0,
    num_predict=1000
)

# Skill extraction prompt
prompt = ChatPromptTemplate.from_messages([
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

print("=" * 70)
print("🧪 TESTING LLM-BASED INTELLIGENT SKILL EXTRACTION")
print("=" * 70)
print("\nTest Resume Text:")
print("-" * 70)
print(test_text)
print("-" * 70)

try:
    chain = prompt | llm
    result = chain.invoke({"text": test_text})
    
    print("\n🤖 LLM Raw Response:")
    print("-" * 70)
    print(result.content)
    print("-" * 70)
    
    # Parse response
    content = result.content.strip()
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].split("```")[0].strip()
    
    skills = json.loads(content)
    
    print("\n✅ EXTRACTED SKILLS:")
    print("-" * 70)
    for i, skill in enumerate(sorted(skills), 1):
        print(f"{i:2d}. {skill}")
    
    print("\n" + "=" * 70)
    print("🎯 VALIDATION CHECK")
    print("=" * 70)
    
    # Check for invalid terms that should NOT be extracted
    invalid_terms = ["Developed", "Built", "Achieved", "Led", "Managed", "Created", 
                     "CGPA", "Bihar", "Delhi", "Bachelor", "Senior", "Engineer"]
    
    found_invalid = [term for term in invalid_terms if term in skills]
    
    if found_invalid:
        print(f"❌ Found {len(found_invalid)} invalid terms: {found_invalid}")
    else:
        print("✅ No invalid terms found!")
    
    # Check for valid skills that SHOULD be extracted
    expected_skills = ["Python", "Django", "FastAPI", "AWS", "Kubernetes", "Docker",
                       "Machine Learning", "TensorFlow", "PyTorch", "PostgreSQL", 
                       "MongoDB", "JavaScript", "React", "Node.js", "Jenkins", 
                       "Terraform", "Agile", "Scrum"]
    
    found_expected = [skill for skill in expected_skills if skill in skills]
    missing_expected = [skill for skill in expected_skills if skill not in skills]
    
    print(f"\n✅ Found {len(found_expected)}/{len(expected_skills)} expected skills")
    if missing_expected:
        print(f"⚠️  Missing: {missing_expected}")
    
    print("\n" + "=" * 70)
    print(f"📊 TOTAL: {len(skills)} skills extracted by LLM")
    print("=" * 70)
    print("\n✅ LLM EXTRACTION TEST COMPLETE!")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
