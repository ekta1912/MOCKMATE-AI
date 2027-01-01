# MockMate — AI Interview Preparation Assistant

> *Practice interviews. Improve your answers. Get AI-powered feedback.*

**MockMate** is a lightweight, beginner-friendly mock interview web app built with **Python**, **Streamlit**, and the official **Google Gemini API (`google-genai`)**. It conducts realistic one-question-at-a-time mock interviews across 10 technical and HR categories, evaluates every submitted answer with a 0–10 rubric, shows ideal model answers, and finishes with an AI-generated performance report you can download as Markdown.

---

## Features

- **Modern Landing Page:** Clean dashboard UI with brand header, live Gemini API status indicator, feature highlights, and track overview.
- **Customizable Interview Setup:**
  - **10 Categories:** `DSA`, `C++`, `Python`, `Java`, `SQL`, `DBMS`, `Operating Systems`, `Computer Networks`, `OOPS`, `HR`
  - **3 Difficulty Levels:** `Beginner`, `Intermediate`, `Advanced`
  - **Session Lengths:** `5`, `10`, or `15` questions
- **Live AI Mock Interview Loop:**
  - Generates unique, non-repeating questions via Gemini (with automatic duplicate check & retry).
  - Optional subtle hints that nudge thinking without spoiling the answer.
  - Validates empty or too-short answers before calling the API.
  - Evaluates each submitted answer with a score out of `10`, verdict badge, short summary, **What Was Correct**, **What Was Missing**, **How to Improve**, and an **Ideal Answer** for comparison.
  - Preserves all previous questions, submitted answers, and feedback in an expandable history panel.
- **Final Performance Report:**
  - Objective KPI cards (total score, average score, attempted count, score range).
  - Visual per-question score breakdown bars.
  - AI-generated readiness level, overall feedback, strong areas, areas needing improvement, and preparation recommendations.
  - Downloadable Markdown report (`.md`) and clean **Restart Interview** button that resets all session state.
- **Resilient & Secure:**
  - Uses the official `google-genai` SDK (Interactions API) with `gemini-helium` by default.
  - Never hardcodes API keys — loads from `.env`, environment variables, or Streamlit secrets.
  - Gracefully handles missing keys, invalid keys, quota limits, timeouts/network failures, and malformed AI output without crashing.

---

## Project Structure

```text
MOCKMATE-AI/
├── app.py                  # Main Streamlit application & page views
├── config.py               # App constants, categories, and secure env/secret loading
├── gemini_client.py        # Official google-genai SDK wrapper & error classification
├── prompts.py              # Structured prompt templates for Qs, evals, and reports
├── question_generator.py   # Unique interview question generation with dedupe retry
├── evaluator.py            # Answer evaluation & final performance report logic
├── utils.py                # Pydantic schemas, JSON parser, stats, state, MD export
├── styles.py               # Custom modern CSS design system
├── requirements.txt        # Lightweight Python dependencies
├── .env.example            # Template for environment variables
├── .gitignore              # Keeps secrets, venvs, and caches out of Git
├── .streamlit/
│   └── config.toml         # Streamlit theme & UI configuration
├── tests/
│   └── test_mockmate.py    # Unit tests (mocked Gemini SDK)
└── README.md               # Project documentation
```

---

## Tech Stack

- **Frontend:** [Streamlit](https://streamlit.io/)
- **AI Integration:** Official [Google GenAI Python SDK (`google-genai`)](https://pypi.org/project/google-genai/) using the Interactions API
- **Validation & Parsing:** Pydantic
- **Configuration:** `python-dotenv` + Streamlit Secrets + `st.session_state`

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd MOCKMATE-AI
```

### 2. Create & Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Your Gemini API Key
Get an API key from [Google AI Studio](https://aistudio.google.com/apikey).

Copy `.env.example` to `.env`:
```powershell
# Windows PowerShell
Copy-Item .env.example .env
```
```bash
# macOS / Linux
cp .env.example .env
```

Edit `.env` and add your key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-helium
```

*(Alternatively, set `GEMINI_API_KEY` directly in your shell environment or in `.streamlit/secrets.toml` when deploying to Streamlit Community Cloud.)*

### 5. Run the Application
```bash
streamlit run app.py
```

Open the local URL displayed in your terminal (typically `http://localhost:8501`).

---

## Environment Variables

| Variable | Required | Default | Description |
| :--- | :---: | :--- | :--- |
| `GEMINI_API_KEY` | Yes | — | Your Google AI Studio Gemini API key. |
| `GEMINI_MODEL` | No | `gemini-helium` | Optional override for the Gemini model ID. |

---

## Running Unit Tests

Unit tests cover config loading, answer validation, JSON extraction, duplicate detection, score calculations, session-state reset, error classification, and mocked question/evaluation/report pipelines:

```bash
python -m unittest discover -s tests -v
```

---

## Security Notes

- Never hardcode or commit your `GEMINI_API_KEY`.
- `.env` and `.streamlit/secrets.toml` are both excluded by `.gitignore`.
- All user-submitted text and AI responses rendered inside custom HTML cards are escaped to prevent broken markup or injection.
