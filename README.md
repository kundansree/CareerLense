
# CareerLens — Discover Your Next Era

> You're a person. Not a percentage.
>
> Built for growth, not judgment.

![Version](https://img.shields.io/badge/Version-2.0-blue)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![Status](https://img.shields.io/badge/Status-Preparing%20for%20Deployment-orange)

CareerLens is an intelligent, full-stack resume and job description analysis platform designed to help students and job seekers understand their existing strengths, discover skill gaps, and build personalized career growth roadmaps.

Unlike conventional resume scoring tools, CareerLens focuses on actionable improvement rather than judging candidates through a single percentage.

## Live Demo

- **CareerLens V1:** https://careerlense.streamlit.app/
- **CareerLens V2:** https://careerlense-v2.vercel.app.
## 🚀 Live Demo — CareerLens V2

**CareerLens V2 is live and ready to explore!**

[**Launch CareerLens V2 →**](https://careerlense-v2.vercel.app)

An interactive, full-stack career growth platform that analyzes resume alignment with job requirements, identifies skill gaps, provides personalized learning recommendations, and generates downloadable PDF growth roadmaps.

- **Frontend:** React, Vite, Three.js — deployed on Vercel
- **Backend:** Python, FastAPI — deployed on Render
- **Analysis:** TF-IDF, cosine similarity and weighted requirement scoring
- **Status:** Live and functional

No installation or registration required.

*The backend uses free-tier hosting, so the first analysis may take longer after inactivity.*

## What's New in V2?

CareerLens has evolved from a Python-based Streamlit application into an interactive full-stack platform powered by React, FastAPI, natural language processing, and 3D web technologies.

| Feature | V1 | V2 |
|---|---|---|
| Frontend | Streamlit | React + Vite |
| Backend | Integrated Python | FastAPI REST API |
| Skill matching | Basic matching | Requirement-aware analysis |
| Scoring | Skill coverage | Weighted role alignment |
| Job description parsing | Basic extraction | Section-aware parsing |
| Alternative skills | Basic matching | OR-based requirement matching |
| Optional skills | Basic matching | Separate optional opportunities |
| Recommendations | General suggestions | Skill-specific learning pathways |
| Visualization | Charts | Interactive skill universe |
| Customization | Fixed design | Themes and 3D sculptures |
| PDF report | Analysis report | Personalized growth roadmap |
| Responsive design | Streamlit layout | Custom responsive interface |

## Key Features

### Intelligent Job Description Analysis

CareerLens separates job descriptions into meaningful sections:

- Required qualifications
- Preferred qualifications
- Responsibilities
- Optional skills
- Eligibility criteria
- General information

This reduces the influence of unrelated company descriptions and promotional content on the analysis.

### Requirement-Aware Skill Matching

The analysis engine supports alternative skill requirements.

For example:

> Experience with Java, Python, or C++.

A candidate does not need to demonstrate all three languages to satisfy this alternative requirement.

Optional skills are treated separately and do not contribute to the weighted alignment penalty.

### Weighted Role Alignment

Different requirement categories receive different weights.

| Requirement category | Weight |
|---|---:|
| Required | 3 |
| Preferred | 2 |
| Responsibilities | 1 |
| General | 1 |
| Optional | 0 |

The weighted alignment score reflects the proportion of weighted requirements satisfied by detected resume content.

### NLP-Based Text Similarity

CareerLens uses:

- TF-IDF vectorization
- Unigram and bigram features
- Cosine similarity
- Relevant job description extraction

Text similarity is presented separately from weighted role alignment.

### Personalized Growth Roadmap

CareerLens transforms missing requirements into actionable learning opportunities.

Recommendations include:

- High-priority skills
- Preferred skills
- Additional development opportunities
- Optional learning pathways
- Practical exercises and mini-project suggestions

### Interactive Skill Universe

Explore detected skills through an interactive visualization organized into categories such as programming, web development, databases, cybersecurity, software engineering, and data science.

### Immersive User Experience

The interface combines modern editorial design with interactive 3D graphics.

Features include:

- Animated 3D sculptures
- Customizable color palettes
- Adjustable animation speed
- Adjustable floating intensity
- Persistent appearance preferences
- Responsive layouts
- Expandable learning pathways

Available themes:

- Warm Luxury
- Original Editorial
- Lavender Dream
- Futuristic Dark

### Downloadable Growth Roadmap

Generate a compact PDF report containing:

- Role alignment
- Required skill coverage
- Existing strengths
- Priority development opportunities
- Personalized learning recommendations
- Practical next steps

## Technology Stack

### Frontend

- React
- Vite
- JavaScript
- CSS
- Three.js
- React Three Fiber
- React Three Drei
- GSAP
- Framer Motion
- Lucide React

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- REST APIs

### Analysis Engine

- PyMuPDF
- Scikit-learn
- TF-IDF
- Cosine similarity
- Regular expressions
- JSON-based skill taxonomy
- Weighted requirement evaluation

### Report Generation

- ReportLab
- Pillow

### Development Tools

- Git
- GitHub
- VS Code
- npm
- Python virtual environments

## System Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[FastAPI REST API]
    B --> C[Input Validation]
    C --> D[PDF Text Extraction]
    C --> E[Job Description Parsing]
    D --> F[Resume Skill Extraction]
    E --> G[Requirement Extraction]
    F --> H[Requirement Evaluation]
    G --> H
    H --> I[Weighted Scoring]
    D --> J[TF-IDF and Cosine Similarity]
    E --> J
    H --> K[Recommendation Engine]
    I --> L[Analysis Dashboard]
    J --> L
    K --> L
    L --> M[PDF Growth Roadmap]
```

## Project Structure

```text
CareerLense/
├── backend/
│   ├── main.py
│   ├── report_generator.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   ├── main.jsx
│   │   └── theme.js
│   ├── package.json
│   └── vite.config.js
├── src/
│   ├── analyser.py
│   ├── resume_parser.py
│   ├── skill_extractor.py
│   ├── jd_parser.py
│   ├── requirement_analyzer.py
│   ├── scoring.py
│   └── recommendations.py
├── data/
│   └── skills.json
├── assets/
│   └── screenshots/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API status and version |
| GET | `/health` | Backend health check |
| POST | `/analyze` | Resume and job description analysis |
| POST | `/report` | Generate PDF growth roadmap |

Interactive API documentation is available locally at:

http://127.0.0.1:8000/docs

## Run Locally

### Prerequisites

- Python 3.13
- Compatible Node.js version
- npm
- Git

### Clone the Repository

```bash
git clone https://github.com/kundansree/CareerLense.git
cd CareerLense
git checkout development-v2
```

### Backend Setup

Create a dedicated virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
python -m pip install -r backend/requirements.txt
```

Start the FastAPI server from the repository root:

```bash
python -m uvicorn backend.main:app --reload --port 8000
```

Backend URL:

http://127.0.0.1:8000

### Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

http://localhost:5173

### Production Build

```bash
cd frontend
npm run build
```

## Privacy and Application Safeguards

CareerLens processes uploaded resumes for analysis and does not intentionally retain resume documents permanently.

The application includes:

- PDF format validation
- Maximum upload size of 10 MB
- Maximum resume length of 20 pages
- Job description length validation
- Password-protected PDF rejection
- Report input validation
- Configurable CORS
- API response cache prevention
- Concurrent processing limits
- Automatic uploaded-file closure
- Privacy-conscious error messages

Temporary upload handling may occur through the server framework.

These safeguards are not a substitute for a complete production security audit. Users should avoid uploading documents containing unnecessary sensitive personal information.

## Analysis Limitations

CareerLens is a career development and resume analysis tool.

It does not:

- Verify actual skill proficiency.
- Predict hiring decisions.
- Calculate an official ATS score.
- Guarantee interviews or job offers.
- Measure a person's intelligence, ability, or potential.

Skill matching is based on detected textual evidence. Results may be affected by resume formatting, terminology, incomplete job descriptions, and limitations of rule-based extraction.

## Application Preview — V1

The original Streamlit implementation demonstrates the foundation of CareerLens.

### Landing Page

![CareerLens Home](assets/screenshots/Home.png)

### Resume Analysis

![CareerLens Analysis](assets/screenshots/Analysis.png)

### Recruiter Snapshot

![Recruiter Snapshot](assets/screenshots/recruiter_snapshot.png)

### Skill Coverage

![Skill Coverage](assets/screenshots/Skill_coverage.png)

### PDF Report

![PDF Report](assets/screenshots/report.png)

## Development Roadmap

- [x] Resume PDF extraction
- [x] Skill extraction and matching
- [x] NLP-based text similarity
- [x] Requirement-aware job description analysis
- [x] Weighted role alignment
- [x] Alternative skill requirement handling
- [x] Personalized learning recommendations
- [x] React and FastAPI architecture
- [x] Interactive 3D interface
- [x] Appearance customization
- [x] Interactive skill visualization
- [x] Downloadable growth roadmap
- [x] Local mobile responsiveness testing
- [x] Production frontend build
- [x] Dedicated V2 backend environment
- [ ] Public V2 backend deployment
- [ ] Public V2 frontend deployment
- [ ] Production security and reliability testing
- [ ] Further performance optimization
- [ ] Expanded skill taxonomy

## Project Philosophy

CareerLens was built around a simple idea:

A resume represents what someone has documented so far, not everything they are capable of becoming.

The goal is to help users recognize their strengths, understand opportunities, and take meaningful steps toward their next career milestone.

---

**CareerLens — Meet your next era.**

Built for growth, not judgment.
