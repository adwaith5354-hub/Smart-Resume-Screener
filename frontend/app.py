import streamlit as st
import requests
import pandas as pd
import base64
import re
from typing import List

API_URL = "http://localhost:8000"

# ─── Page Config & Custom CSS ───
st.set_page_config(page_title="Smart Resume Screener", layout="wide", initial_sidebar_state="collapsed")

CUSTOM_CSS = """
<style>
/* ─── Global Theme ─── */
:root {
    --bg: #f7f8fa;
    --card: #ffffff;
    --text: #1e293b;
    --text-muted: #64748b;
    --primary: #0d9488;      /* teal-600 */
    --primary-light: #14b8a6; /* teal-500 */
    --primary-bg: #f0fdfa;    /* teal-50 */
    --border: #e2e8f0;
    --shadow: 0 8px 30px rgba(0,0,0,0.04);
    --radius: 16px;
    --radius-sm: 12px;
}

.stApp {
    background: var(--bg) !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif !important;
}

/* Hide default streamlit chrome */
#MainMenu, header, footer { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px; }

/* ─── Card ─── */
.card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 2.5rem;
}

/* ─── Typography ─── */
h1, h2, h3, h4 { color: var(--text) !important; font-weight: 600 !important; }
h1 { font-size: 1.75rem; margin-bottom: 1.5rem; }
h2 { font-size: 1.5rem; margin-bottom: 1rem; }
h3 { font-size: 1.25rem; margin-bottom: 0.75rem; }
h4 { font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text) !important; margin-bottom: 0.5rem; }
p, .stMarkdown, .stText { color: var(--text-muted) !important; line-height: 1.6; }
.text-muted { color: var(--text-muted) !important; }
.text-primary { color: var(--primary) !important; }

/* ─── Inputs ─── */
.stTextArea textarea, .stTextInput input {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    padding: 0.75rem 1rem !important;
    background: var(--card) !important;
    color: var(--text) !important;
    font-size: 0.9375rem !important;
    transition: all 0.2s ease !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px var(--primary-bg) !important;
    outline: none !important;
}
.stTextArea label, .stTextInput label {
    font-weight: 500 !important; color: var(--text) !important; font-size: 0.875rem !important;
}

/* ─── File Uploader ─── */
.stFileUploader {
    border: 2px dashed var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 2.5rem !important;
    background: var(--card) !important;
    transition: all 0.2s ease !important;
}
.stFileUploader:hover {
    border-color: var(--primary) !important;
    background: var(--primary-bg) !important;
}
.stFileUploader > div:first-child {
    border: none !important;
    padding: 0 !important;
    background: transparent !important;
}
.stFileUploader label {
    cursor: pointer !important;
}
.stFileUploader [data-testid="stFileUploaderDropzone"] {
    border: none !important;
    padding: 0 !important;
}
.stFileUploader [data-testid="stFileUploaderDropzone"] > div {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 0.75rem !important;
}
.stFileUploader [data-testid="stFileUploaderDropzone"]::before {
    content: "📄";
    font-size: 2.5rem;
}
.stFileUploader [data-testid="stFileUploaderDropzone"]::after {
    content: "Drag & drop or browse";
    color: var(--text-muted);
    font-size: 0.875rem;
}
.stFileUploader small { display: none !important; }
.stFileUploader button { display: none !important; }

/* ─── Buttons ─── */
.stButton > button {
    background: var(--text) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-sm) !important;
    padding: 0.875rem 1.5rem !important;
    font-weight: 500 !important;
    font-size: 0.9375rem !important;
    transition: all 0.2s ease !important;
    width: 100%;
}
.stButton > button:hover { background: #334155 !important; }
.stButton > button:disabled { opacity: 0.5 !important; cursor: not-allowed !important; }
.stButton > button:focus { box-shadow: 0 0 0 3px var(--primary-bg) !important; }

/* ─── Secondary Button ─── */
.stButton > button[kind="secondary"] {
    background: transparent !important;
    color: var(--primary) !important;
    border: 1px solid var(--primary) !important;
}
.stButton > button[kind="secondary"]:hover { background: var(--primary-bg) !important; }

/* ─── Progress / Gauge ─── */
.gauge-container {
    position: relative;
    width: 160px;
    height: 160px;
    margin: 0 auto;
}
.gauge-svg { transform: rotate(-90deg); width: 160px; height: 160px; }
.gauge-bg { fill: none; stroke: var(--border); stroke-width: 8; }
.gauge-progress {
    fill: none;
    stroke: var(--primary);
    stroke-width: 8;
    stroke-linecap: round;
    stroke-dasharray: 402;
    transition: stroke-dashoffset 0.8s ease-out;
}
.gauge-center {
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
}
.gauge-value { font-size: 2.5rem; font-weight: 700; color: var(--text); line-height: 1; }
.gauge-label { font-size: 0.75rem; color: var(--text-muted); margin-top: 0.25rem; }

/* ─── Skill Pills ─── */
.skill-pills { display: flex; flex-wrap: wrap; gap: 0.5rem; }
.skill-pill {
    display: inline-flex;
    align-items: center;
    padding: 0.375rem 1rem;
    border-radius: 9999px;
    font-size: 0.8125rem;
    font-weight: 500;
    white-space: nowrap;
}
.skill-pill-0 { background: #dbeafe; color: #1e40af; }
.skill-pill-1 { background: #ffe4e6; color: #9f1239; }
.skill-pill-2 { background: #fef3c7; color: #92400e; }
.skill-pill-3 { background: #ccfbf1; color: #134e4a; }
.skill-pill-4 { background: #e0e7ff; color: #312e81; }
.skill-pill-5 { background: #d1fae5; color: #065f46; }

/* ─── Divider ─── */
.divider-vertical {
    width: 1px;
    background: linear-gradient(to bottom, var(--border), var(--text-muted), var(--border));
    min-height: 300px;
    margin: 0 1.5rem;
}
.divider-horizontal {
    height: 1px;
    background: linear-gradient(to right, var(--border), var(--text-muted), var(--border));
    margin: 1.5rem 0;
}

/* ─── Stats Row ─── */
.stat-row {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    color: var(--text-muted);
    font-size: 1rem;
}
.stat-value { font-weight: 600; color: var(--text); font-size: 1.125rem; }
.stat-sep { color: var(--border); }

/* ─── Candidate List ─── */
.candidate-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.2s ease;
}
.candidate-card:hover { box-shadow: var(--shadow); border-color: var(--primary); }
.candidate-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 1rem;
}
.candidate-name { font-size: 1.125rem; font-weight: 600; color: var(--text); }
.candidate-score {
    background: var(--primary-bg);
    color: var(--primary);
    padding: 0.375rem 0.875rem;
    border-radius: 9999px;
    font-weight: 600;
    font-size: 0.875rem;
}
.candidate-meta { display: flex; gap: 1.5rem; font-size: 0.8125rem; color: var(--text-muted); }
.candidate-meta span { display: flex; align-items: center; gap: 0.375rem; }
.candidate-skills { display: flex; flex-wrap: wrap; gap: 0.375rem; margin-top: 0.75rem; }
.candidate-justification { margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--border); color: var(--text-muted); }

/* ─── Expander / Detail View ─── */
.detail-view {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem;
    margin-top: 1rem;
}
.resume-text {
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 1rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.8125rem;
    line-height: 1.7;
    max-height: 400px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
}
.resume-text mark {
    background: #fef08a;
    color: #713f12;
    padding: 0 0.125rem;
    border-radius: 2px;
    font-weight: 500;
}

/* ─── PDF Viewer ─── */
.pdf-frame {
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    background: var(--card);
}
.pdf-frame iframe { width: 100%; height: 600px; border: none; }

/* ─── Alert/Info ─── */
.stAlert { border-radius: var(--radius-sm) !important; }
.stInfo { background: var(--primary-bg) !important; border-color: var(--primary) !important; color: var(--primary) !important; }
.stSuccess { background: #f0fdf4 !important; border-color: #22c55e !important; color: #166534 !important; }
.stError { background: #fef2f2 !important; border-color: #ef4444 !important; color: #991b1b !important; }
.stWarning { background: #fffbeb !important; border-color: #f59e0b !important; color: #92400e !important; }

/* ─── Selectbox ─── */
.stSelectbox > div > div {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    background: var(--card) !important;
}
.stSelectbox label { font-weight: 500 !important; color: var(--text) !important; }

/* ─── Dataframe ─── */
.stDataFrame { border: 1px solid var(--border) !important; border-radius: var(--radius) !important; overflow: hidden; }

/* ─── Tabs/Navigation ─── */
.stRadio > div { gap: 0.5rem !important; }
.stRadio label {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    padding: 0.75rem 1.5rem !important;
    font-weight: 500 !important;
    color: var(--text-muted) !important;
    transition: all 0.2s ease !important;
}
.stRadio label:hover { border-color: var(--primary) !important; color: var(--primary) !important; }
.stRadio label[data-selected="true"] {
    background: var(--primary-bg) !important;
    border-color: var(--primary) !important;
    color: var(--primary) !important;
}

/* ─── Sidebar ─── */
section[data-testid="stSidebar"] { background: var(--card) !important; border-right: 1px solid var(--border) !important; }
section[data-testid="stSidebar"] .stRadio label { background: transparent !important; border: none !important; padding: 0.5rem 1rem !important; }
section[data-testid="stSidebar"] .stRadio label[data-selected="true"] { background: var(--primary-bg) !important; color: var(--primary) !important; border-radius: var(--radius-sm) !important; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ─── Helper Functions ───
def highlight_matches(text: str, keywords: List[str]) -> str:
    highlighted = text
    for kw in sorted(keywords, key=len, reverse=True):
        if kw.strip():
            pattern = re.compile(re.escape(kw.strip()), re.IGNORECASE)
            highlighted = pattern.sub(f"<mark>{kw.strip()}</mark>", highlighted)
    return highlighted

def _pdf_download_button(pdf_bytes: bytes, filename: str, label: str, key: str):
    """Create a download button for PDF bytes."""
    st.download_button(
        label=label,
        data=pdf_bytes,
        file_name=filename,
        mime="application/pdf",
        use_container_width=True,
        key=key
    )

def display_pdf(pdf_bytes: bytes, candidate_id: int = None, label_prefix: str = "Resume"):
    """Display PDF with download button."""
    b64 = base64.b64encode(pdf_bytes).decode()
    pdf_display = f'<div class="pdf-frame"><iframe src="data:application/pdf;base64,{b64}" type="application/pdf"></iframe></div>'
    st.markdown(pdf_display, unsafe_allow_html=True)
    if candidate_id:
        _pdf_download_button(pdf_bytes, f"{label_prefix}_{candidate_id}.pdf", f"⬇ Download {label_prefix}", key=f"dl_{label_prefix}_{candidate_id}")

def display_highlighted_pdf(candidate_id: int, show_download: bool = True):
    """Fetch and display the highlighted PDF from the backend."""
    try:
        res = requests.get(f"{API_URL}/candidates/{candidate_id}/highlighted-pdf")
        if res.status_code == 200:
            b64 = base64.b64encode(res.content).decode()
            pdf_display = f'<div class="pdf-frame"><iframe src="data:application/pdf;base64,{b64}" type="application/pdf"></iframe></div>'
            st.markdown(pdf_display, unsafe_allow_html=True)
            if show_download:
                _pdf_download_button(res.content, f"resume_{candidate_id}_highlighted.pdf", "⬇ Download Highlighted PDF", key=f"dl_highlighted_{candidate_id}")
        else:
            st.info("Could not load highlighted PDF")
    except Exception as e:
        st.info(f"Could not load highlighted PDF: {e}")

def render_gauge(score: int):
    dashoffset = 402 - (402 * score) / 100
    return f"""
    <div class="gauge-container">
        <svg class="gauge-svg" viewBox="0 0 144 144">
            <circle class="gauge-bg" cx="72" cy="72" r="64"/>
            <circle class="gauge-progress" cx="72" cy="72" r="64" style="stroke-dashoffset: {dashoffset};"/>
        </svg>
        <div class="gauge-center">
            <div class="gauge-value">{score}%</div>
            <div class="gauge-label">Overall Match</div>
        </div>
    </div>
    """

def render_skill_pills(skills: List[str]):
    if not skills:
        return '<p class="text-muted">No specific skills extracted</p>'
    pills = []
    colors = ["skill-pill-0", "skill-pill-1", "skill-pill-2", "skill-pill-3", "skill-pill-4", "skill-pill-5"]
    for i, skill in enumerate(skills):
        pills.append(f'<span class="skill-pill {colors[i % len(colors)]}">{skill}</span>')
    return f'<div class="skill-pills">{"".join(pills)}</div>'

# ─── Session State ───
if 'view_candidates' not in st.session_state:
    st.session_state.view_candidates = False

# ─── Navigation ───
menu = ["Job Descriptions", "Upload Resumes", "View Candidates"]
choice = st.radio("", menu, horizontal=True, label_visibility="collapsed")

# ─── Job Descriptions ───
if choice == "Job Descriptions":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<h1>Smart Resume Screener</h1>', unsafe_allow_html=True)
    st.markdown('<p class="text-muted">Create and manage job descriptions for candidate screening.</p>', unsafe_allow_html=True)
    
    with st.form("job_form", border=False):
        st.markdown('<h3>Add New Job</h3>', unsafe_allow_html=True)
        title = st.text_input("Job Title", placeholder="e.g., Senior Full-Stack Engineer")
        description = st.text_area("Job Description", height=180, placeholder="Paste the full job description here...")
        submit = st.form_submit_button("Add Job", use_container_width=True)
        
        if submit and title and description:
            res = requests.post(f"{API_URL}/jobs/", json={"title": title, "description": description})
            if res.status_code == 200:
                st.success("Job added successfully!")
                st.rerun()
            else:
                st.error("Failed to add job.")
    
    st.markdown('<div class="divider-horizontal"></div>', unsafe_allow_html=True)
    st.markdown('<h3>Existing Jobs</h3>', unsafe_allow_html=True)
    
    try:
        jobs = requests.get(f"{API_URL}/jobs/").json()
        if jobs:
            df = pd.DataFrame(jobs)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No jobs found. Create your first job description above.")
    except Exception as e:
        st.error(f"Could not connect to API: {e}")
    
    st.markdown('</div>', unsafe_allow_html=True)

# ─── Upload Resumes ───
elif choice == "Upload Resumes":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<h1>Smart Resume Screener</h1>', unsafe_allow_html=True)
    st.markdown('<p class="text-muted">Upload a candidate resume to evaluate against a job description.</p>', unsafe_allow_html=True)
    
    try:
        jobs = requests.get(f"{API_URL}/jobs/").json()
        if not jobs:
            st.warning("Please create a job description first in the Job Descriptions tab.")
        else:
            job_options = {job['title']: job['id'] for job in jobs}
            selected_job_title = st.selectbox("Select Job", list(job_options.keys()))
            selected_job_id = job_options[selected_job_title]
            
            uploaded_file = st.file_uploader("Upload PDF Resume", type=["pdf"], label_visibility="collapsed")
            
            if st.button("Screen Resume", use_container_width=True, disabled=not uploaded_file):
                with st.spinner("Parsing and scoring..."):
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    data = {"job_id": selected_job_id}
                    res = requests.post(f"{API_URL}/resumes/upload", files=files, data=data)
                    
                    if res.status_code == 200:
                        result = res.json()
                        st.session_state['last_result'] = result
                        st.session_state['last_pdf'] = uploaded_file.getvalue()
                        st.session_state['last_job_id'] = selected_job_id
                        st.rerun()
                    else:
                        st.error(f"Error processing resume: {res.text}")
    except Exception as e:
        st.error(f"Could not connect to API: {e}")
    
    # ─── Results View ───
    if 'last_result' in st.session_state:
        result = st.session_state['last_result']
        pdf_bytes = st.session_state.get('last_pdf')
        score = int(result.get('match_score', 0))
        
        st.markdown('</div>', unsafe_allow_html=True)  # close first card
        
        # Results card
        st.markdown('<div class="card" style="margin-top: 1.5rem;">', unsafe_allow_html=True)
        
        # Header with back button
        col_back, col_title = st.columns([1, 10])
        with col_back:
            if st.button("← Back", key="back_btn"):
                for k in ['last_result', 'last_pdf', 'last_job_id']:
                    st.session_state.pop(k, None)
                st.rerun()
        
        # Main result layout
        col_left, col_right = st.columns([1, 1.2], gap="large")
        
        with col_left:
            st.markdown('<h2>AI Resume Match Score</h2>', unsafe_allow_html=True)
            st.markdown(render_gauge(score), unsafe_allow_html=True)
            
            # Stats
            st.markdown(f"""
            <div class="stat-row">
                <span class="stat-value">{score}%</span>
                <span class="stat-sep">|</span>
                <span>Overall Match</span>
            </div>
            <div class="stat-row" style="margin-top: 0.75rem;">
                <span class="stat-value">{result.get('name', 'Unknown')}</span>
                <span class="stat-sep">|</span>
                <span class="text-muted" style="font-size: 0.875rem;">{result.get('email', 'Unknown')}</span>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown('<div class="divider-horizontal"></div>', unsafe_allow_html=True)
            
            # Skills
            st.markdown('<h3>Matched Skills & Expertise</h3>', unsafe_allow_html=True)
            st.markdown(render_skill_pills(result.get('skills', [])), unsafe_allow_html=True)
        
        with col_right:
            st.markdown('<h2>AI Evaluation & Insights</h2>', unsafe_allow_html=True)
            
            st.markdown('<h4>Evaluation Summary</h4>', unsafe_allow_html=True)
            justification = result.get('justification', 'No justification provided by AI.')
            st.markdown(f'<p style="color: var(--text-muted); line-height: 1.7;">{justification}</p>', unsafe_allow_html=True)
            
            # Full resume with highlights - Show Highlighted PDF
            st.markdown('<div class="divider-horizontal"></div>', unsafe_allow_html=True)
            st.markdown('<h4>Resume with Keyword Highlights (PDF)</h4>', unsafe_allow_html=True)
            display_highlighted_pdf(result.get('id'))
            
            # Also show text version in expander
            with st.expander("View as Text with Highlights"):
                try:
                    detail_res = requests.get(f"{API_URL}/candidates/{result.get('id')}")
                    if detail_res.status_code == 200:
                        detail = detail_res.json()
                        resume_text = detail.get('resume_text', '')
                        skills = detail.get('skills', [])
                        if resume_text and skills:
                            highlighted = highlight_matches(resume_text, skills)
                            st.markdown(f'<div class="resume-text">{highlighted}</div>', unsafe_allow_html=True)
                            st.caption("Matched keywords highlighted in yellow")
                        elif resume_text:
                            st.markdown(f'<div class="resume-text">{resume_text}</div>', unsafe_allow_html=True)
                        else:
                            st.info("No resume text available")
                    else:
                        st.info("Could not load full resume text")
                except Exception:
                    st.info("Could not load full resume text")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # PDF Preview Card
        if pdf_bytes:
            st.markdown('<div class="card" style="margin-top: 1.5rem;">', unsafe_allow_html=True)
            st.markdown('<h3>Resume Preview (PDF)</h3>', unsafe_allow_html=True)
            display_pdf(pdf_bytes, candidate_id=result.get('id'), label_prefix="Original_Resume")
            st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('</div>', unsafe_allow_html=True)

# ─── View Candidates ───
elif choice == "View Candidates":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<h1>Shortlisted Candidates</h1>', unsafe_allow_html=True)
    st.markdown('<p class="text-muted">Review all screened candidates for a specific job.</p>', unsafe_allow_html=True)
    
    try:
        jobs = requests.get(f"{API_URL}/jobs/").json()
        if not jobs:
            st.warning("Please create a job description first.")
        else:
            job_options = {job['title']: job['id'] for job in jobs}
            selected_job_title = st.selectbox("Select Job", list(job_options.keys()))
            selected_job_id = job_options[selected_job_title]
            
            col_refresh, col_clear = st.columns(2)
            with col_refresh:
                if st.button("Refresh Candidates", use_container_width=True):
                    st.session_state.view_candidates = True
            with col_clear:
                if st.button("Clear", use_container_width=True, type="secondary"):
                    st.session_state.view_candidates = False
                    st.rerun()
            
            if st.session_state.view_candidates:
                candidates = requests.get(f"{API_URL}/candidates", params={"job_id": selected_job_id}).json()
                if candidates:
                    for c in candidates:
                        score = int(c.get('match_score', 0))
                        with st.container():
                            st.markdown(f"""
                            <div class="candidate-card">
                                <div class="candidate-header">
                                    <span class="candidate-name">{c['name']}</span>
                                    <span class="candidate-score">{score}/100</span>
                                </div>
                                <div class="candidate-meta">
                                    <span>📧 {c['email']}</span>
                                    <span>🆔 Candidate #{c['id']}</span>
                                </div>
                                <div class="candidate-skills">
                                    {''.join([f'<span class="skill-pill skill-pill-{i % 6}">{s}</span>' for i, s in enumerate(c.get('skills', []))])}
                                </div>
                                <div class="candidate-justification">
                                    {c.get('justification', 'No justification provided.')}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if st.button("View Full Details", key=f"detail_{c['id']}", use_container_width=True):
                                st.session_state[f'show_detail_{c["id"]}'] = True
                            
                            if st.session_state.get(f'show_detail_{c["id"]}', False):
                                with st.spinner("Loading..."):
                                    try:
                                        detail_res = requests.get(f"{API_URL}/candidates/{c['id']}")
                                        if detail_res.status_code == 200:
                                            detail = detail_res.json()
                                            resume_text = detail.get('resume_text', '')
                                            skills = detail.get('skills', [])
                                            
                                            st.markdown('<div class="detail-view">', unsafe_allow_html=True)
                                            st.markdown('<h4>Full Resume with Keyword Highlights (PDF)</h4>', unsafe_allow_html=True)
                                            display_highlighted_pdf(c['id'])
                                            
                                            # Download original PDF button
                                            st.caption("Original PDF:")
                                            if st.button("⬇ Download Original PDF", key=f"dl_orig_{c['id']}", use_container_width=True):
                                                # Fetch original PDF from backend - we'd need an endpoint for this
                                                st.info("Original PDF download requires backend endpoint")
                                            
                                            # Also show text version in expander
                                            with st.expander("View as Text with Highlights"):
                                                if resume_text and skills:
                                                    highlighted = highlight_matches(resume_text, skills)
                                                    st.markdown(f'<div class="resume-text">{highlighted}</div>', unsafe_allow_html=True)
                                                    st.caption("Matched keywords highlighted in yellow")
                                                elif resume_text:
                                                    st.markdown(f'<div class="resume-text">{resume_text}</div>', unsafe_allow_html=True)
                                                else:
                                                    st.info("No resume text available")
                                            
                                            if st.button("Close", key=f"close_{c['id']}"):
                                                st.session_state[f'show_detail_{c["id"]}'] = False
                                                st.rerun()
                                            st.markdown('</div>', unsafe_allow_html=True)
                                        else:
                                            st.error("Failed to load details")
                                    except Exception as e:
                                        st.error(f"Error: {e}")
                else:
                    st.info("No candidates found for this job.")
    except Exception as e:
        st.error(f"Could not connect to API: {e}")
    
    st.markdown('</div>', unsafe_allow_html=True)