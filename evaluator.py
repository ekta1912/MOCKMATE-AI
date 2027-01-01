"""Answer evaluation and final performance report generation powered by Gemini."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import ValidationError

from gemini_client import GeminiService, GeminiServiceError, get_gemini_service
from prompts import build_evaluation_prompt, build_report_prompt
from utils import AnswerEvaluation, PerformanceReport, validate_answer


def evaluate_answer(
    category: str,
    difficulty: str,
    question: str,
    user_answer: str,
    service: Optional[GeminiService] = None,
) -> Dict[str, Any]:
    """Evaluate a candidate's submitted answer and return structured feedback."""
    is_valid, validation_msg = validate_answer(user_answer)
    if not is_valid:
        raise ValueError(validation_msg)

    ai_service = service or get_gemini_service()
    prompt = build_evaluation_prompt(
        category=category,
        difficulty=difficulty,
        question=question,
        user_answer=user_answer.strip(),
    )

    raw_data = ai_service.generate_json(prompt)
    try:
        validated = AnswerEvaluation.model_validate(raw_data)
    except ValidationError as exc:
        raise GeminiServiceError(
            "Gemini returned feedback in an unexpected format. Please try submitting again.",
            code="invalid_response",
        ) from exc

    return validated.model_dump()


def generate_performance_report(
    category: str,
    difficulty: str,
    records: List[Dict[str, Any]],
    service: Optional[GeminiService] = None,
) -> Dict[str, Any]:
    """Generate an end-of-interview AI performance report from actual answers."""
    if not records:
        raise ValueError("At least one answered question is required to generate a report.")

    ai_service = service or get_gemini_service()
    prompt = build_report_prompt(
        category=category,
        difficulty=difficulty,
        records=records,
    )

    raw_data = ai_service.generate_json(prompt)
    try:
        validated = PerformanceReport.model_validate(raw_data)
    except ValidationError as exc:
        raise GeminiServiceError(
            "Gemini returned the performance report in an unexpected format. "
            "Your scores are saved below — click Retry Report to try again.",
            code="invalid_response",
        ) from exc

    return validated.model_dump()
