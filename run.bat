@echo off
echo Installing backend requirements...
pip install -r backend\requirements.txt

echo Starting Backend...
start cmd /k "python -m uvicorn backend.main:app --reload"

echo Starting Frontend...
start cmd /k "streamlit run frontend\app.py"

echo Both services started!
