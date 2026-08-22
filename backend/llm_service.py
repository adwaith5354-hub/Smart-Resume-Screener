import json

def extract_skills_and_score(resume_text: str, job_description_text: str) -> dict:
    # This is a stub for an actual LLM integration
    # The prompt would be something like:
    # "Compare the following resume with this job description and rate fit on 1-10 with justification."
    
    # Mocking LLM behavior
    mock_response = {
        "skills": ["Python", "JavaScript", "React", "SQL"],
        "match_score": 8.5,
        "justification": "The candidate has strong skills in Python and React, which aligns well with the job requirements. However, they lack some backend deployment experience."
    }
    return mock_response
