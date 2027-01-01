"""Modern CSS design system for MockMate Streamlit UI."""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
    --mm-bg: #F8FAFC;
    --mm-surface: #FFFFFF;
    --mm-surface-subtle: #F1F5F9;
    --mm-border: #E2E8F0;
    --mm-border-strong: #CBD5E1;
    --mm-text: #0F172A;
    --mm-text-muted: #475569;
    --mm-text-subtle: #64748B;
    --mm-primary: #4F46E5;
    --mm-primary-hover: #4338CA;
    --mm-primary-soft: #EEF2FF;
    --mm-accent: #0EA5E9;
    --mm-good: #059669;
    --mm-good-bg: #ECFDF5;
    --mm-good-border: #A7F3D0;
    --mm-mid: #D97706;
    --mm-mid-bg: #FFFBEB;
    --mm-mid-border: #FDE68A;
    --mm-low: #DC2626;
    --mm-low-bg: #FEF2F2;
    --mm-low-border: #FECACA;
    --mm-shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
    --mm-shadow-md: 0 6px 24px rgba(15, 23, 42, 0.06);
    --mm-shadow-lg: 0 12px 36px rgba(79, 70, 229, 0.12);
    --mm-radius: 16px;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: var(--mm-text);
}

.stApp {
    background:
        radial-gradient(circle at 12% 8%, rgba(79, 70, 229, 0.07) 0%, transparent 38%),
        radial-gradient(circle at 88% 12%, rgba(14, 165, 233, 0.06) 0%, transparent 34%),
        var(--mm-bg);
}

/* Hide default Streamlit chrome while keeping navigation clean */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: transparent;
}

/* Main container width & spacing */
.block-container {
    max-width: 1020px;
    padding-top: 1.5rem !important;
    padding-bottom: 3.5rem !important;
}

/* Top Brand Bar */
.mm-navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.75rem 1.15rem;
    margin-bottom: 1.5rem;
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(10px);
    border: 1px solid var(--mm-border);
    border-radius: 14px;
    box-shadow: var(--mm-shadow-sm);
}

.mm-brand {
    display: flex;
    align-items: center;
    gap: 0.65rem;
}

.mm-logo-box {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: linear-gradient(135deg, #4F46E5 0%, #0EA5E9 100%);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 0.95rem;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.28);
}

.mm-brand-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 1.12rem;
    color: var(--mm-text);
    letter-spacing: -0.02em;
    line-height: 1.1;
}

.mm-brand-sub {
    font-size: 0.72rem;
    color: var(--mm-text-subtle);
    font-weight: 500;
}

.mm-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.3rem 0.72rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    border: 1px solid transparent;
}

.mm-status-ok {
    background: var(--mm-good-bg);
    color: var(--mm-good);
    border-color: var(--mm-good-border);
}

.mm-status-warn {
    background: var(--mm-mid-bg);
    color: var(--mm-mid);
    border-color: var(--mm-mid-border);
}

.mm-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: currentColor;
    display: inline-block;
}

/* Hero Section */
.mm-hero {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-radius: 22px;
    padding: 3rem 2.5rem;
    text-align: center;
    box-shadow: var(--mm-shadow-md);
    margin-bottom: 1.75rem;
    position: relative;
    overflow: hidden;
}

.mm-hero::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #4F46E5 0%, #6366F1 50%, #0EA5E9 100%);
}

.mm-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: var(--mm-primary-soft);
    color: var(--mm-primary);
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    padding: 0.38rem 0.9rem;
    border-radius: 999px;
    margin-bottom: 1.1rem;
    border: 1px solid rgba(79, 70, 229, 0.16);
}

.mm-hero-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(2.1rem, 4.5vw, 3.15rem);
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: -0.035em;
    color: var(--mm-text);
    margin: 0 0 0.95rem 0;
}

.mm-gradient-text {
    background: linear-gradient(135deg, #4F46E5 0%, #0EA5E9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.mm-hero-desc {
    font-size: 1.12rem;
    line-height: 1.65;
    color: var(--mm-text-muted);
    max-width: 600px;
    margin: 0 auto 0.25rem auto;
}

.mm-hero-subdesc {
    font-size: 0.95rem;
    color: var(--mm-text-subtle);
    max-width: 560px;
    margin: 0.4rem auto 0 auto;
}

/* Generic Card */
.mm-card {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-radius: var(--mm-radius);
    padding: 1.35rem 1.45rem;
    box-shadow: var(--mm-shadow-sm);
    height: 100%;
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}

.mm-card:hover {
    border-color: var(--mm-border-strong);
    box-shadow: var(--mm-shadow-md);
}

.mm-feature-icon {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: var(--mm-primary-soft);
    color: var(--mm-primary);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.25rem;
    margin-bottom: 0.85rem;
}

.mm-feature-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 700;
    font-size: 1.02rem;
    color: var(--mm-text);
    margin-bottom: 0.35rem;
}

.mm-feature-text {
    font-size: 0.89rem;
    line-height: 1.55;
    color: var(--mm-text-muted);
    margin: 0;
}

/* Category Chip Cloud */
.mm-chip-wrap {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.5rem;
    margin-top: 0.75rem;
}

.mm-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    color: var(--mm-text-muted);
    padding: 0.42rem 0.85rem;
    border-radius: 999px;
    font-size: 0.83rem;
    font-weight: 600;
    box-shadow: var(--mm-shadow-sm);
}

/* Section Headers */
.mm-section-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.35rem;
    font-weight: 800;
    color: var(--mm-text);
    letter-spacing: -0.02em;
    margin: 0 0 0.25rem 0;
}

.mm-section-sub {
    font-size: 0.92rem;
    color: var(--mm-text-subtle);
    margin: 0 0 1.2rem 0;
}

/* Setup Panel Header */
.mm-panel-card {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-radius: 18px;
    padding: 1.5rem 1.6rem;
    box-shadow: var(--mm-shadow-sm);
    margin-bottom: 1rem;
}

/* KPI Stat Cards */
.mm-stat-card {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    box-shadow: var(--mm-shadow-sm);
}

.mm-stat-label {
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--mm-text-subtle);
    margin-bottom: 0.3rem;
}

.mm-stat-value {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.55rem;
    font-weight: 800;
    color: var(--mm-text);
    letter-spacing: -0.02em;
    line-height: 1.15;
}

.mm-stat-meta {
    font-size: 0.78rem;
    color: var(--mm-text-subtle);
    margin-top: 0.2rem;
}

/* Progress Bar */
.mm-progress-wrap {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-radius: 14px;
    padding: 0.9rem 1.15rem;
    margin-bottom: 1rem;
    box-shadow: var(--mm-shadow-sm);
}

.mm-progress-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.83rem;
    font-weight: 600;
    color: var(--mm-text-muted);
    margin-bottom: 0.5rem;
}

.mm-progress-track {
    width: 100%;
    height: 9px;
    background: var(--mm-surface-subtle);
    border-radius: 999px;
    overflow: hidden;
}

.mm-progress-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #4F46E5 0%, #0EA5E9 100%);
    transition: width 0.35s ease;
}

/* Badges */
.mm-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    padding: 0.26rem 0.68rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.01em;
}

.mm-badge-primary {
    background: var(--mm-primary-soft);
    color: var(--mm-primary);
}

.mm-badge-neutral {
    background: var(--mm-surface-subtle);
    color: var(--mm-text-muted);
}

.mm-badge-good {
    background: var(--mm-good-bg);
    color: var(--mm-good);
    border: 1px solid var(--mm-good-border);
}

.mm-badge-mid {
    background: var(--mm-mid-bg);
    color: var(--mm-mid);
    border: 1px solid var(--mm-mid-border);
}

.mm-badge-low {
    background: var(--mm-low-bg);
    color: var(--mm-low);
    border: 1px solid var(--mm-low-border);
}

/* Question Card */
.mm-question-card {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-left: 5px solid var(--mm-primary);
    border-radius: 16px;
    padding: 1.55rem 1.7rem;
    box-shadow: var(--mm-shadow-md);
    margin: 0.75rem 0 1.2rem 0;
}

.mm-badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-bottom: 0.9rem;
}

.mm-question-text {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.28rem;
    font-weight: 700;
    line-height: 1.48;
    color: var(--mm-text);
    margin: 0;
}

/* Hint box */
.mm-hint-box {
    background: #F0F9FF;
    border: 1px solid #BAE6FD;
    color: #0369A1;
    border-radius: 12px;
    padding: 0.75rem 1rem;
    font-size: 0.89rem;
    margin-top: 0.65rem;
}

/* Evaluation Header */
.mm-eval-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 1rem;
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-radius: 16px;
    padding: 1.2rem 1.45rem;
    margin-bottom: 1rem;
    box-shadow: var(--mm-shadow-sm);
}

.mm-score-circle {
    min-width: 78px;
    height: 78px;
    border-radius: 18px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    line-height: 1;
}

.mm-score-good {
    background: var(--mm-good-bg);
    color: var(--mm-good);
    border: 1px solid var(--mm-good-border);
}

.mm-score-mid {
    background: var(--mm-mid-bg);
    color: var(--mm-mid);
    border: 1px solid var(--mm-mid-border);
}

.mm-score-low {
    background: var(--mm-low-bg);
    color: var(--mm-low);
    border: 1px solid var(--mm-low-border);
}

.mm-score-num {
    font-size: 1.75rem;
}

.mm-score-denom {
    font-size: 0.72rem;
    font-weight: 600;
    opacity: 0.85;
    margin-top: 2px;
}

/* Feedback Columns */
.mm-feedback-box {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border);
    border-radius: 14px;
    padding: 1.1rem 1.2rem;
    height: 100%;
    box-shadow: var(--mm-shadow-sm);
}

.mm-feedback-box.good { border-top: 3px solid var(--mm-good); }
.mm-feedback-box.warn { border-top: 3px solid var(--mm-mid); }
.mm-feedback-box.info { border-top: 3px solid var(--mm-primary); }
.mm-feedback-box.low  { border-top: 3px solid var(--mm-low); }

.mm-fb-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.92rem;
    font-weight: 700;
    color: var(--mm-text);
    margin: 0 0 0.65rem 0;
}

.mm-fb-list {
    margin: 0;
    padding-left: 1.15rem;
    color: var(--mm-text-muted);
    font-size: 0.88rem;
    line-height: 1.55;
}

.mm-fb-list li {
    margin-bottom: 0.35rem;
}

.mm-ideal-card {
    background: linear-gradient(180deg, #F8FAFF 0%, #FFFFFF 100%);
    border: 1px solid #C7D2FE;
    border-radius: 14px;
    padding: 1.2rem 1.35rem;
    margin-top: 0.85rem;
    color: var(--mm-text-muted);
    font-size: 0.92rem;
    line-height: 1.65;
}

.mm-user-answer-card {
    background: var(--mm-surface-subtle);
    border: 1px solid var(--mm-border);
    border-radius: 12px;
    padding: 0.95rem 1.15rem;
    color: var(--mm-text-muted);
    font-size: 0.91rem;
    line-height: 1.6;
    margin-bottom: 0.9rem;
}

/* Report Hero */
.mm-report-hero {
    background: linear-gradient(135deg, #1E1B4B 0%, #312E81 55%, #0C4A6E 100%);
    color: #FFFFFF;
    border-radius: 20px;
    padding: 2rem 2rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--mm-shadow-lg);
}

.mm-report-hero h2 {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.85rem;
    font-weight: 800;
    margin: 0.35rem 0 0.4rem 0;
    color: #FFFFFF;
    letter-spacing: -0.025em;
}

.mm-report-hero p {
    color: rgba(255, 255, 255, 0.84);
    font-size: 0.96rem;
    margin: 0;
    line-height: 1.55;
}

.mm-readiness-pill {
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    color: #FFFFFF;
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
}

/* Streamlit Buttons */
.stButton > button {
    border-radius: 11px !important;
    font-weight: 600 !important;
    padding: 0.56rem 1.2rem !important;
    border: 1px solid var(--mm-border-strong) !important;
    transition: all 0.15s ease !important;
    font-family: 'Inter', sans-serif !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.28) !important;
}

.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #4338CA 0%, #3730A3 100%) !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.34) !important;
}

.stDownloadButton > button {
    border-radius: 11px !important;
    font-weight: 600 !important;
}

/* Text Area & Selectbox Polish */
.stTextArea textarea {
    border-radius: 12px !important;
    border: 1.5px solid var(--mm-border-strong) !important;
    background: var(--mm-surface) !important;
    font-size: 0.96rem !important;
    line-height: 1.6 !important;
    padding: 0.85rem 1rem !important;
}

.stTextArea textarea:focus {
    border-color: var(--mm-primary) !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.14) !important;
}

/* Expander styling */
div[data-testid="stExpander"] {
    background: var(--mm-surface);
    border: 1px solid var(--mm-border) !important;
    border-radius: 12px !important;
    box-shadow: var(--mm-shadow-sm);
    margin-bottom: 0.6rem;
}

/* Footer */
.mm-footer {
    text-align: center;
    color: var(--mm-text-subtle);
    font-size: 0.8rem;
    margin-top: 2.5rem;
    padding-top: 1rem;
    border-top: 1px solid var(--mm-border);
}

@media (max-width: 768px) {
    .mm-hero {
        padding: 2rem 1.25rem;
    }
    .mm-question-card {
        padding: 1.2rem 1.15rem;
    }
    .mm-navbar {
        flex-direction: column;
        align-items: flex-start;
        gap: 0.5rem;
    }
}
</style>
"""
