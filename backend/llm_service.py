import os
import json
from google import genai
from google.genai import types

def get_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Warning: GEMINI_API_KEY not set. Using dummy client.")
        return None
    return genai.Client(api_key=api_key)

def parse_resume_text(text: str) -> dict:
    client = get_client()
    if not client:
        return {"name": "Unknown", "email": "unknown@example.com", "skills": "N/A", "experience": "N/A", "education": "N/A"}
    
    prompt = f\"\"\"
    Extract the following information from the resume text provided below.
    Format the output as a JSON object with the following keys:
    - name (string)
    - email (string)
    - skills (string, comma separated list)
    - experience (string, brief summary)
    - education (string, brief summary)

    Resume Text:
    {text}
    \"\"\"
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"LLM Error: {e}")
        return {"name": "Error", "email": "error", "skills": "", "experience": "", "education": ""}

def score_resume(resume_text: str, job_description: str) -> dict:
    client = get_client()
    if not client:
        return {"score": 5, "justification": "Mock score due to missing API key."}
        
    prompt = f\"\"\"
    Compare the following resume with this job description and rate the fit on a scale of 1 to 10 (where 10 is a perfect match).
    Provide a justification for the score.
    Format the output as a JSON object with the keys:
    - score (integer)
    - justification (string)

    Job Description:
    {job_description}

    Resume Text:
    {resume_text}
    \"\"\"
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"LLM Error: {e}")
        return {"score": 0, "justification": f"Error calculating score: {e}"}
