"""
Text processing utilities
Keyword extraction, normalization, and similarity calculations
"""

import re
from typing import List, Set
from collections import Counter


def normalize_text(text: str) -> str:
    """
    Normalize text by removing extra whitespace and standardizing format
    
    Args:
        text: Input text
        
    Returns:
        Normalized text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep alphanumeric and basic punctuation
    text = re.sub(r'[^\w\s\-\.\,\(\)]', '', text)
    return text.strip()


def extract_keywords(text: str, min_length: int = 3) -> List[str]:
    """
    Extract keywords from text
    
    Args:
        text: Input text
        min_length: Minimum keyword length
        
    Returns:
        List of extracted keywords
    """
    # Convert to lowercase and split
    words = normalize_text(text.lower()).split()
    
    # Common stop words to exclude
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
        'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
        'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
        'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
        'what', 'which', 'who', 'when', 'where', 'why', 'how', 'all', 'each',
        'every', 'both', 'few', 'more', 'most', 'other', 'some', 'such', 'no',
        'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very'
    }
    
    # Filter keywords
    keywords = [
        word for word in words
        if len(word) >= min_length and word not in stop_words
    ]
    
    return keywords


def extract_skills(text: str) -> List[str]:
    """
    Extract technical skills from text using curated list and intelligent filtering
    
    Args:
        text: Input text
        
    Returns:
        List of extracted technical skills
    """
    # Comprehensive list of valid technical skills
    valid_tech_skills = {
        # Programming Languages
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'go', 'rust', 'ruby', 
        'php', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'bash', 'shell', 'powershell',
        
        # Web Frameworks & Libraries
        'react', 'angular', 'vue', 'vuejs', 'svelte', 'nextjs', 'next.js', 'gatsby',
        'django', 'flask', 'fastapi', 'spring', 'spring boot', 'express', 'expressjs',
        'node', 'nodejs', 'node.js', 'asp.net', '.net', 'rails', 'laravel', 'symfony',
        
        # Mobile Development
        'react native', 'flutter', 'android', 'ios', 'xamarin', 'ionic',
        
        # Databases
        'sql', 'nosql', 'mysql', 'postgresql', 'postgres', 'mongodb', 'redis', 
        'cassandra', 'dynamodb', 'elasticsearch', 'sqlite', 'oracle', 'mariadb',
        'neo4j', 'graphql', 'couchdb', 'firebase',
        
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'google cloud', 'heroku', 'digitalocean',
        'docker', 'kubernetes', 'k8s', 'jenkins', 'gitlab', 'github actions',
        'terraform', 'ansible', 'puppet', 'chef', 'vagrant', 'ci/cd', 'devops',
        
        # Version Control
        'git', 'github', 'gitlab', 'bitbucket', 'svn',
        
        # Data Science & ML
        'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn', 'pandas', 
        'numpy', 'scipy', 'matplotlib', 'seaborn', 'plotly', 'tableau', 'power bi',
        'machine learning', 'deep learning', 'neural networks', 'nlp', 'computer vision',
        'data science', 'data analysis', 'data engineering', 'etl', 'spark', 'hadoop',
        'airflow', 'kafka', 'bigquery',
        
        # Testing
        'jest', 'mocha', 'pytest', 'junit', 'selenium', 'cypress', 'testng',
        'unittest', 'tdd', 'bdd', 'integration testing', 'unit testing',
        
        # Methodologies
        'agile', 'scrum', 'kanban', 'waterfall', 'lean', 'microservices', 'rest', 
        'restful', 'soap', 'graphql', 'grpc',
        
        # Other Tools & Technologies
        'linux', 'unix', 'nginx', 'apache', 'webpack', 'babel', 'gulp', 'grunt',
        'jira', 'confluence', 'slack', 'vs code', 'vim', 'emacs', 'jupyter',
        'postman', 'swagger', 'rabbitmq', 'celery', 'opencv'
    }
    
    # Multi-word skills to check first
    multi_word_skills = {
        'machine learning', 'deep learning', 'computer vision',
        'natural language processing', 'data science', 'data analysis', 'data engineering',
        'spring boot', 'react native', 'google cloud', 'github actions', 'power bi',
        'neural networks', 'integration testing', 'unit testing', 'rest api'
    }
    
    skills = set()
    text_lower = text.lower()
    
    # WHITELIST APPROACH: Only extract skills from curated lists
    
    # Step 1: Extract multi-word skills (must match exactly)
    for skill in multi_word_skills:
        if skill in text_lower:
            skills.add(skill.title())
    
    # Step 2: Extract single-word skills (ONLY from valid_tech_skills list)
    # This prevents ANY unwanted words from slipping through
    words = re.findall(r'\b[A-Za-z][A-Za-z0-9+#.]*\b', text)
    
    for word in words:
        word_lower = word.lower()
        
        # ONLY add if it's in the valid tech skills list
        if word_lower in valid_tech_skills:
            # Preserve original casing for acronyms (AWS, SQL, etc.)
            if word.isupper() and len(word) >= 2:
                skills.add(word)
            else:
                # Use title case for regular words
                skills.add(word_lower.title())
    
    # Step 3: Remove duplicates (case-insensitive)
    # Keep only one version of each skill
    unique_skills = {}
    for skill in skills:
        skill_key = skill.lower()
        if skill_key not in unique_skills:
            unique_skills[skill_key] = skill
    
    return sorted(list(unique_skills.values()))


def calculate_overlap(list1: List[str], list2: List[str]) -> float:
    """
    Calculate overlap percentage between two lists
    
    Args:
        list1: First list of items
        list2: Second list of items
        
    Returns:
        Overlap percentage (0-100)
    """
    if not list1 or not list2:
        return 0.0
    
    set1 = set(item.lower() for item in list1)
    set2 = set(item.lower() for item in list2)
    
    intersection = set1.intersection(set2)
    union = set1.union(set2)
    
    if not union:
        return 0.0
    
    return (len(intersection) / len(union)) * 100


def extract_years_of_experience(text: str) -> int:
    """
    Extract years of experience from text
    
    Args:
        text: Input text
        
    Returns:
        Estimated years of experience
    """
    # Patterns for experience mentions
    patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+experience',
        r'experience.*?(\d+)\+?\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?).*?experience'
    ]
    
    years = []
    text_lower = text.lower()
    
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        years.extend([int(match) for match in matches])
    
    return max(years) if years else 0


def extract_education_level(text: str) -> str:
    """
    Extract highest education level from text
    
    Args:
        text: Input text
        
    Returns:
        Education level (PhD, Master's, Bachelor's, Associate, High School, Unknown)
    """
    text_lower = text.lower()
    
    education_hierarchy = {
        'phd': ['phd', 'ph.d', 'doctorate', 'doctoral'],
        "master's": ['master', 'mba', 'ms', 'm.s', 'ma', 'm.a'],
        "bachelor's": ['bachelor', 'bs', 'b.s', 'ba', 'b.a', 'bsc', 'btech'],
        'associate': ['associate', 'as', 'a.s', 'aa', 'a.a'],
        'high school': ['high school', 'diploma', 'ged']
    }
    
    for level, keywords in education_hierarchy.items():
        if any(keyword in text_lower for keyword in keywords):
            return level
    
    return 'Unknown'


def extract_certifications(text: str) -> List[str]:
    """
    Extract certifications from text with better filtering
    
    Args:
        text: Input text
        
    Returns:
        List of certifications
    """
    certifications = []
    
    # Known certification names and patterns
    known_certs = {
        # Cloud
        'aws certified solutions architect', 'aws certified developer', 
        'aws certified sysops administrator', 'aws certified cloud practitioner',
        'azure administrator', 'azure developer', 'azure solutions architect',
        'google cloud professional', 'gcp certified',
        
        # Programming & Development
        'python professional certification', 'java certification', 
        'oracle certified professional', 'microsoft certified',
        
        # Project Management
        'pmp', 'prince2', 'csm', 'certified scrum master', 'safe',
        
        # Security
        'cissp', 'ceh', 'certified ethical hacker', 'comptia security+',
        
        # Networking
        'ccna', 'ccnp', 'cisco certified',
        
        # Kubernetes
        'cka', 'certified kubernetes administrator', 'ckad',
        
        # Other
        'certified', 'professional certification'
    }
    
    text_lower = text.lower()
    
    # Look for certification section
    cert_section = re.search(r'certifications?\s*:?\s*(.*?)(?=\n\s*\n|\Z)', text_lower, re.DOTALL | re.IGNORECASE)
    
    if cert_section:
        section_text = cert_section.group(1)
        
        # Extract lines that look like certifications
        lines = section_text.split('\n')
        for line in lines:
            line = line.strip(' -•*')
            if len(line) < 10:  # Skip very short lines
                continue
            
            # Remove dates
            line = re.sub(r'\(?\d{4}\)?', '', line)
            line = re.sub(r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{4}\b', '', line, flags=re.IGNORECASE)
            line = line.strip(' -,')
            
            # Check if contains known cert keywords
            if any(cert in line.lower() for cert in known_certs):
                certifications.append(line.title())
    
    # Also scan full text for known certifications
    for cert in known_certs:
        if cert in text_lower and cert not in [c.lower() for c in certifications]:
            if len(cert) > 3:  # Avoid very short acronyms
                certifications.append(cert.upper() if cert.isupper() else cert.title())
    
    # Remove duplicates and generic terms
    exclude_generic = ['certified', 'certification', 'professional certification']
    filtered = []
    for cert in certifications:
        if cert.lower() not in exclude_generic and len(cert) > 3:
            filtered.append(cert)
    
    return sorted(list(set(filtered)))
