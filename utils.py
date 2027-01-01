"""Utility functions for validation, JSON parsing, scoring, state, and exports."""

from __future__ import annotations

import html
import json
import re
from typing import Any, Dict, List, Tuple

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Structured Pydantic Schemas
# ---------------------------------------------------------------------------

class GeneratedQuestion(BaseModel):
    """Schema for a single Gemini-generated interview question."""

    question: str = Field(..., min_length=5)
    topic: str = Field(default="Core Concept")
    hint: str = Field(default="")

    @field_validator("question", "topic", "hint", mode="before")
    @classmethod
    def _strip_text(cls, value: Any) -> str:
        return str(value).strip() if value is not None else ""


class AnswerEvaluation(BaseModel):
    """Schema for evaluating a single candidate answer."""

    score: int = Field(..., ge=0, le=10)
    verdict: str = Field(default="Evaluated")
    short_summary: str = Field(default="")
    correct_points: List[str] = Field(default_factory=list)
    missing_points: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)
    ideal_answer: str = Field(..., min_length=1)

    @field_validator("score", mode="before")
    @classmethod
    def _coerce_score(cls, value: Any) -> int:
        try:
            num = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid score value: {value!r}") from exc
        return max(0, min(10, int(round(num))))

    @field_validator("correct_points", "missing_points", "improvements", mode="before")
    @classmethod
    def _clean_list(cls, value: Any) -> List[str]:
        if not value:
            return []
        if isinstance(value, str):
            text = value.strip()
            return [text] if text else []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [str(value).strip()]

    @field_validator("verdict", "short_summary", "ideal_answer", mode="before")
    @classmethod
    def _strip_str(cls, value: Any) -> str:
        return str(value).strip() if value is not None else ""


class PerformanceReport(BaseModel):
    """Schema for the final AI-generated mock interview report."""

    readiness_level: str = Field(default="Developing")
    overall_feedback: str = Field(..., min_length=1)
    strong_areas: List[str] = Field(default_factory=list)
    improvement_areas: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)

    @field_validator("strong_areas", "improvement_areas", "recommendations", mode="before")
    @classmethod
    def _clean_list(cls, value: Any) -> List[str]:
        if not value:
            return []
        if isinstance(value, str):
            text = value.strip()
            return [text] if text else []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [str(value).strip()]

    @field_validator("readiness_level", "overall_feedback", mode="before")
    @classmethod
    def _strip_str(cls, value: Any) -> str:
        return str(value).strip() if value is not None else ""


# ---------------------------------------------------------------------------
# JSON Extraction
# ---------------------------------------------------------------------------

def extract_json_object(raw_text: str) -> Dict[str, Any]:
    """Extract and parse the first JSON object from a Gemini text response.

    Handles plain JSON, fenced markdown code blocks, and incidental wrapper text.
    """
    if not raw_text or not raw_text.strip():
        raise ValueError("The AI model returned an empty response.")

    cleaned = raw_text.strip()

    # Fast path: direct JSON object
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    # Remove markdown code fences if present
    fenced_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fenced_match:
        try:
            parsed = json.loads(fenced_match.group(1))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    # Fallback: slice from first '{' to last '}'
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        candidate = cleaned[start : end + 1]
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError as exc:
            raise ValueError(f"Could not parse JSON from AI response: {exc}") from exc

    raise ValueError("The AI response did not contain a valid JSON object.")


# ---------------------------------------------------------------------------
# Validation, Scoring & Formatting Helpers
# ---------------------------------------------------------------------------

def validate_answer(answer: str) -> Tuple[bool, str]:
    """Validate a candidate's submitted answer before calling the API."""
    if answer is None or not answer.strip():
        return False, "Please enter your answer before submitting."
    if len(answer.strip()) < 3:
        return False, "Your answer is too short. Please write a meaningful response."
    return True, ""


def compute_score_stats(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute objective session score statistics from evaluated answer records."""
    attempted = len(records)
    if attempted == 0:
        return {
            "attempted": 0,
            "total_score": 0,
            "max_score": 0,
            "average_score": 0.0,
            "percentage": 0.0,
            "highest_score": 0,
            "lowest_score": 0,
        }

    scores = [int(r["evaluation"]["score"]) for r in records]
    total_score = sum(scores)
    max_score = attempted * 10
    average_score = round(total_score / attempted, 1)
    percentage = round((total_score / max_score) * 100, 1)
    return {
        "attempted": attempted,
        "total_score": total_score,
        "max_score": max_score,
        "average_score": average_score,
        "percentage": percentage,
        "highest_score": max(scores),
        "lowest_score": min(scores),
    }


def get_score_tier(score: float, out_of: float = 10.0) -> Tuple[str, str]:
    """Return (css_tier, short_label) for semantic score color coding."""
    ratio = (score / out_of) if out_of > 0 else 0.0
    if ratio >= 0.75:
        return "good", "Strong"
    if ratio >= 0.5:
        return "mid", "Developing"
    return "low", "Needs Work"


def sanitize_text(text: Any) -> str:
    """Escape text for safe embedding inside custom HTML blocks."""
    return html.escape(str(text or ""))


def sanitize_multiline_text(text: Any) -> str:
    """Escape text and preserve line breaks for HTML display."""
    return html.escape(str(text or "")).replace("\n", "<br>")


def is_duplicate_question(candidate: str, existing_questions: List[str]) -> bool:
    """Return True if a candidate question closely matches an already asked one."""
    normalize = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    norm_candidate = normalize(candidate)
    if not norm_candidate:
        return True
    candidate_words = set(norm_candidate.split())

    for existing in existing_questions:
        norm_existing = normalize(existing)
        if norm_candidate == norm_existing:
            return True
        existing_words = set(norm_existing.split())
        if candidate_words and existing_words:
            overlap = len(candidate_words & existing_words) / len(candidate_words | existing_words)
            if overlap >= 0.82:
                return True
    return False


def build_markdown_report(
    category: str,
    difficulty: str,
    stats: Dict[str, Any],
    report: Dict[str, Any] | None,
    records: List[Dict[str, Any]],
) -> str:
    """Format the completed interview report as a clean downloadable Markdown file."""
    lines = [
        "# MockMate — Interview Performance Report",
        "",
        f"- **Category:** {category}",
        f"- **Difficulty:** {difficulty}",
        f"- **Questions Attempted:** {stats['attempted']}",
        f"- **Total Score:** {stats['total_score']} / {stats['max_score']} ({stats['percentage']}%)",
        f"- **Average Score:** {stats['average_score']} / 10",
    ]
    if report:
        lines.extend(
            [
                f"- **Readiness Level:** {report.get('readiness_level', 'Developing')}",
                "",
                "## Overall Feedback",
                report.get("overall_feedback", ""),
                "",
                "## Strong Areas",
                *[f"- {item}" for item in report.get("strong_areas", [])],
                "",
                "## Areas to Improve",
                *[f"- {item}" for item in report.get("improvement_areas", [])],
                "",
                "## Preparation Recommendations",
                *[f"- {item}" for item in report.get("recommendations", [])],
            ]
        )

    lines.extend(["", "## Question-by-Question Review"])
    for r in records:
        ev = r["evaluation"]
        lines.extend(
            [
                "",
                f"### Q{r['question_number']}: {r.get('topic', category)} ({ev['score']}/10 — {ev.get('verdict', '')})",
                f"**Question:** {r['question']}",
                "",
                f"**Your Answer:**\n{r['user_answer']}",
                "",
                f"**Summary:** {ev.get('short_summary', '')}",
            ]
        )
        if ev.get("correct_points"):
            lines.append("\n**What Was Correct:**")
            lines.extend(f"- {p}" for p in ev["correct_points"])
        if ev.get("missing_points"):
            lines.append("\n**What Was Missing:**")
            lines.extend(f"- {p}" for p in ev["missing_points"])
        if ev.get("improvements"):
            lines.append("\n**How to Improve:**")
            lines.extend(f"- {p}" for p in ev["improvements"])
        lines.extend(["", "**Ideal Answer:**", ev.get("ideal_answer", "")])

    return "\n".join(lines).strip() + "\n"


# ---------------------------------------------------------------------------
# Streamlit Session State Helpers
# ---------------------------------------------------------------------------

def get_default_session_state() -> Dict[str, Any]:
    """Return the clean initial session state dictionary for MockMate."""
    return {
        "page": "home",
        "category": "Python",
        "difficulty": "Intermediate",
        "total_questions": 5,
        "current_index": 0,
        "questions": [],
        "records": [],
        "current_evaluated": False,
        "interview_error": None,
        "eval_error": None,
        "report": None,
        "report_error": None,
        "answer_widget_nonce": 0,
        "show_hint": False,
    }


def init_session_state(state: Any) -> None:
    """Populate missing keys in Streamlit session_state (or a dict-like object)."""
    defaults = get_default_session_state()
    for key, value in defaults.items():
        if key not in state:
            state[key] = value


def reset_interview_state(
    state: Any,
    go_to_page: str = "setup",
    keep_preferences: bool = True,
) -> None:
    """Reset all interview progress, answers, scores, and reports cleanly."""
    saved_category = state.get("category", "Python")
    saved_difficulty = state.get("difficulty", "Intermediate")
    saved_total = state.get("total_questions", 5)
    prev_nonce = int(state.get("answer_widget_nonce", 0))

    # Remove dynamic answer text-area widget keys so no stale drafts survive.
    for key in list(state.keys()):
        if isinstance(key, str) and key.startswith("answer_box_"):
            del state[key]

    defaults = get_default_session_state()
    for key, value in defaults.items():
        state[key] = value

    if keep_preferences:
        state["category"] = saved_category
        state["difficulty"] = saved_difficulty
        state["total_questions"] = saved_total

    state["page"] = go_to_page
    state["answer_widget_nonce"] = prev_nonce + 1
