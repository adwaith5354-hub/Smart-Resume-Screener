import os
import json
import re
import google.generativeai as genai
from typing import Dict, Any, List

# Configure Gemini (Ensure GEMINI_API_KEY is set in environment)
api_key = os.environ.get("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# Extended skill database for mock fallback
TECH_SKILLS = [
    # Languages
    "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R",
    # Web/Frontend
    "React", "Vue", "Angular", "Svelte", "Next.js", "Node.js", "Express", "Django", "Flask", "FastAPI", "Spring Boot",
    "HTML", "CSS", "Tailwind", "SASS", "Webpack", "Vite",
    # Cloud/DevOps
    "AWS", "GCP", "Azure", "Docker", "Kubernetes", "Terraform", "Ansible", "Jenkins", "GitLab CI", "GitHub Actions",
    "Prometheus", "Grafana", "ELK", "Datadog",
    # Databases
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch", "DynamoDB", "Cassandra", "Snowflake", "BigQuery",
    # ML/AI
    "Machine Learning", "Deep Learning", "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "XGBoost", "LightGBM",
    "Hugging Face", "Transformers", "LLMs", "RAG", "LangChain", "LlamaIndex", "OpenAI API", "Fine-tuning", "LoRA",
    "MLOps", "MLflow", "Kubeflow", "Weights & Biases", "Ray", "ONNX", "TensorRT",
    # Data
    "Pandas", "NumPy", "Spark", "Airflow", "dbt", "Kafka", "Flink", "Hadoop", "Hive",
    # Other
    "Git", "Linux", "REST API", "GraphQL", "gRPC", "Microservices", "CI/CD", "Testing", "TDD",
]

def extract_skills_from_text(text: str) -> List[str]:
    """Extract skills from resume text using keyword matching."""
    text_lower = text.lower()
    found = []
    for skill in TECH_SKILLS:
        # Use word boundary matching for better accuracy
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found.append(skill)
    return found

def evaluate_resume(resume_text: str, job_description: str) -> Dict[str, Any]:
    """
    Evaluates a resume against a job description using Gemini.
    Returns a dictionary with score, justification, skills, name, email.
    """
    if not api_key:
        # Dynamic fallback mock if no API key is provided
        words = resume_text.split()
        name = " ".join(words[:2]) if len(words) >= 2 else "Unknown Candidate"
        
        # Simple email extraction
        email_match = re.search(r'[\w\.-]+@[\w\.-]+', resume_text)
        email = email_match.group(0) if email_match else "unknown@email.com"

        # Dynamic skill extraction from resume text
        found_skills = extract_skills_from_text(resume_text)
        if not found_skills:
            found_skills = ["Communication", "Problem Solving"]

        # Calculate score based on skill overlap with job description
        job_skills = set(extract_skills_from_text(job_description))
        resume_skills = set(found_skills)
        overlap = len(job_skills.intersection(resume_skills))
        total_job_skills = len(job_skills) if job_skills else 1
        score = int(40 + (overlap / total_job_skills * 50))
        score = min(100, max(10, score))

        return {
            "name": name,
            "email": email,
            "match_score": score,
            "skills": found_skills,
            "justification": f"Mock evaluation (No API Key): Found {len(found_skills)} skills in resume. {overlap}/{total_job_skills} job-relevant skills matched."
        }

    prompt = f"""
    You are an expert technical recruiter. Compare the following resume with the job description.
    Extract the candidate's name, email, and a list of key skills found in the resume.
    Rate the fit on a scale of 1-100 and provide a brief justification (max 3 sentences).
    
    Return the result strictly as a JSON object with the following keys:
    - name (string)
    - email (string)
    - match_score (integer, 1-100)
    - skills (list of strings)
    - justification (string)

    Job Description:
    {job_description}

    Resume:
    {resume_text}
    """
    
    try:
        model = genai.GenerativeModel('gemini-3.6-flash')
        response = model.generate_content(prompt)
        # Parse the JSON response. Strip markdown if present.
        text_resp = response.text
        if text_resp.startswith("```json"):
            text_resp = text_resp[7:]
        if text_resp.endswith("```"):
            text_resp = text_resp[:-3]
        
        result = json.loads(text_resp.strip())
        return result
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return {
             "name": "Unknown",
             "email": "unknown",
             "match_score": 0,
             "skills": [],
             "justification": "Error evaluating resume."
        }
