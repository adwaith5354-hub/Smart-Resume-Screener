# Smart Resume Screener

This is an intelligent resume parsing and screening system that extracts skills from resumes (PDF/Text) and matches them with job descriptions using an LLM.

## Architecture

- **Backend**: Python FastAPI with SQLite for data storage.
- **Frontend**: Next.js (React) for a modern dashboard interface.
- **Data Parsing**: `PyPDF2` for PDF text extraction.
- **LLM Integration**: A service stub is provided in `backend/llm_service.py` to handle prompt formatting and scoring logic.

## LLM Prompts Used

The system uses semantic matching to determine how well a candidate's resume fits a job description.

**Example Prompt**:
> "Compare the following resume with this job description and rate fit on a scale of 1-10 with justification. Also extract the candidate's core skills as a list."

*Note: In the current MVP, the LLM service uses a mock response. You can integrate your preferred LLM provider (e.g., OpenAI, Google Gemini) in `backend/llm_service.py`.*

## Running the Application

### Backend

1. Navigate to the `backend` directory.
2. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Unix: `source venv/bin/activate`
3. Run the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```
4. API docs available at `http://localhost:8000/docs`

### Frontend

1. Navigate to the `frontend` directory.
2. Start the development server:
   ```bash
   npm run dev
   ```
3. Open `http://localhost:3000` in your browser.
