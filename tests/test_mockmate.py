"""Unit tests for MockMate core modules (using mocked Gemini SDK responses)."""

from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config  # noqa: E402
from evaluator import evaluate_answer, generate_performance_report  # noqa: E402
from gemini_client import GeminiService, GeminiServiceError, classify_gemini_error  # noqa: E402
from prompts import (  # noqa: E402
    build_evaluation_prompt,
    build_question_prompt,
    build_report_prompt,
)
from question_generator import generate_question  # noqa: E402
from utils import (  # noqa: E402
    build_markdown_report,
    compute_score_stats,
    extract_json_object,
    get_score_tier,
    init_session_state,
    is_duplicate_question,
    reset_interview_state,
    validate_answer,
)


def _mock_client_returning(text: str, status: str = "completed") -> MagicMock:
    """Create a fake google-genai client returning a fake Interaction object."""
    client = MagicMock()
    client.interactions.create.return_value = SimpleNamespace(
        output_text=text,
        status=status,
    )
    return client


class TestConfigAndValidation(unittest.TestCase):
    def test_categories_and_difficulties_complete(self) -> None:
        expected = {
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
        }
        self.assertEqual(set(config.CATEGORIES), expected)
        self.assertEqual(config.DIFFICULTIES, ["Beginner", "Intermediate", "Advanced"])
        self.assertEqual(config.QUESTION_COUNTS, [5, 10, 15])

    def test_placeholder_api_key_ignored(self) -> None:
        with patch.dict(os.environ, {"GEMINI_API_KEY": "your_gemini_api_key_here"}, clear=False):
            with patch("config._read_streamlit_secret", return_value=""):
                self.assertEqual(config.get_api_key(), "")
                self.assertFalse(config.is_api_key_configured())

    def test_validate_answer(self) -> None:
        ok, msg = validate_answer("")
        self.assertFalse(ok)
        self.assertTrue(msg)

        ok, _ = validate_answer("   \n  ")
        self.assertFalse(ok)

        ok, _ = validate_answer("hi")
        self.assertFalse(ok)

        ok, msg = validate_answer("A hash map provides O(1) average lookup time.")
        self.assertTrue(ok)
        self.assertEqual(msg, "")


class TestJsonParsingAndHelpers(unittest.TestCase):
    def test_extract_plain_json(self) -> None:
        data = extract_json_object('{"question": "What is a mutex?", "topic": "Sync"}')
        self.assertEqual(data["topic"], "Sync")

    def test_extract_fenced_json(self) -> None:
        raw = 'Here is the JSON:\n```json\n{"score": 8, "verdict": "Strong"}\n```'
        data = extract_json_object(raw)
        self.assertEqual(data["score"], 8)

    def test_extract_json_with_wrapper_text(self) -> None:
        raw = 'Sure! {"a": 1, "b": "two"} Hope this helps.'
        self.assertEqual(extract_json_object(raw), {"a": 1, "b": "two"})

    def test_extract_invalid_json_raises(self) -> None:
        with self.assertRaises(ValueError):
            extract_json_object("no json here at all")
        with self.assertRaises(ValueError):
            extract_json_object("   ")

    def test_duplicate_detection(self) -> None:
        asked = ["Explain the difference between a process and a thread in OS."]
        self.assertTrue(
            is_duplicate_question(
                "Explain the difference between a process and a thread in OS!",
                asked,
            )
        )
        self.assertFalse(
            is_duplicate_question("What causes thrashing in virtual memory?", asked)
        )

    def test_score_stats_and_tiers(self) -> None:
        self.assertEqual(compute_score_stats([])["attempted"], 0)
        records = [
            {"evaluation": {"score": 8}},
            {"evaluation": {"score": 6}},
            {"evaluation": {"score": 10}},
        ]
        stats = compute_score_stats(records)
        self.assertEqual(stats["attempted"], 3)
        self.assertEqual(stats["total_score"], 24)
        self.assertEqual(stats["max_score"], 30)
        self.assertEqual(stats["average_score"], 8.0)
        self.assertEqual(stats["percentage"], 80.0)
        self.assertEqual(stats["lowest_score"], 6)
        self.assertEqual(stats["highest_score"], 10)

        self.assertEqual(get_score_tier(8)[0], "good")
        self.assertEqual(get_score_tier(6)[0], "mid")
        self.assertEqual(get_score_tier(3)[0], "low")


class TestSessionState(unittest.TestCase):
    def test_init_and_reset_preserves_preferences_and_clears_progress(self) -> None:
        state: dict = {}
        init_session_state(state)
        state["category"] = "DSA"
        state["difficulty"] = "Advanced"
        state["total_questions"] = 10
        state["page"] = "report"
        state["current_index"] = 3
        state["questions"] = [{"question": "Q1"}]
        state["records"] = [{"question_number": 1, "evaluation": {"score": 7}}]
        state["report"] = {"overall_feedback": "Good"}
        state["answer_box_0_0"] = "old draft"

        reset_interview_state(state, go_to_page="setup", keep_preferences=True)

        self.assertEqual(state["page"], "setup")
        self.assertEqual(state["category"], "DSA")
        self.assertEqual(state["difficulty"], "Advanced")
        self.assertEqual(state["total_questions"], 10)
        self.assertEqual(state["current_index"], 0)
        self.assertEqual(state["questions"], [])
        self.assertEqual(state["records"], [])
        self.assertIsNone(state["report"])
        self.assertNotIn("answer_box_0_0", state)
        self.assertEqual(state["answer_widget_nonce"], 1)


class TestGeminiServiceAndFlows(unittest.TestCase):
    def test_error_classification(self) -> None:
        self.assertEqual(
            classify_gemini_error(RuntimeError("429 RESOURCE_EXHAUSTED quota")).code,
            "quota_exceeded",
        )
        self.assertEqual(
            classify_gemini_error(RuntimeError("401 API_KEY_INVALID")).code,
            "auth_error",
        )
        self.assertEqual(
            classify_gemini_error(RuntimeError("Read timeout occurred")).code,
            "network_error",
        )
        self.assertEqual(
            classify_gemini_error(ValueError("bad json")).code,
            "invalid_response",
        )

    def test_missing_api_key_raises_clean_error(self) -> None:
        service = GeminiService(api_key="", model="gemini-helium", client=None)
        with self.assertRaises(GeminiServiceError) as ctx:
            service.generate_text("hello")
        self.assertEqual(ctx.exception.code, "missing_key")

    def test_question_generator_retries_duplicate(self) -> None:
        dup = json.dumps({"question": "What is a Python decorator?", "topic": "Decorators", "hint": "Functions"})
        fresh = json.dumps({"question": "How does Python garbage collection work?", "topic": "Memory", "hint": "Refcount"})
        client = MagicMock()
        client.interactions.create.side_effect = [
            SimpleNamespace(output_text=dup, status="completed"),
            SimpleNamespace(output_text=fresh, status="completed"),
        ]
        service = GeminiService(api_key="test", model="gemini-helium", client=client)

        result = generate_question(
            category="Python",
            difficulty="Intermediate",
            question_number=2,
            total_questions=5,
            previous_questions=["What is a Python decorator?"],
            service=service,
        )
        self.assertEqual(result["question_number"], 2)
        self.assertIn("garbage collection", result["question"])
        self.assertEqual(client.interactions.create.call_count, 2)

    def test_evaluate_answer_and_report_and_markdown_export(self) -> None:
        eval_payload = {
            "score": 8.4,
            "verdict": "Strong Answer",
            "short_summary": "Accurate explanation with minor omission on weak cycles.",
            "correct_points": ["Mentioned reference counting"],
            "missing_points": ["Did not mention cyclic GC generation thresholds"],
            "improvements": ["Give a quick code example of a cycle"],
            "ideal_answer": "Python uses reference counting plus a generational cyclic GC...",
        }
        client = _mock_client_returning(json.dumps(eval_payload))
        service = GeminiService(api_key="test", model="gemini-helium", client=client)

        ev = evaluate_answer(
            category="Python",
            difficulty="Intermediate",
            question="How does Python manage memory?",
            user_answer="It uses reference counting and a garbage collector for cycles.",
            service=service,
        )
        self.assertEqual(ev["score"], 8)
        self.assertEqual(ev["verdict"], "Strong Answer")

        records = [
            {
                "question_number": 1,
                "question": "How does Python manage memory?",
                "topic": "Memory Management",
                "user_answer": "It uses reference counting and a garbage collector for cycles.",
                "evaluation": ev,
            }
        ]
        report_payload = {
            "readiness_level": "Almost There",
            "overall_feedback": "Solid grasp of Python internals.",
            "strong_areas": ["Memory basics"],
            "improvement_areas": ["Generational GC details"],
            "recommendations": ["Review gc module docs"],
        }
        report_service = GeminiService(
            api_key="test",
            model="gemini-helium",
            client=_mock_client_returning(json.dumps(report_payload)),
        )
        report = generate_performance_report("Python", "Intermediate", records, service=report_service)
        self.assertEqual(report["readiness_level"], "Almost There")

        md = build_markdown_report("Python", "Intermediate", compute_score_stats(records), report, records)
        self.assertIn("# MockMate", md)
        self.assertIn("Almost There", md)
        self.assertIn("Ideal Answer", md)

    def test_prompts_contain_key_context(self) -> None:
        q_prompt = build_question_prompt("SQL", "Advanced", 3, 5, ["Explain INNER JOIN"])
        self.assertIn("Explain INNER JOIN", q_prompt)
        self.assertIn("Advanced", q_prompt)

        e_prompt = build_evaluation_prompt("HR", "Beginner", "Tell me about a conflict", "I talked to my teammate")
        self.assertIn("STAR", e_prompt)
        self.assertIn("I talked to my teammate", e_prompt)

        r_prompt = build_report_prompt(
            "DSA",
            "Intermediate",
            [
                {
                    "question_number": 1,
                    "topic": "Arrays",
                    "question": "Explain two pointers",
                    "user_answer": "Use two indices",
                    "evaluation": {"score": 7, "correct_points": ["Good idea"], "missing_points": ["Edge cases"]},
                }
            ],
        )
        self.assertIn("7 / 10", r_prompt)


if __name__ == "__main__":
    unittest.main()
