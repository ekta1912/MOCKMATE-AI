"""MockMate — AI Interview Preparation Assistant (Streamlit Frontend)."""

from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st

from config import (
    APP_NAME,
    APP_SUBTITLE,
    APP_TAGLINE,
    CATEGORIES,
    CATEGORY_META,
    DIFFICULTIES,
    DIFFICULTY_DESCRIPTIONS,
    QUESTION_COUNTS,
    get_model_name,
    is_api_key_configured,
)
from evaluator import evaluate_answer, generate_performance_report
from gemini_client import GeminiServiceError
from question_generator import generate_question
from styles import CUSTOM_CSS
from utils import (
    build_markdown_report,
    compute_score_stats,
    get_score_tier,
    init_session_state,
    reset_interview_state,
    sanitize_multiline_text,
    sanitize_text,
    validate_answer,
)

# ---------------------------------------------------------------------------
# Page Setup & Reusable UI Helpers
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title=f"{APP_NAME} — {APP_SUBTITLE}",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_session_state(st.session_state)


def _render_html(markup: str) -> None:
    """Render HTML safely without accidental Markdown code-block indentation."""
    st.markdown(markup.strip(), unsafe_allow_html=True)


def render_navbar() -> None:
    """Render the persistent top brand header with API configuration status."""
    api_ready = is_api_key_configured()
    status_cls = "mm-status-ok" if api_ready else "mm-status-warn"
    status_text = "Gemini Ready" if api_ready else "API Key Required"

    _render_html(
        f"""
<div class="mm-navbar">
  <div class="mm-brand">
    <div class="mm-logo-box">MM</div>
    <div>
      <div class="mm-brand-title">{sanitize_text(APP_NAME)}</div>
      <div class="mm-brand-sub">{sanitize_text(APP_SUBTITLE)}</div>
    </div>
  </div>
  <div class="mm-status-pill {status_cls}">
    <span class="mm-dot"></span>
    <span>{sanitize_text(status_text)}</span>
  </div>
</div>
"""
    )


def render_api_key_notice() -> None:
    """Display a clear, beginner-friendly API key setup guide when missing."""
    st.warning(
        "**Gemini API key not configured.** To generate questions, evaluate answers, "
        "and build performance reports, add `GEMINI_API_KEY` before starting an interview.",
        icon="🔑",
    )
    with st.expander("How to configure GEMINI_API_KEY"):
        st.markdown(
            """
1. Get an API key from [Google AI Studio](https://aistudio.google.com/apikey).
2. Copy `.env.example` to `.env` in the project root and paste your key:
   ```env
   GEMINI_API_KEY=your_actual_key_here
   ```
   *(Or set it in `.streamlit/secrets.toml` for Streamlit Cloud, or as an environment variable.)*
3. Restart the Streamlit app and refresh this page.

> **Security note:** Never commit `.env` or `.streamlit/secrets.toml` to Git. Both are already listed in `.gitignore`.
"""
        )


def render_bullet_card(title: str, items: List[str], variant: str, empty_text: str) -> None:
    """Render a styled card containing a titled bulleted list."""
    if items:
        li_html = "".join(f"<li>{sanitize_text(item)}</li>" for item in items)
        body_html = f'<ul class="mm-fb-list">{li_html}</ul>'
    else:
        body_html = f'<p class="mm-feature-text">{sanitize_text(empty_text)}</p>'

    _render_html(
        f"""
<div class="mm-feedback-box {variant}">
  <div class="mm-fb-title">{sanitize_text(title)}</div>
  {body_html}
</div>
"""
    )


def render_stat_card(label: str, value: str, meta: str = "") -> None:
    """Render a compact dashboard KPI card."""
    meta_html = f'<div class="mm-stat-meta">{sanitize_text(meta)}</div>' if meta else ""
    _render_html(
        f"""
<div class="mm-stat-card">
  <div class="mm-stat-label">{sanitize_text(label)}</div>
  <div class="mm-stat-value">{sanitize_text(value)}</div>
  {meta_html}
</div>
"""
    )


# ---------------------------------------------------------------------------
# View 1: Home Page
# ---------------------------------------------------------------------------

def render_home_page() -> None:
    """Render the modern MockMate landing page."""
    _render_html(
        f"""
<div class="mm-hero">
  <div class="mm-eyebrow">✨ AI-Powered Interview Coach</div>
  <h1 class="mm-hero-title">Ace your next interview with <span class="mm-gradient-text">{sanitize_text(APP_NAME)}</span></h1>
  <p class="mm-hero-desc">{sanitize_text(APP_TAGLINE)}</p>
  <p class="mm-hero-subdesc">
    Practice realistic technical and HR questions one at a time, receive honest 0–10 rubric
    evaluations with ideal answers, and finish with a personalized study report.
  </p>
</div>
"""
    )

    _, center_col, _ = st.columns([1.3, 1, 1.3])
    with center_col:
        if st.button("Start Interview →", type="primary", use_container_width=True):
            st.session_state["page"] = "setup"
            st.rerun()

    if not is_api_key_configured():
        st.write("")
        render_api_key_notice()

    st.write("")
    col1, col2, col3 = st.columns(3, gap="medium")
    features = [
        (
            "🎯",
            "Adaptive Questioning",
            "Tailored questions generated live for your chosen domain and difficulty, with duplicate avoidance across the session.",
        ),
        (
            "🧠",
            "Actionable AI Feedback",
            "Every answer gets a score out of 10, what you nailed, what was missing, improvement tips, and an ideal model answer.",
        ),
        (
            "📊",
            "Performance Report",
            "Complete the session to unlock strong areas, improvement priorities, readiness level, and downloadable Markdown notes.",
        ),
    ]
    for col, (icon, title, desc) in zip((col1, col2, col3), features):
        with col:
            _render_html(
                f"""
<div class="mm-card">
  <div class="mm-feature-icon">{icon}</div>
  <div class="mm-feature-title">{sanitize_text(title)}</div>
  <p class="mm-feature-text">{sanitize_text(desc)}</p>
</div>
"""
            )

    st.write("")
    st.write("")
    _render_html(
        '<div style="text-align:center;">'
        '<div class="mm-section-title">10 Interview Tracks Covered</div>'
        '<div class="mm-section-sub">Switch effortlessly between core CS fundamentals, programming languages, and HR rounds.</div>'
        "</div>"
    )

    chips = "".join(
        f'<span class="mm-chip">{CATEGORY_META[cat]["icon"]} {sanitize_text(cat)}</span>'
        for cat in CATEGORIES
    )
    _render_html(f'<div class="mm-chip-wrap">{chips}</div>')


# ---------------------------------------------------------------------------
# View 2: Interview Setup
# ---------------------------------------------------------------------------

def render_setup_page() -> None:
    """Render interview configuration screen (category, difficulty, count)."""
    if st.button("← Back to Home"):
        st.session_state["page"] = "home"
        st.rerun()

    _render_html(
        """
<div style="margin-top:0.5rem;">
  <div class="mm-section-title">Configure Your Mock Interview</div>
  <div class="mm-section-sub">Choose your focus area, difficulty level, and session length.</div>
</div>
"""
    )

    if not is_api_key_configured():
        render_api_key_notice()

    with st.container(border=True):
        left, right = st.columns([1.2, 1], gap="large")

        with left:
            current_cat = st.session_state.get("category", "Python")
            cat_index = CATEGORIES.index(current_cat) if current_cat in CATEGORIES else 0
            selected_category = st.selectbox(
                "Interview Category",
                options=CATEGORIES,
                index=cat_index,
                format_func=lambda c: f"{CATEGORY_META[c]['icon']}  {c}",
                help="Select the technical or behavioral subject you want to practice.",
            )

            meta = CATEGORY_META[selected_category]
            _render_html(
                f"""
<div class="mm-user-answer-card" style="margin-top:0.4rem; margin-bottom:0.2rem;">
  <strong>{meta['icon']} {sanitize_text(selected_category)}:</strong> {sanitize_text(meta['desc'])}
</div>
"""
            )

        with right:
            current_diff = st.session_state.get("difficulty", "Intermediate")
            diff_index = DIFFICULTIES.index(current_diff) if current_diff in DIFFICULTIES else 1
            selected_difficulty = st.radio(
                "Difficulty Level",
                options=DIFFICULTIES,
                index=diff_index,
                horizontal=True,
                help="Controls question depth and evaluation strictness.",
            )
            st.caption(DIFFICULTY_DESCRIPTIONS[selected_difficulty])

            current_count = int(st.session_state.get("total_questions", 5))
            count_index = QUESTION_COUNTS.index(current_count) if current_count in QUESTION_COUNTS else 0
            selected_count = st.radio(
                "Number of Questions",
                options=QUESTION_COUNTS,
                index=count_index,
                horizontal=True,
                format_func=lambda n: f"{n} Questions",
            )
            est_mins = selected_count * 2
            st.caption(f"Estimated session time: ~{est_mins} minutes")

    # Summary strip before launch
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        render_stat_card("Category", selected_category)
    with s2:
        render_stat_card("Difficulty", selected_difficulty)
    with s3:
        render_stat_card("Questions", str(selected_count))
    with s4:
        render_stat_card("AI Model", get_model_name())

    st.write("")
    _, cta_col, _ = st.columns([1.2, 1.4, 1.2])
    with cta_col:
        start_disabled = not is_api_key_configured()
        if st.button(
            "Launch Mock Interview →",
            type="primary",
            use_container_width=True,
            disabled=start_disabled,
        ):
            st.session_state["category"] = selected_category
            st.session_state["difficulty"] = selected_difficulty
            st.session_state["total_questions"] = selected_count
            reset_interview_state(
                st.session_state,
                go_to_page="interview",
                keep_preferences=True,
            )
            st.rerun()

    if start_disabled:
        st.caption("Configure `GEMINI_API_KEY` above to enable launching the interview.")


# ---------------------------------------------------------------------------
# View 3: AI Mock Interview Session
# ---------------------------------------------------------------------------

def _fetch_current_question() -> None:
    """Generate the question for `current_index` using Gemini."""
    category = st.session_state["category"]
    difficulty = st.session_state["difficulty"]
    total = int(st.session_state["total_questions"])
    idx = int(st.session_state["current_index"])
    asked = [q["question"] for q in st.session_state["questions"]]

    st.session_state["interview_error"] = None
    with st.spinner(f"Generating question {idx + 1} of {total} with Gemini..."):
        try:
            q_data = generate_question(
                category=category,
                difficulty=difficulty,
                question_number=idx + 1,
                total_questions=total,
                previous_questions=asked,
            )
            st.session_state["questions"].append(q_data)
            st.session_state["show_hint"] = False
        except GeminiServiceError as exc:
            st.session_state["interview_error"] = exc.user_message


def _render_question_history(previous_records: List[Dict[str, Any]]) -> None:
    """Render an expandable log of earlier questions and submitted answers."""
    if not previous_records:
        return

    st.write("")
    _render_html(
        f'<div class="mm-section-title" style="font-size:1.05rem;">Previous Questions & Answers ({len(previous_records)})</div>'
    )
    for rec in reversed(previous_records):
        ev = rec["evaluation"]
        tier, _ = get_score_tier(ev["score"])
        header = (
            f"Q{rec['question_number']} · {rec.get('topic', st.session_state['category'])} "
            f"— Score: {ev['score']}/10 ({ev.get('verdict', '')})"
        )
        with st.expander(header):
            _render_html(
                f"""
<div class="mm-badge-row">
  <span class="mm-badge mm-badge-{tier}">{ev['score']} / 10</span>
  <span class="mm-badge mm-badge-neutral">{sanitize_text(rec.get('topic', ''))}</span>
</div>
<p style="font-weight:600; color:#0F172A; margin-bottom:0.55rem;">{sanitize_multiline_text(rec['question'])}</p>
<div class="mm-user-answer-card">
  <strong>Your Answer:</strong><br>{sanitize_multiline_text(rec['user_answer'])}
</div>
<p style="color:#475569; font-size:0.9rem; margin-bottom:0.5rem;"><strong>Feedback Summary:</strong> {sanitize_text(ev.get('short_summary', ''))}</p>
<div class="mm-ideal-card">
  <strong style="color:#3730A3;">Ideal Answer:</strong><br>{sanitize_multiline_text(ev.get('ideal_answer', ''))}
</div>
"""
            )


def _render_evaluation_panel(record: Dict[str, Any], is_last_question: bool) -> None:
    """Display the evaluation score, feedback breakdown, and ideal answer."""
    ev = record["evaluation"]
    score = int(ev["score"])
    tier, tier_label = get_score_tier(score)
    verdict = ev.get("verdict") or tier_label
    summary = ev.get("short_summary") or "Review the structured feedback and model answer below."

    _render_html(
        f"""
<div class="mm-eval-banner">
  <div style="flex:1; min-width:220px;">
    <div class="mm-badge-row" style="margin-bottom:0.45rem;">
      <span class="mm-badge mm-badge-{tier}">{sanitize_text(verdict)}</span>
      <span class="mm-badge mm-badge-neutral">Evaluated by Gemini</span>
    </div>
    <p style="margin:0; font-size:0.96rem; color:#334155; line-height:1.55;">
      {sanitize_text(summary)}
    </p>
  </div>
  <div class="mm-score-circle mm-score-{tier}">
    <span class="mm-score-num">{score}</span>
    <span class="mm-score-denom">out of 10</span>
  </div>
</div>
"""
    )

    with st.expander("View your submitted answer"):
        _render_html(
            f'<div class="mm-user-answer-card" style="margin-bottom:0;">{sanitize_multiline_text(record["user_answer"])}</div>'
        )

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        render_bullet_card(
            "✅ What Was Correct",
            ev.get("correct_points", []),
            variant="good",
            empty_text="No strong points were identified in this attempt. Review the ideal answer carefully.",
        )
    with c2:
        render_bullet_card(
            "⚠️ What Was Missing",
            ev.get("missing_points", []),
            variant="warn",
            empty_text="No major gaps identified — great coverage!",
        )
    with c3:
        render_bullet_card(
            "🚀 How to Improve",
            ev.get("improvements", []),
            variant="info",
            empty_text="Keep practicing concise, structured delivery.",
        )

    _render_html(
        f"""
<div class="mm-ideal-card">
  <div class="mm-fb-title" style="color:#3730A3; margin-bottom:0.45rem;">💡 Ideal Answer for Comparison</div>
  <div>{sanitize_multiline_text(ev.get('ideal_answer', ''))}</div>
</div>
"""
    )

    st.write("")
    _, next_col = st.columns([2, 1])
    with next_col:
        btn_label = "View Final Report →" if is_last_question else "Next Question →"
        if st.button(btn_label, type="primary", use_container_width=True):
            if is_last_question:
                st.session_state["page"] = "report"
            else:
                st.session_state["current_index"] += 1
                st.session_state["current_evaluated"] = False
                st.session_state["interview_error"] = None
                st.session_state["eval_error"] = None
                st.session_state["show_hint"] = False
            st.rerun()


def render_interview_page() -> None:
    """Render the active Q&A interview loop."""
    category = st.session_state["category"]
    difficulty = st.session_state["difficulty"]
    total = int(st.session_state["total_questions"])
    idx = int(st.session_state["current_index"])
    records: List[Dict[str, Any]] = st.session_state["records"]
    questions: List[Dict[str, Any]] = st.session_state["questions"]

    if idx >= total:
        st.session_state["page"] = "report"
        st.rerun()
        return

    # Top action row
    top_left, top_right = st.columns([3, 1])
    with top_left:
        _render_html(
            f"""
<div class="mm-badge-row" style="margin-top:0.25rem;">
  <span class="mm-badge mm-badge-primary">{CATEGORY_META.get(category, {}).get('icon', '🎯')} {sanitize_text(category)}</span>
  <span class="mm-badge mm-badge-neutral">{sanitize_text(difficulty)}</span>
  <span class="mm-badge mm-badge-neutral">{total} Questions</span>
</div>
"""
        )
    with top_right:
        if st.button("Restart Interview", use_container_width=True):
            reset_interview_state(st.session_state, go_to_page="setup", keep_preferences=True)
            st.rerun()

    # Progress bar & live KPIs
    stats = compute_score_stats(records)
    completed = stats["attempted"]
    pct = round((completed / total) * 100) if total > 0 else 0

    _render_html(
        f"""
<div class="mm-progress-wrap">
  <div class="mm-progress-top">
    <span>Question {idx + 1} of {total}</span>
    <span>{completed} / {total} completed ({pct}%)</span>
  </div>
  <div class="mm-progress-track">
    <div class="mm-progress-fill" style="width:{pct}%;"></div>
  </div>
</div>
"""
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_stat_card("Progress", f"{completed}/{total}", "Questions evaluated")
    with k2:
        total_display = f"{stats['total_score']}/{stats['max_score']}" if completed else "—"
        render_stat_card("Total Score", total_display, "Running total")
    with k3:
        avg_display = f"{stats['average_score']}/10" if completed else "—"
        render_stat_card("Average", avg_display, "Live mean score")
    with k4:
        render_stat_card("Remaining", str(max(0, total - completed)), "Including current")

    # Fetch question if not yet generated for this index
    if len(questions) <= idx and st.session_state.get("interview_error") is None:
        _fetch_current_question()

    error_msg = st.session_state.get("interview_error")
    if len(questions) <= idx and error_msg:
        st.error(error_msg, icon="⚠️")
        c_retry, c_back = st.columns([1, 1])
        with c_retry:
            if st.button("🔄 Retry Question Generation", type="primary", use_container_width=True):
                st.session_state["interview_error"] = None
                st.rerun()
        with c_back:
            if st.button("← Back to Setup", use_container_width=True):
                reset_interview_state(st.session_state, go_to_page="setup", keep_preferences=True)
                st.rerun()
        _render_question_history(records)
        return

    current_q = questions[idx]
    topic = current_q.get("topic", category)
    hint = current_q.get("hint", "")

    _render_html(
        f"""
<div class="mm-question-card">
  <div class="mm-badge-row">
    <span class="mm-badge mm-badge-primary">Question {idx + 1} of {total}</span>
    <span class="mm-badge mm-badge-neutral">{sanitize_text(topic)}</span>
  </div>
  <p class="mm-question-text">{sanitize_multiline_text(current_q['question'])}</p>
</div>
"""
    )

    if not st.session_state.get("current_evaluated", False):
        placeholder = (
            "Structure your answer using STAR: Situation, Task, Action, and measurable Result..."
            if category == "HR"
            else "Write a clear, structured answer explaining key concepts, approach, edge cases, and trade-offs..."
        )
        nonce = int(st.session_state.get("answer_widget_nonce", 0))
        answer_key = f"answer_box_{nonce}_{idx}"
        user_answer = st.text_area(
            "Your Answer",
            key=answer_key,
            height=190,
            placeholder=placeholder,
            help="Write as you would explain it in a real interview. Empty submissions are blocked.",
        )

        if st.session_state.get("eval_error"):
            st.error(st.session_state["eval_error"], icon="⚠️")

        btn_submit, btn_hint, _ = st.columns([1.3, 0.9, 1.8])
        with btn_submit:
            submit_clicked = st.button("Submit Answer", type="primary", use_container_width=True)
        with btn_hint:
            if hint:
                hint_label = "Hide Hint" if st.session_state.get("show_hint") else "Show Hint"
                if st.button(hint_label, use_container_width=True):
                    st.session_state["show_hint"] = not st.session_state.get("show_hint", False)
                    st.rerun()

        if hint and st.session_state.get("show_hint"):
            _render_html(
                f'<div class="mm-hint-box"><strong>Hint:</strong> {sanitize_text(hint)}</div>'
            )

        if submit_clicked:
            is_valid, validation_msg = validate_answer(user_answer)
            if not is_valid:
                st.session_state["eval_error"] = validation_msg
                st.rerun()

            st.session_state["eval_error"] = None
            with st.spinner("Evaluating your answer and generating ideal response..."):
                try:
                    evaluation = evaluate_answer(
                        category=category,
                        difficulty=difficulty,
                        question=current_q["question"],
                        user_answer=user_answer.strip(),
                    )
                    st.session_state["records"].append(
                        {
                            "question_number": idx + 1,
                            "question": current_q["question"],
                            "topic": topic,
                            "user_answer": user_answer.strip(),
                            "evaluation": evaluation,
                        }
                    )
                    st.session_state["current_evaluated"] = True
                    st.session_state["show_hint"] = False
                    st.rerun()
                except GeminiServiceError as exc:
                    st.session_state["eval_error"] = exc.user_message
                    st.rerun()
                except ValueError as exc:
                    st.session_state["eval_error"] = str(exc)
                    st.rerun()
    else:
        current_record = records[idx]
        _render_evaluation_panel(current_record, is_last_question=(idx + 1 >= total))

    # Show history of earlier questions (exclude current if already rendered above)
    earlier_records = records[:idx]
    _render_question_history(earlier_records)


# ---------------------------------------------------------------------------
# View 4: Final Performance Report
# ---------------------------------------------------------------------------

def render_report_page() -> None:
    """Render the comprehensive end-of-interview performance report."""
    category = st.session_state["category"]
    difficulty = st.session_state["difficulty"]
    records: List[Dict[str, Any]] = st.session_state["records"]
    stats = compute_score_stats(records)

    if stats["attempted"] == 0:
        st.info("No completed answers found yet. Start an interview to generate your report.")
        if st.button("Start Interview", type="primary"):
            reset_interview_state(st.session_state, go_to_page="setup", keep_preferences=True)
            st.rerun()
        return

    # Fetch AI report once per completed interview
    if st.session_state.get("report") is None and st.session_state.get("report_error") is None:
        with st.spinner("Analyzing all your answers and building your performance report..."):
            try:
                report = generate_performance_report(
                    category=category,
                    difficulty=difficulty,
                    records=records,
                )
                st.session_state["report"] = report
            except GeminiServiceError as exc:
                st.session_state["report_error"] = exc.user_message

    report: Dict[str, Any] | None = st.session_state.get("report")
    avg_tier, avg_label = get_score_tier(stats["average_score"])
    readiness = report.get("readiness_level", avg_label) if report else avg_label

    _render_html(
        f"""
<div class="mm-report-hero">
  <span class="mm-readiness-pill">{sanitize_text(readiness)}</span>
  <h2>Interview Complete — {sanitize_text(category)}</h2>
  <p>
    {sanitize_text(difficulty)} level · {stats['attempted']} question(s) attempted ·
    Average score {stats['average_score']}/10 ({stats['percentage']}%)
  </p>
</div>
"""
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_stat_card(
            "Total Score",
            f"{stats['total_score']} / {stats['max_score']}",
            f"{stats['percentage']}% overall",
        )
    with k2:
        render_stat_card(
            "Average Score",
            f"{stats['average_score']} / 10",
            avg_label,
        )
    with k3:
        render_stat_card(
            "Attempted",
            str(stats["attempted"]),
            f"of {st.session_state['total_questions']} planned",
        )
    with k4:
        render_stat_card(
            "Score Range",
            f"{stats['lowest_score']} – {stats['highest_score']}",
            "Lowest to highest (/10)",
        )

    st.write("")
    if st.session_state.get("report_error"):
        st.warning(st.session_state["report_error"], icon="⚠️")
        if st.button("🔄 Retry AI Report Summary"):
            st.session_state["report_error"] = None
            st.rerun()

    if report:
        _render_html(
            f"""
<div class="mm-panel-card">
  <div class="mm-fb-title" style="font-size:1.05rem; margin-bottom:0.45rem;">📝 Overall AI Feedback</div>
  <p style="margin:0; color:#334155; font-size:0.95rem; line-height:1.65;">
    {sanitize_multiline_text(report.get('overall_feedback', ''))}
  </p>
</div>
"""
        )

        c1, c2, c3 = st.columns(3, gap="medium")
        with c1:
            render_bullet_card(
                "💪 Strong Areas",
                report.get("strong_areas", []),
                variant="good",
                empty_text="Keep practicing to build clear strengths in this track.",
            )
        with c2:
            render_bullet_card(
                "🎯 Areas Needing Improvement",
                report.get("improvement_areas", []),
                variant="warn",
                empty_text="Great consistency across all attempted topics.",
            )
        with c3:
            render_bullet_card(
                "📚 Preparation Recommendations",
                report.get("recommendations", []),
                variant="info",
                empty_text="Continue solving mixed-difficulty questions under time limits.",
            )

    # Visual per-question score breakdown bars
    st.write("")
    _render_html('<div class="mm-section-title" style="font-size:1.15rem;">Score Breakdown</div>')
    bar_rows = []
    for rec in records:
        ev = rec["evaluation"]
        score = int(ev["score"])
        tier, _ = get_score_tier(score)
        color_map = {"good": "#059669", "mid": "#D97706", "low": "#DC2626"}
        bar_color = color_map[tier]
        width = max(4, score * 10)
        bar_rows.append(
            f'<div style="display:flex; align-items:center; gap:0.85rem; margin-bottom:0.65rem;">'
            f'<div style="min-width:190px; font-size:0.86rem; font-weight:600; color:#334155;">'
            f'Q{rec["question_number"]} · {sanitize_text(rec.get("topic", category))}</div>'
            f'<div style="flex:1; height:11px; background:#F1F5F9; border-radius:999px; overflow:hidden;">'
            f'<div style="width:{width}%; height:100%; background:{bar_color}; border-radius:999px;"></div></div>'
            f'<div style="min-width:48px; text-align:right; font-weight:700; font-size:0.86rem; color:{bar_color};">'
            f'{score}/10</div></div>'
        )
    _render_html(f'<div class="mm-panel-card">{"".join(bar_rows)}</div>')

    # Full review expanders
    _render_html(
        '<div class="mm-section-title" style="font-size:1.15rem; margin-top:0.5rem;">Question-by-Question Review</div>'
    )
    for rec in records:
        ev = rec["evaluation"]
        tier, _ = get_score_tier(ev["score"])
        title = (
            f"Q{rec['question_number']} · {rec.get('topic', category)} "
            f"— {ev['score']}/10 ({ev.get('verdict', '')})"
        )
        with st.expander(title):
            _render_html(
                f"""
<div class="mm-badge-row">
  <span class="mm-badge mm-badge-{tier}">{ev['score']} / 10</span>
  <span class="mm-badge mm-badge-neutral">{sanitize_text(ev.get('verdict', ''))}</span>
</div>
<p style="font-weight:600; color:#0F172A; margin-bottom:0.55rem;">{sanitize_multiline_text(rec['question'])}</p>
<div class="mm-user-answer-card">
  <strong>Your Answer:</strong><br>{sanitize_multiline_text(rec['user_answer'])}
</div>
<p style="font-size:0.9rem; color:#334155;"><strong>Summary:</strong> {sanitize_text(ev.get('short_summary', ''))}</p>
"""
            )
            fc1, fc2, fc3 = st.columns(3, gap="small")
            with fc1:
                render_bullet_card("✅ Correct", ev.get("correct_points", []), "good", "None noted.")
            with fc2:
                render_bullet_card("⚠️ Missing", ev.get("missing_points", []), "warn", "None noted.")
            with fc3:
                render_bullet_card("🚀 Improve", ev.get("improvements", []), "info", "None noted.")
            _render_html(
                f"""
<div class="mm-ideal-card">
  <strong style="color:#3730A3;">💡 Ideal Answer:</strong><br>{sanitize_multiline_text(ev.get('ideal_answer', ''))}
</div>
"""
            )

    # Bottom Actions
    st.write("")
    markdown_content = build_markdown_report(category, difficulty, stats, report, records)
    safe_cat = category.lower().replace(" ", "_").replace("+", "p")
    a1, a2, a3 = st.columns([1.2, 1.2, 1])
    with a1:
        if st.button("🔄 Restart Interview", type="primary", use_container_width=True):
            reset_interview_state(st.session_state, go_to_page="setup", keep_preferences=True)
            st.rerun()
    with a2:
        st.download_button(
            label="📥 Download Report (.md)",
            data=markdown_content,
            file_name=f"mockmate_{safe_cat}_{difficulty.lower()}_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with a3:
        if st.button("🏠 Home", use_container_width=True):
            reset_interview_state(st.session_state, go_to_page="home", keep_preferences=True)
            st.rerun()


# ---------------------------------------------------------------------------
# App Router
# ---------------------------------------------------------------------------

render_navbar()

page = st.session_state.get("page", "home")
if page == "home":
    render_home_page()
elif page == "setup":
    render_setup_page()
elif page == "interview":
    render_interview_page()
elif page == "report":
    render_report_page()
else:
    st.session_state["page"] = "home"
    render_home_page()

_render_html(
    f'<div class="mm-footer">{sanitize_text(APP_NAME)} · Built with Streamlit &amp; Gemini API · '
    "Practice consistently and review your ideal answers.</div>"
)
