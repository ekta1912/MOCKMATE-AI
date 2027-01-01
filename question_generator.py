"""Interview question generation powered by Gemini."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import ValidationError

from gemini_client import GeminiService, GeminiServiceError, get_gemini_service
from prompts import build_question_prompt
from utils import GeneratedQuestion, is_duplicate_question


def generate_question(
    category: str,
    difficulty: str,
    question_number: int,
    total_questions: int,
    previous_questions: Optional[List[str]] = None,
    service: Optional[GeminiService] = None,
    max_attempts: int = 2,
) -> Dict[str, Any]:
    """Generate one unique interview question tailored to category and difficulty.

    Automatically retries once if the model produces a near-duplicate of a
    question already asked in the current interview session.
    """
    asked = list(previous_questions or [])
    ai_service = service or get_gemini_service()
    avoid_list = list(asked)

    last_error: Optional[Exception] = None
    for attempt in range(max(1, max_attempts)):
        prompt = build_question_prompt(
            category=category,
            difficulty=difficulty,
            question_number=question_number,
            total_questions=total_questions,
            previous_questions=avoid_list,
        )

        raw_data = ai_service.generate_json(prompt)
        try:
            validated = GeneratedQuestion.model_validate(raw_data)
        except ValidationError as exc:
            last_error = exc
            if attempt + 1 < max_attempts:
                continue
            raise GeminiServiceError(
                "Gemini returned a question in an unexpected format. Please click Retry.",
                code="invalid_response",
            ) from exc

        if is_duplicate_question(validated.question, asked):
            avoid_list.append(validated.question)
            if attempt + 1 < max_attempts:
                continue
            # If the retry still overlaps, raise cleanly rather than silently repeating
            raise GeminiServiceError(
                "Gemini generated a duplicate question. Please click Retry for a fresh question.",
                code="invalid_response",
            )

        return {
            "question_number": question_number,
            "question": validated.question,
            "topic": validated.topic or category,
            "hint": validated.hint,
        }

    raise GeminiServiceError(
        "Unable to generate a valid interview question. Please try again.",
        code="invalid_response",
    ) from last_error
