"""
Full integration test with sample resume and job description
Tests the complete analysis pipeline with Llama
"""

from agent import analyze_resume

# Sample Resume
sample_resume = """
John Doe
Senior Python Developer
Email: john.doe@email.com | Phone: 555-0123

PROFESSIONAL SUMMARY
Experienced Python developer with 5+ years in web development and data engineering.
Strong expertise in Django, Flask, FastAPI, and cloud technologies.

EXPERIENCE
Senior Python Developer - Tech Corp (2020-Present)
- Built scalable REST APIs using FastAPI and Django
- Managed PostgreSQL and MongoDB databases
- Deployed applications on AWS using Docker and Kubernetes
- Collaborated with cross-functional teams using Agile methodology

Python Developer - StartupXYZ (2018-2020)
- Developed web applications with Flask and Django
- Implemented CI/CD pipelines with Jenkins
- Worked with MySQL and Redis databases

EDUCATION
Bachelor of Science in Computer Science
University of Technology (2014-2018)

SKILLS
Languages: Python, JavaScript, SQL
Frameworks: Django, Flask, FastAPI, React
Databases: PostgreSQL, MongoDB, MySQL, Redis
DevOps: Docker, Kubernetes, AWS, Jenkins, Git
Other: REST APIs, Microservices, Agile, TDD

CERTIFICATIONS
- AWS Certified Developer - Associate (2022)
- Python Professional Certification (2021)
"""

# Sample Job Description
sample_jd = """
Senior Python Engineer

ABOUT THE ROLE
We're looking for an experienced Python engineer to join our backend team.
You'll be building high-performance APIs and working with modern cloud infrastructure.

REQUIRED QUALIFICATIONS
- 4+ years of professional Python development experience
- Strong experience with Django or FastAPI frameworks
- Expertise in PostgreSQL and database optimization
- Hands-on experience with Docker and Kubernetes
- Cloud platform experience (AWS, Azure, or GCP)
- Bachelor's degree in Computer Science or related field

PREFERRED QUALIFICATIONS
- Experience with microservices architecture
- Knowledge of CI/CD best practices
- AWS certifications
- Experience with Redis or other caching systems
- Agile/Scrum methodology experience

NICE TO HAVE
- React or frontend framework experience
- MongoDB or NoSQL databases
- Master's degree in Computer Science
"""

print("=" * 70)
print("🧪 TESTING RESUME ANALYZER WITH LOCAL LLAMA MODEL")
print("=" * 70)

try:
    print("\n🚀 Starting analysis with Llama2...")
    result = analyze_resume(sample_resume, sample_jd)
    
    print("\n" + "=" * 70)
    print("✅ ANALYSIS COMPLETE!")
    print("=" * 70)
    
    print(f"\n🎯 Overall Match Score: {result['final_match_score']:.1f}%")
    print(f"📊 Classification: {result['classification']}")
    
    print("\n📋 Criteria Breakdown:")
    for criterion in result['criteria_scores']:
        name = criterion['criterion_name'].replace('_', ' ').title()
        score = criterion['score']
        weight = criterion['weight']
        weighted = criterion['weighted_score']
        print(f"  • {name}: {score:.0f}% (weight: {weight:.0%}) = {weighted:.1f} pts")
    
    print("\n🔍 Entity Comparison:")
    print(f"  Resume Skills: {len(result['resume_entities']['skills'])} found")
    print(f"  JD Skills: {len(result['jd_entities']['skills'])} required")
    print(f"  Skill Match: {result['resume_entities']['skills'][:5]}...")
    
    print("\n💡 Top Improvement Suggestions:")
    for i, suggestion in enumerate(result['improvement_suggestions'][:3], 1):
        print(f"  {i}. [{suggestion['priority']}] {suggestion['suggestion'][:80]}...")
    
    print("\n" + "=" * 70)
    print("✅ TEST PASSED! Llama is working perfectly with the analyzer!")
    print("=" * 70)
    
except Exception as e:
    print(f"\n❌ TEST FAILED: {e}")
    import traceback
    traceback.print_exc()
