"""Structured prompt templates for MockMate interview generation and evaluation."""

from __future__ import annotations

from typing import Dict, List

INTERVIEWER_SYSTEM_INSTRUCTION = (
    "You are MockMate, an experienced, fair, and encouraging technical and behavioral "
    "interviewer. Your job is to conduct realistic mock interviews, evaluate answers "
    "objectively, and provide actionable coaching. "
    "Always respond strictly with a single valid JSON object matching the requested schema. "
    "Do not include markdown code fences, commentary, or extra text outside the JSON."
)

CATEGORY_FOCUS: Dict[str, str] = {
    "DSA": "data structures, algorithms, approach selection, edge cases, and time/space complexity",
    "C++": "C++ language fundamentals, pointers/references, RAII, STL, memory management, and modern C++",
    "Python": "Python internals, data structures, generators, decorators, OOP, GIL, and idiomatic code",
    "Java": "Java language features, JVM internals, collections, multithreading, GC, and best practices",
    "SQL": "writing and reasoning about SQL queries, joins, CTEs, window functions, indexing, and performance",
    "DBMS": "relational modeling, normalization, ACID properties, isolation levels, locking, and indexing",
    "Operating Systems": "processes, threads, CPU scheduling, synchronization, deadlocks, memory, and paging",
    "Computer Networks": "OSI/TCP-IP layers, TCP vs UDP, HTTP/HTTPS, DNS, TLS, routing, and congestion control",
    "OOPS": "encapsulation, abstraction, inheritance, polymorphism, composition, design principles, and SOLID",
    "HR": "behavioral scenarios best answered with the STAR method (Situation, Task, Action, Result), teamwork, ownership, and communication",
}


def build_question_prompt(
    category: str,
    difficulty: str,
    question_number: int,
    total_questions: int,
    previous_questions: List[str],
) -> str:
    """Build a prompt instructing Gemini to generate one unique interview question."""
    focus = CATEGORY_FOCUS.get(category, f"core {category} concepts and real-world scenarios")
    if previous_questions:
        prev_block = "\n".join(f"- {q}" for q in previous_questions)
    else:
        prev_block = "- None yet (this is the first question)."

    return f"""Generate ONE realistic, concise interview question for a mock interview.

Interview Details:
- Category: {category} (focus on: {focus})
- Difficulty: {difficulty}
- Question Position: {question_number} of {total_questions}

Difficulty Calibration:
- Beginner: foundational concepts, clear definitions, and basic practical understanding.
- Intermediate: real-world application, trade-offs, debugging/querying reasoning, or multi-step explanation.
- Advanced: deep internals, subtle edge cases, performance/scalability trade-offs, or nuanced behavioral judgment.

Previously Asked Questions (DO NOT repeat, overlap heavily, or paraphrase any of these):
{prev_block}

Rules:
- Keep the question focused so a candidate can answer it thoughtfully in a text box (1 to 3 sentences).
- Pick a distinct subtopic within {category} that has not already been covered.
- Provide a subtle `hint` that nudges thinking without revealing the full answer.

Return ONLY a valid JSON object with this exact schema:
{{
  "question": "string - the interview question",
  "topic": "string - short 2 to 4 word subtopic label",
  "hint": "string - one concise, non-spoiling hint"
}}"""


def build_evaluation_prompt(
    category: str,
    difficulty: str,
    question: str,
    user_answer: str,
) -> str:
    """Build a prompt instructing Gemini to evaluate a candidate's answer."""
    extra_rubric = (
        "For HR questions, look for specificity, personal ownership, concrete actions, and measurable outcomes (STAR structure)."
        if category == "HR"
        else "For technical questions, evaluate conceptual accuracy, depth, edge cases, examples, and complexity/trade-offs where relevant."
    )

    return f"""Evaluate the candidate's answer to this mock interview question.

Context:
- Category: {category}
- Difficulty: {difficulty}
- Question: {question}

Candidate's Answer:
\"\"\"{user_answer}\"\"\"

Scoring Rubric (integer from 0 to 10):
- 0-2: Off-topic, factually wrong, gibberish, repeats the question, or almost no meaningful content.
- 3-4: Shows vague awareness but misses core concepts or contains major inaccuracies.
- 5-6: Partially correct; captures the main idea but lacks depth, clarity, or key details.
- 7-8: Solid, accurate answer covering key points with only minor omissions or polish needed.
- 9-10: Exceptional, precise, well-structured answer worthy of a strong hire at {difficulty} level.

Evaluation Rules:
- Be honest, fair, and strictly grounded in the candidate's actual submitted answer. Do not inflate scores.
- {extra_rubric}
- Write clear, constructive feedback tailored to the {difficulty} level.
- Provide an `ideal_answer` that is thorough, clear, well-structured, and ready to study from.
- Keep list items concise and specific (2 to 4 items per list; use an empty list only if truly none apply, e.g. if the answer is completely wrong, `correct_points` may be empty or contain one brief note).

Return ONLY a valid JSON object with this exact schema:
{{
  "score": 0,
  "verdict": "string - short label such as 'Strong Answer', 'Good Foundation', 'Needs Depth', or 'Needs Improvement'",
  "short_summary": "string - 1 to 2 sentence overall assessment of the submitted answer",
  "correct_points": ["string - what the candidate got right"],
  "missing_points": ["string - important concepts or details that were missing or inaccurate"],
  "improvements": ["string - specific actionable ways to strengthen this answer"],
  "ideal_answer": "string - model interview-ready answer for comparison"
}}"""


def build_report_prompt(
    category: str,
    difficulty: str,
    records: List[dict],
) -> str:
    """Build a prompt instructing Gemini to generate the final performance report."""
    total_score = sum(int(r["evaluation"]["score"]) for r in records)
    max_score = len(records) * 10
    avg_score = round(total_score / len(records), 1) if records else 0.0

    transcript_lines = []
    for r in records:
        ev = r["evaluation"]
        missing = "; ".join(ev.get("missing_points", [])[:3]) or "None noted"
        correct = "; ".join(ev.get("correct_points", [])[:3]) or "None noted"
        transcript_lines.append(
            f"Q{r['question_number']} [{r.get('topic', category)}] — Score: {ev['score']}/10\n"
            f"Question: {r['question']}\n"
            f"Candidate Answer: {r['user_answer']}\n"
            f"Correct: {correct}\n"
            f"Missing: {missing}"
        )

    transcript = "\n\n".join(transcript_lines)

    return f"""Generate a final mock interview performance report based strictly on the candidate's actual answers and scores below.

Session Summary:
- Category: {category}
- Difficulty: {difficulty}
- Questions Attempted: {len(records)}
- Total Score: {total_score} / {max_score}
- Average Score: {avg_score} / 10

Interview Transcript & Per-Question Evaluations:
{transcript}

Rules:
- Ground every observation directly in the transcript above; do not invent topics that were not asked.
- Be encouraging yet honest. If scores are low, clearly identify foundational gaps and a realistic study plan.
- Make `recommendations` practical, specific, and prioritized.
- Provide 2 to 4 items each for `strong_areas`, `improvement_areas`, and `recommendations`.
  (If there are no clear strengths due to very low scores, name the best relative aspect or state 'Needs foundational review across attempted topics'.)

Return ONLY a valid JSON object with this exact schema:
{{
  "readiness_level": "string - one of 'Interview Ready', 'Almost There', 'Developing', or 'Needs Focused Practice'",
  "overall_feedback": "string - 3 to 4 sentence cohesive performance summary",
  "strong_areas": ["string - specific topics or skills demonstrated well"],
  "improvement_areas": ["string - specific topics or habits that need improvement"],
  "recommendations": ["string - concrete next-step preparation recommendations"]
}}"""
