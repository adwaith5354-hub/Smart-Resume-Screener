# Smart Resume Screener

An intelligent, AI-powered resume screening platform that automatically evaluates candidates against job descriptions using Google's Gemini LLM. Built with FastAPI, Streamlit, and SQLite.

## Overview

Smart Resume Screener solves the tedious, time-consuming process of manually reviewing hundreds of resumes. It uses AI to:

- **Extract structured data** from PDF resumes (name, email, skills, experience)
- **Score candidates** against job descriptions on a 0-100 scale
- **Provide detailed justifications** for each match score
- **Highlight matched keywords** directly in the original PDF
- **Store and manage** candidates in a searchable database

## Features

### AI-Powered Evaluation
- Uses **Google Gemini 3.6 Flash** for intelligent resume analysis
- Extracts candidate name, email, and comprehensive skill list
- Rates fit on a 1-100 scale with natural language justification
- Handles 100+ technical skills with fuzzy matching

### PDF Processing
- Upload PDF resumes directly through the UI
- Original PDF stored in database for reference
- **Keyword highlighting** in yellow on matched skills
- Download both original and highlighted PDFs

### Dual Frontend Options
| Frontend | Tech Stack | Best For |
|----------|------------|----------|
| **Streamlit** | Python | Quick demos, internal tools, data teams |
| **Next.js** | React + TypeScript | Production apps, custom branding |

### Job & Candidate Management
- Create and manage multiple job descriptions
- View all candidates for a specific role
- Sort and filter by match score
- Detailed candidate drill-down with full resume text

### Smart Fallback
- Works **without API key** using intelligent keyword extraction
- 100+ tech skill database with fuzzy matching
- Calculates scores based on skill overlap
- Seamless upgrade when API key is added

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Frontend  │────▶│   Backend   │────▶│  Database   │
│  (Streamlit │     │  (FastAPI)  │     │  (SQLite)   │
│   / Next.js)│     │             │     │             │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
                    ┌──────▼──────┐
                    │   Gemini    │
                    │   LLM API   │
                    └─────────────┘
```

### Backend Stack
- **FastAPI** - High-performance async API
- **SQLAlchemy** - ORM with SQLite
- **PyMuPDF (fitz)** - PDF text extraction & highlighting
- **Google Generative AI** - Gemini LLM integration
- **Pydantic** - Data validation

### Frontend Stack (Streamlit)
- Custom CSS theming matching Next.js design
- Interactive gauge charts, skill pills, progress bars
- Responsive two-column layout (PDF + Evaluation)
- Expandable text view with keyword highlights

### Frontend Stack (Next.js)
- React 19 + TypeScript + Tailwind CSS
- Lucide icons, animated gauge SVG
- Single-page upload → results flow

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+ (for Next.js frontend)
- Google Gemini API key (optional but recommended)

### 1. Clone & Install
```bash
git clone https://github.com/adwaith5354-hub/Smart-Resume-Screener.git
cd Smart-Resume-Screener

# Backend dependencies
pip install -r backend/requirements.txt

# Frontend dependencies (Next.js)
cd frontend && npm install && cd ..
```

### 2. Configure API Key (Optional)
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="your_api_key_here"

# Linux/Mac
export GEMINI_API_KEY="your_api_key_here"

# Or permanently
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "your_key", "User")
```
> Get your key at [Google AI Studio](https://aistudio.google.com/) → Get API key

### 3. Run Backend
```bash
# Windows (uses run_backend.bat with API key)
run_backend.bat

# Or manually
cd backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
API available at `http://localhost:8000` with docs at `/docs`

### 4. Run Frontend (Choose One)

**Streamlit (Recommended for quick start):**
```bash
streamlit run frontend/app.py
```
Opens at `http://localhost:8501`

**Next.js:**
```bash
cd frontend && npm run dev
```
Opens at `http://localhost:3000`

## Usage Guide

### Creating a Job
1. Go to **"Job Descriptions"** tab
2. Enter job title and paste full description
3. Click **"Add Job"**

### Screening Resumes
1. Go to **"Upload Resumes"** tab
2. Select a job from dropdown
3. Drag & drop or browse for PDF resume
4. Click **"Screen Resume"**
5. View results:
   - **Circular gauge** with match score
   - **AI justification** with reasoning
   - **Matched skills** as color-coded pills
   - **Highlighted PDF** with yellow keyword marks
   - **Download buttons** for original/highlighted PDFs

### Reviewing Candidates
1. Go to **"View Candidates"** tab
2. Select job → Click **"Refresh Candidates"**
3. See all candidates sorted by score
4. Click **"View Full Details"** for:
   - Full highlighted PDF
   - Complete resume text with highlights
   - Detailed skill breakdown

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/jobs/` | Create job description |
| `GET` | `/jobs/` | List all jobs |
| `POST` | `/resumes/upload` | Upload & evaluate resume |
| `GET` | `/candidates` | List candidates (filter by job_id) |
| `GET` | `/candidates/{id}` | Get candidate detail + resume text |
| `GET` | `/candidates/{id}/highlighted-pdf` | Get PDF with keyword highlights |

## Project Structure

```
Smart-Resume-Screener/
├── backend/
│   ├── main.py                 # FastAPI app & routes
│   ├── models.py               # SQLAlchemy models
│   ├── database.py             # DB configuration
│   ├── requirements.txt        # Python dependencies
│   └── services/
│       ├── pdf_parser.py       # PDF text extraction
│       ├── llm_service.py      # Gemini LLM integration
│       └── pdf_highlighter.py  # PDF keyword highlighting
├── frontend/
│   ├── app.py                  # Streamlit app
│   ├── src/app/page.tsx        # Next.js page
│   ├── package.json            # Node dependencies
│   └── tailwind.config.js      # Tailwind config
├── run_backend.bat             # Windows startup script
├── run.bat                     # Legacy startup script
└── README.md                   # This file
```

## Configuration

### Environment Variables
| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | No | Google Gemini API key for LLM evaluation |
| `DATABASE_URL` | No | SQLite path (default: `./screener.db`) |

### Model Configuration
Edit `backend/services/llm_service.py`:
```python
model = genai.GenerativeModel('gemini-3.6-flash')  # Current model
```

## Screenshots

### Upload & Results (Streamlit)
![Upload Flow](docs/upload-flow.png)

### Highlighted PDF
![Highlighted PDF](docs/highlighted-pdf.png)

### Candidate List
![Candidate List](docs/candidate-list.png)

## Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## License

MIT License - feel free to use for personal or commercial projects.

## Author

**Adwaith Binoy** - [@adwaith5354-hub](https://github.com/adwaith5354-hub)

## Acknowledgments

- Google Gemini for LLM capabilities
- PyMuPDF for PDF manipulation
- FastAPI for the excellent framework
- Streamlit & Next.js for frontend options