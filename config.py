"""Configuration, constants, and secure API key/model loading for MockMate."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv

# Load local .env file if present (never commits secrets; see .gitignore).
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)

APP_NAME = "MockMate"
APP_SUBTITLE = "AI Interview Preparation Assistant"
APP_TAGLINE = "Practice interviews. Improve your answers. Get AI-powered feedback."

# Current recommended Gemini model using the official google-genai SDK.
DEFAULT_MODEL = "gemini-helium"
THINKING_LEVEL = "low"
REQUEST_TIMEOUT_MS = 60_000

CATEGORIES: List[str] = [
    "DSA",
    "C++",
    "Python",
    "Java",
    "SQL",
    "DBMS",
    "Operating Systems",
    "Computer Networks",
    "OOPS",
    "HR",
]

CATEGORY_META: Dict[str, Dict[str, str]] = {
    "DSA": {
        "icon": "🧩",
        "desc": "Arrays, trees, graphs, DP, greedy, and complexity analysis.",
    },
    "C++": {
        "icon": "⚙️",
        "desc": "Pointers, memory management, STL, move semantics, and modern C++.",
    },
    "Python": {
        "icon": "🐍",
        "desc": "Data model, generators, decorators, GIL, async, and internals.",
    },
    "Java": {
        "icon": "☕",
        "desc": "JVM, collections, concurrency, streams, GC, and exception handling.",
    },
    "SQL": {
        "icon": "🗄️",
        "desc": "Joins, window functions, CTEs, aggregation, and query optimization.",
    },
    "DBMS": {
        "icon": "💾",
        "desc": "Normalization, ACID, transactions, locking, and B+ tree indexing.",
    },
    "Operating Systems": {
        "icon": "🖥️",
        "desc": "Processes, threads, scheduling, deadlocks, paging, and synchronization.",
    },
    "Computer Networks": {
        "icon": "🌐",
        "desc": "OSI/TCP-IP, HTTP/HTTPS, DNS, congestion control, and TLS.",
    },
    "OOPS": {
        "icon": "🧱",
        "desc": "Encapsulation, inheritance, polymorphism, abstraction, and SOLID.",
    },
    "HR": {
        "icon": "🤝",
        "desc": "Behavioral questions, leadership, conflict resolution, and STAR answers.",
    },
}

DIFFICULTIES: List[str] = ["Beginner", "Intermediate", "Advanced"]

DIFFICULTY_DESCRIPTIONS: Dict[str, str] = {
    "Beginner": "Core fundamentals, definitions, and straightforward examples.",
    "Intermediate": "Applied problem-solving, trade-offs, and practical scenarios.",
    "Advanced": "Deep internals, edge cases, scalability, and system-level nuance.",
}

QUESTION_COUNTS: List[int] = [5, 10, 15]

PLACEHOLDER_KEYS = {
    "your_gemini_api_key_here",
    "your_api_key_here",
    "replace_me",
    "paste_key_here",
}


def _read_streamlit_secret(name: str) -> str:
    """Safely read a key from Streamlit secrets without failing when absent."""
    try:
        import streamlit as st

        value = st.secrets.get(name, "")
        return str(value).strip() if value else ""
    except Exception:
        return ""


def get_api_key() -> str:
    """Return GEMINI_API_KEY from environment variables or Streamlit secrets.

    Checks environment variables first so local `.env` overrides cleanly, then
    falls back to `st.secrets` for Streamlit Community Cloud deployments.
    """
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key and env_key.lower() not in PLACEHOLDER_KEYS:
        return env_key

    secret_key = _read_streamlit_secret("GEMINI_API_KEY")
    if secret_key and secret_key.lower() not in PLACEHOLDER_KEYS:
        return secret_key

    return ""


def get_model_name() -> str:
    """Return the configured Gemini model name, defaulting to gemini-helium."""
    model = os.getenv("GEMINI_MODEL", "").strip()
    if model:
        return model

    secret_model = _read_streamlit_secret("GEMINI_MODEL")
    if secret_model:
        return secret_model

    return DEFAULT_MODEL


def is_api_key_configured() -> bool:
    """Return True if a non-placeholder Gemini API key is available."""
    return bool(get_api_key())
