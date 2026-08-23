@echo off
REM Set your Gemini API key here or as environment variable
REM Get key at: https://aistudio.google.com/
set GEMINI_API_KEY=your_api_key_here
cd /d C:\Users\Adwaith Binoy\.gemini\antigravity\scratch\smart_resume_screener
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000