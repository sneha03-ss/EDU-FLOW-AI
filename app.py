import streamlit as st
import time
from datetime import datetime

from database import init_db, save_lead, get_all_leads, get_lead_count
from ai_handler import get_ai_response
from intent import detect_intent, should_trigger_lead_capture
from auth import init_users_db, signup_user, login_user
from email_service import send_signup_email, send_login_email

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="EduFlow AI – Admission Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── Initialize DB ────────────────────────────────────────────────────────────
init_db()
init_users_db()

# ─── Premium CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,300&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #050A18 !important;
    font-family: 'DM Sans', sans-serif;
    color: #E2E8F0;
}

[data-testid="stAppViewContainer"] {
    background: radial-gradient(ellipse at 20% 20%, #0F2044 0%, #050A18 50%),
                radial-gradient(ellipse at 80% 80%, #1A0533 0%, transparent 60%) !important;
    background-blend-mode: screen !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header, [data-testid="stToolbar"],
[data-testid="stDecoration"] { display: none !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(10, 15, 35, 0.95) !important;
    border-right: 1px solid rgba(99, 102, 241, 0.2) !important;
}
[data-testid="stSidebarContent"] { padding: 1.5rem 1rem; }

/* ── Main container ── */
.block-container {
    max-width: 900px !important;
    padding: 0 1.5rem 2rem !important;
    margin: 0 auto !important;
}

/* ── Header Banner ── */
.hero-header {
    text-align: center;
    padding: 2.5rem 2rem 1.5rem;
    background: linear-gradient(135deg, rgba(99,102,241,0.12) 0%, rgba(168,85,247,0.08) 100%);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 20px;
    margin-bottom: 1.5rem;
    backdrop-filter: blur(20px);
    position: relative;
    overflow: hidden;
}
.hero-header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: conic-gradient(from 0deg at 50% 50%, transparent 0deg, rgba(99,102,241,0.04) 60deg, transparent 120deg);
    animation: spin 20s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #818CF8 0%, #C084FC 50%, #38BDF8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
    position: relative;
    z-index: 1;
}
.hero-subtitle {
    font-size: 1rem;
    color: rgba(148,163,184,0.9);
    margin-top: 0.5rem;
    font-weight: 300;
    letter-spacing: 0.02em;
    position: relative;
    z-index: 1;
}
.hero-badge {
    display: inline-block;
    background: rgba(99,102,241,0.2);
    border: 1px solid rgba(99,102,241,0.4);
    color: #A5B4FC;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 0.3rem 0.9rem;
    border-radius: 50px;
    margin-bottom: 0.8rem;
    position: relative;
    z-index: 1;
}

/* ── Stats bar ── */
.stats-bar {
    display: flex;
    justify-content: center;
    gap: 2rem;
    margin-top: 1.2rem;
    position: relative;
    z-index: 1;
}
.stat-item {
    text-align: center;
}
.stat-num {
    font-family: 'Syne', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: #818CF8;
}
.stat-label {
    font-size: 0.7rem;
    color: rgba(148,163,184,0.7);
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* ── Chat Container ── */
.chat-container {
    background: rgba(10, 15, 35, 0.6);
    border: 1px solid rgba(99,102,241,0.18);
    border-radius: 16px;
    padding: 1.5rem;
    min-height: 400px;
    max-height: 520px;
    overflow-y: auto;
    margin-bottom: 1rem;
    backdrop-filter: blur(10px);
    scroll-behavior: smooth;
}

.chat-container::-webkit-scrollbar { width: 4px; }
.chat-container::-webkit-scrollbar-track { background: transparent; }
.chat-container::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.3); border-radius: 2px; }

/* ── Message Bubbles ── */
.msg-row {
    display: flex;
    margin-bottom: 1rem;
    animation: fadeSlideIn 0.3s ease-out;
}
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

.msg-row.user { justify-content: flex-end; }
.msg-row.assistant { justify-content: flex-start; }

.bubble {
    max-width: 70%;
    min-width: 60px;      /* ADD THIS */
    padding: 0.75rem 1.1rem;
    border-radius: 18px;
    word-break: break-word;  /* ADD THIS */
            display: inline-block;
                     
}

.bubble.user {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    color: #fff;
    border-bottom-right-radius: 4px;
    box-shadow: 0 4px 20px rgba(99,102,241,0.3);
}
.bubble.assistant {
    background: rgba(30, 38, 68, 0.85);
    color: #E2E8F0;
    border: 1px solid rgba(99,102,241,0.2);
    border-bottom-left-radius: 4px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}

.avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.avatar.ai {
    background: linear-gradient(135deg, #4F46E5, #7C3AED);
    margin-right: 0.6rem;
    box-shadow: 0 2px 10px rgba(99,102,241,0.4);
}
.avatar.user-av {
    background: linear-gradient(135deg, #0EA5E9, #6366F1);
    margin-left: 0.6rem;
    box-shadow: 0 2px 10px rgba(14,165,233,0.4);
}

.msg-meta {
    font-size: 0.68rem;
    color: rgba(148,163,184,0.5);
    margin-top: 0.3rem;
    text-align: right;
}
.msg-meta.ai-meta { text-align: left; }

/* ── Typing Indicator ── */
.typing-indicator {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 0;
    color: rgba(148,163,184,0.6);
    font-size: 0.85rem;
    font-style: italic;
}
.typing-dots {
    display: flex;
    gap: 3px;
}
.typing-dots span {
    width: 6px;
    height: 6px;
    background: #818CF8;
    border-radius: 50%;
    animation: typingBounce 1.2s infinite;
}
.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typingBounce {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
    30% { transform: translateY(-6px); opacity: 1; }
}

/* ── Quick Buttons ── */
.quick-btns {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 1rem;
}

/* ── Input area ── */
.stTextInput > div > div > input {
    background: rgba(20, 27, 55, 0.8) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 12px !important;
    color: #E2E8F0 !important;
    padding: 0.75rem 1rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(99,102,241,0.7) !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
    outline: none !important;
}
.stTextInput > div > div > input::placeholder {
    color: rgba(148,163,184,0.5) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
    padding: 0.55rem 1.2rem !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 15px rgba(99,102,241,0.3) !important;
    height: 52px !important;
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(99,102,241,0.45) !important;
}

/* ── Lead Form ── */
.lead-form-container {
    background: rgba(20, 27, 55, 0.75);
    border: 1px solid rgba(168,85,247,0.3);
    border-radius: 16px;
    padding: 1.5rem;
    margin: 1rem 0;
    backdrop-filter: blur(10px);
    animation: fadeSlideIn 0.4s ease-out;
}
.lead-form-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #C084FC;
    margin-bottom: 0.3rem;
}
.lead-form-subtitle {
    font-size: 0.82rem;
    color: rgba(148,163,184,0.7);
    margin-bottom: 1.2rem;
}

/* ── Admin Panel ── */
.admin-header {
    font-family: 'Syne', sans-serif;
    font-size: 1.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #818CF8, #C084FC);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 1rem;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow: hidden !important;
}

/* ── Success/Info messages ── */
.stSuccess, .stInfo, .stWarning, .stError {
    border-radius: 10px !important;
}

/* ── Divider ── */
hr { border-color: rgba(99,102,241,0.15) !important; }

/* ── Section labels ── */
.section-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: rgba(148,163,184,0.5);
    margin-bottom: 0.5rem;
}

.welcome-msg {
    text-align: center;
    padding: 2rem 1rem;
    color: rgba(148,163,184,0.4);
    font-size: 0.9rem;
}
.welcome-emoji { font-size: 2.5rem; margin-bottom: 0.5rem; }

/* ═══════════════════════════════════════════════════════════
   ── NEW: Auth Page ──
   ═══════════════════════════════════════════════════════════ */

/* Full-page auth background */
.auth-page-wrap {
    min-height: 88vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 2rem 1rem;
}

/* Glow orbs behind card */
.auth-orb-1 {
    position: fixed; top: 10%; left: 15%;
    width: 340px; height: 340px;
    background: radial-gradient(circle, rgba(99,102,241,0.18) 0%, transparent 70%);
    border-radius: 50%; pointer-events: none; z-index: 0;
    animation: orbFloat 8s ease-in-out infinite;
}
.auth-orb-2 {
    position: fixed; bottom: 12%; right: 12%;
    width: 280px; height: 280px;
    background: radial-gradient(circle, rgba(168,85,247,0.14) 0%, transparent 70%);
    border-radius: 50%; pointer-events: none; z-index: 0;
    animation: orbFloat 10s ease-in-out infinite reverse;
}
@keyframes orbFloat {
    0%,100% { transform: translateY(0px) scale(1); }
    50%      { transform: translateY(-20px) scale(1.05); }
}

/* Card */
.auth-card {
    position: relative; z-index: 1;
    width: 100%; max-width: 420px;
    background: rgba(8, 13, 32, 0.82);
    border: 1px solid rgba(99,102,241,0.3);
    border-radius: 24px;
    padding: 2rem 2rem 1.6rem;
    backdrop-filter: blur(28px);
    box-shadow: 0 24px 80px rgba(0,0,0,0.55), 0 0 0 1px rgba(255,255,255,0.03);
    animation: cardIn 0.45s cubic-bezier(.22,.68,0,1.2);
    margin: 0 auto;
}
@keyframes cardIn {
    from { opacity: 0; transform: translateY(28px) scale(0.97); }
    to   { opacity: 1; transform: translateY(0)    scale(1);    }
}

/* Logo block */
.auth-logo-wrap { text-align: center; margin-bottom: 1.2rem; }
.auth-logo-icon-ring {
    display: inline-flex; align-items: center; justify-content: center;
    width: 58px; height: 58px; border-radius: 50%;
    background: linear-gradient(135deg, rgba(79,70,229,0.35), rgba(124,58,237,0.35));
    border: 1.5px solid rgba(99,102,241,0.45);
    font-size: 1.7rem;
    box-shadow: 0 0 28px rgba(99,102,241,0.3);
    margin-bottom: 0.7rem;
}
.auth-logo-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.7rem; font-weight: 800;
    background: linear-gradient(135deg, #818CF8 0%, #C084FC 55%, #38BDF8 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    display: inline-block; margin-bottom: 0.2rem;
    white-space: nowrap;
    width: 100%;
}
.auth-logo-sub {
    font-size: 0.82rem; color: rgba(148,163,184,0.55);
    letter-spacing: 0.04em;
}

/* Divider with label */
.auth-divider {
    display: flex; align-items: center; gap: 0.7rem;
    margin: 1.4rem 0 1.2rem;
}
.auth-divider span {
    flex: 1; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99,102,241,0.25), transparent);
}
.auth-divider-label {
    font-size: 0.72rem; color: rgba(148,163,184,0.4);
    text-transform: uppercase; letter-spacing: 0.1em; white-space: nowrap;
}

/* Tab bar override for auth only */
.auth-tabs .stTabs [data-baseweb="tab-list"] {
    background: rgba(15,20,48,0.7) !important;
    border-radius: 12px !important;
    padding: 5px !important;
    gap: 4px !important;
    border: 1px solid rgba(99,102,241,0.18) !important;
    margin-bottom: 0.6rem;
}
.auth-tabs .stTabs [data-baseweb="tab"] {
    border-radius: 9px !important;
    color: rgba(148,163,184,0.65) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
    padding: 0.45rem 1.2rem !important;
    transition: all 0.2s !important;
}
.auth-tabs .stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #4F46E5, #7C3AED) !important;
    color: #fff !important;
    box-shadow: 0 3px 12px rgba(99,102,241,0.35) !important;
}
.auth-tabs .stTabs [data-baseweb="tab-panel"] { padding-top: 1rem !important; }

/* Input label style on auth page */
.auth-card .stTextInput label {
    color: rgba(148,163,184,0.75) !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.03em !important;
    margin-bottom: 4px !important;
}
/* Hide "Press Enter to submit form" helper text */
[data-testid="InputInstructions"],
.stTextInput [data-testid="InputInstructions"],
small.st-emotion-cache-eczf3k,
div[class*="InputInstructions"],
.stTextInput > div > div > small {
    display: none !important;
    visibility: hidden !important;
}


/* ── Fixed Left Side Panel ── */
#eduflow-side-panel {
    position: fixed;
    top: 12px;
    left: 12px;
    bottom: 12px;
    width: 255px;
    z-index: 8000;
    background: linear-gradient(160deg, rgba(8,13,32,0.97) 0%, rgba(15,10,40,0.97) 100%);
    border: 1px solid rgba(99,102,241,0.28);
    border-radius: 20px;
    padding: 1.2rem 1.1rem 1.1rem;
    backdrop-filter: blur(24px);
    box-shadow: 0 20px 60px rgba(0,0,0,0.55), 0 0 0 1px rgba(255,255,255,0.03);
    font-family: 'DM Sans', sans-serif;
    display: flex;
    flex-direction: column;
    gap: 0;
    overflow-y: auto;
    overflow-x: hidden;
}
#eduflow-side-panel::-webkit-scrollbar { width: 3px; }
#eduflow-side-panel::-webkit-scrollbar-track { background: transparent; }
#eduflow-side-panel::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.3); border-radius: 2px; }
#eduflow-side-panel::before {
    content: '';
    position: absolute;
    top: 0; left: 10%; right: 10%;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(129,140,248,0.7), transparent);
    border-radius: 1px;
}
.sp-logo-row {
    display: flex; align-items: center; gap: 0.6rem; margin-bottom: 1rem;
}
.sp-logo-icon {
    width: 36px; height: 36px; border-radius: 10px;
    background: linear-gradient(135deg, #4F46E5, #7C3AED);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.1rem; flex-shrink: 0;
    box-shadow: 0 4px 14px rgba(99,102,241,0.45);
}
.sp-logo-text {
    font-family: 'Syne', sans-serif; font-size: 1rem; font-weight: 800;
    background: linear-gradient(135deg, #818CF8 0%, #C084FC 60%, #38BDF8 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; line-height: 1.2;
}
.sp-logo-sub {
    font-size: 0.62rem; color: rgba(148,163,184,0.45);
    letter-spacing: 0.04em; line-height: 1;
}
.sp-section-title {
    font-family: 'Syne', sans-serif; font-size: 0.63rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.14em;
    color: rgba(148,163,184,0.4); margin-bottom: 0.5rem;
}
.sp-about-desc {
    font-size: 0.78rem; color: rgba(148,163,184,0.65); line-height: 1.65;
}
.sp-about-tags {
    display: flex; flex-wrap: wrap; gap: 0.3rem; margin-top: 0.65rem;
}
.sp-tag {
    font-size: 0.65rem; font-weight: 600; color: #A5B4FC;
    background: rgba(99,102,241,0.13); border: 1px solid rgba(99,102,241,0.25);
    border-radius: 50px; padding: 0.18rem 0.55rem; letter-spacing: 0.03em;
}
.sp-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(99,102,241,0.2), transparent);
    margin: 1rem 0;
}
.sp-profile-wrap {
    display: flex; align-items: center; gap: 0.6rem;
    background: rgba(99,102,241,0.07); border: 1px solid rgba(99,102,241,0.17);
    border-radius: 12px; padding: 0.65rem 0.8rem; margin-bottom: 0.9rem;
}
.sp-avatar {
    width: 32px; height: 32px; border-radius: 50%;
    background: linear-gradient(135deg, #4F46E5, #7C3AED);
    display: flex; align-items: center; justify-content: center;
    font-size: 0.9rem; flex-shrink: 0;
    box-shadow: 0 2px 8px rgba(99,102,241,0.4);
}
.sp-profile-info { flex: 1; min-width: 0; }
.sp-profile-label {
    font-size: 0.62rem; color: rgba(148,163,184,0.4);
    text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 1px;
}
.sp-profile-email {
    font-size: 0.76rem; color: #A5B4FC; font-weight: 500;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.sp-logout-btn {
    display: flex; align-items: center; justify-content: center; gap: 0.5rem;
    width: 100%; padding: 0.55rem 1rem;
    background: rgba(239,68,68,0.08); border: 1px solid rgba(239,68,68,0.28);
    border-radius: 12px; color: rgba(248,113,113,0.85) !important;
    font-size: 0.83rem; font-family: 'DM Sans', sans-serif; font-weight: 500;
    cursor: pointer; text-decoration: none !important;
    transition: background 0.18s, border-color 0.18s, color 0.18s;
    box-sizing: border-box;
}
.sp-logout-btn:hover {
    background: rgba(239,68,68,0.16); border-color: rgba(239,68,68,0.5);
    color: #FCA5A5 !important;
}
/* Quick links */
.sp-links {
    display: flex; flex-direction: column; gap: 0.3rem;
}
.sp-link-item {
    font-size: 0.76rem;
    color: rgba(148,163,184,0.7);
    padding: 0.4rem 0.6rem;
    border-radius: 8px;
    background: rgba(99,102,241,0.05);
    border: 1px solid rgba(99,102,241,0.1);
    cursor: default;
    transition: background 0.15s, color 0.15s;
}
.sp-link-item:hover {
    background: rgba(99,102,241,0.12);
    color: #C4B5FD;
}
/* Contact rows */
.sp-contact {
    display: flex; flex-direction: column; gap: 0.3rem;
}
.sp-contact-row {
    font-size: 0.73rem;
    color: rgba(148,163,184,0.6);
    padding: 0.15rem 0;
    line-height: 1.5;
}
/* Push main content right so it does not hide behind the left panel */
.block-container {
    margin-left: 290px !important;
    margin-right: 24px !important;
    max-width: 820px !important;
    padding-left: 0.5rem !important;
    padding-right: 1rem !important;
}
/* Extra-specificity override to beat Streamlit runtime injection */
html body div[data-testid="stAppViewContainer"] div[data-testid="stMain"] .block-container,
html body .main .block-container {
    margin-left: 290px !important;
    margin-right: 24px !important;
    margin-top: 0 !important;
    max-width: 820px !important;
}

</style>
""", unsafe_allow_html=True)


# ─── Session State Init ────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "messages": [],
        "lead_capture_stage": None,  # None | "name" | "phone" | "course" | "done"
        "lead_data": {},
        "show_admin": False,
        "quick_input": None,
        "initialized": False,
        # ── Auth ──
        "logged_in": False,
        "user_email": "",
        # ── Profile dropdown ──
        "profile_open": False,
        "show_about": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()
# ── Handle logout from dropdown ──
query_params = st.query_params

if "logout" in query_params:
    st.session_state.logged_in = False
    st.session_state.user_email = ""
    st.session_state.initialized = False
    st.session_state.messages = []
    st.session_state.profile_open = False

    st.query_params.clear()
    st.rerun()


# ─── Authentication UI (shown ONLY when not logged in) ────────────────────────
if not st.session_state.logged_in:

    st.markdown(f"""
    <style>
    /* Hide ALL streamlit chrome on auth page */
    #MainMenu, footer, header, [data-testid="stToolbar"],
    [data-testid="stSidebar"], [data-testid="stDecoration"] {{ display: none !important; }}
    /* Kill scroll and padding on auth page */
    html, body {{ overflow: hidden !important; }}
    [data-testid="stAppViewContainer"] {{
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        min-height: 100vh !important;
        padding: 0 !important;
    }}
    [data-testid="stMain"], section.main {{
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        padding: 0 !important;
    }}
    .block-container {{
        padding: 0 !important;
        margin: 0 auto !important;
        max-width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        min-height: 100vh !important;
    }}
    /* Hide Streamlit's column wrappers visually — use the auth-outer for sizing */
    [data-testid="stHorizontalBlock"] {{
        gap: 0 !important;
        width: 100% !important;
        justify-content: center !important;
    }}
    </style>

    <!-- Glow orbs -->
    <div class="auth-orb-1"></div>
    <div class="auth-orb-2"></div>
    """, unsafe_allow_html=True)

    # Use a single narrow column centered
    _, auth_col, _ = st.columns([1, 1.4, 1])
    with auth_col:

        # Card header (logo)
        st.markdown("""
        <div class="auth-card">
          <div class="auth-logo-wrap">
            <div class="auth-logo-icon-ring">🎓</div>
            <span class="auth-logo-title">EduFlow&nbsp;AI</span>
            <span class="auth-logo-sub">Intelligent Admission Assistant</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Tabs inside a styled wrapper
        st.markdown('<div class="auth-tabs">', unsafe_allow_html=True)
        tab_login, tab_signup = st.tabs(["🔐  Login", "✨  Sign Up"])
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Login Tab ──────────────────────────────────────────────
        with tab_login:
            with st.form("login_form", clear_on_submit=False):
                login_email = st.text_input(
                    "Email address",
                    placeholder="you@example.com",
                    key="li_email"
                )
                login_pass = st.text_input(
                    "Password",
                    type="password",
                    placeholder="••••••••",
                    key="li_pass"
                )
                st.markdown("<div style='height:0.3rem'></div>", unsafe_allow_html=True)
                login_btn = st.form_submit_button("Login  →", use_container_width=True)

            if login_btn:
                if not login_email or not login_pass:
                    st.error("Please fill in all fields.")
                else:
                    ok, msg = login_user(login_email, login_pass)
                    if ok:
                        st.session_state.logged_in  = True
                        st.session_state.user_email = login_email.strip().lower()
                        try:
                            send_login_email(st.session_state.user_email)
                        except Exception:
                            pass
                        st.rerun()
                    else:
                        st.error(msg)

        # ── Signup Tab ─────────────────────────────────────────────
        with tab_signup:
            with st.form("signup_form", clear_on_submit=False):
                su_email  = st.text_input(
                    "Email address",
                    placeholder="you@example.com",
                    key="su_email"
                )
                su_pass  = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Min. 6 characters",
                    key="su_pass"
                )
                su_pass2 = st.text_input(
                    "Confirm password",
                    type="password",
                    placeholder="Re-enter password",
                    key="su_pass2"
                )
                st.markdown("<div style='height:0.3rem'></div>", unsafe_allow_html=True)
                su_btn = st.form_submit_button("Create Account  →", use_container_width=True)

            if su_btn:
                if not su_email or not su_pass or not su_pass2:
                    st.error("Please fill in all fields.")
                elif su_pass != su_pass2:
                    st.error("Passwords do not match.")
                else:
                    ok, msg = signup_user(su_email, su_pass)
                    if ok:
                        st.success(msg + " Please switch to Login.")
                        try:
                            send_signup_email(su_email.strip().lower())
                        except Exception:
                            pass
                    else:
                        st.error(msg)

        # Footer note
        st.markdown("""
        <div style="text-align:center;margin-top:1.2rem;
                    color:rgba(148,163,184,0.3);font-size:0.72rem;letter-spacing:0.03em;">
            EduFlow AI &nbsp;·&nbsp; Powered by OpenRouter
        </div>
        """, unsafe_allow_html=True)

    st.stop()   # ← gate: nothing below executes until logged in
# ──────────────────────────────────────────────────────────────────────────────


# ─── Fixed Left Side Panel (shown only when logged in) ───────────────────────
_panel_email = st.session_state.get("user_email", "")
st.markdown(
    '<div id="eduflow-side-panel">'

    # ── Logo ──
    '<div class="sp-logo-row">'
    '<div class="sp-logo-icon">🎓</div>'
    '<div><div class="sp-logo-text">EduFlow AI</div>'
    '<div class="sp-logo-sub">Admission Assistant</div></div>'
    '</div>'

    # ── About ──
    '<div class="sp-section-title">✦ About</div>'
    '<div class="sp-about-desc">'
    'An intelligent AI counselor that answers all your questions about courses, '
    'careers, fees, and admissions — instantly, 24/7.'
    '</div>'
    '<div class="sp-about-tags">'
    '<span class="sp-tag">🎓 Courses</span>'
    '<span class="sp-tag">💼 Career</span>'
    '<span class="sp-tag">💰 Fees</span>'
    '<span class="sp-tag">📋 Enroll</span>'
    '</div>'

    # ── Quick Links ──
    '<div class="sp-divider"></div>'
    '<div class="sp-section-title">⚡ Quick Actions</div>'
    '<div class="sp-links">'
    '<div class="sp-link-item">💬 Ask about a course</div>'
    '<div class="sp-link-item">📅 Check batch schedule</div>'
    '<div class="sp-link-item">🎁 Scholarship details</div>'
    '<div class="sp-link-item">📞 Talk to a counselor</div>'
    '</div>'

    # ── Contact ──
    '<div class="sp-divider"></div>'
    '<div class="sp-section-title">📬 Contact Us</div>'
    '<div class="sp-contact">'
    '<div class="sp-contact-row">📧 hello@eduflow.ai</div>'
    '<div class="sp-contact-row">📞 +91 98765 43210</div>'
    '<div class="sp-contact-row">🕐 Mon–Sat, 9am–6pm</div>'
    '</div>'

    # ── Profile ──
    '<div class="sp-divider"></div>'
    '<div class="sp-section-title">👤 Your Profile</div>'
    '<div class="sp-profile-wrap">'
    '<div class="sp-avatar">👤</div>'
    '<div class="sp-profile-info">'
    '<div class="sp-profile-label">Signed in as</div>'
    f'<div class="sp-profile-email">{_panel_email}</div>'
    '</div></div>'

    # ── Logout ──
    '<a class="sp-logout-btn" href="?logout=true">🚪 Sign Out</a>'

    '</div>',
    unsafe_allow_html=True
)

# ── JS: force main content margin so panel never overlaps ──
st.markdown("""
<script>
(function applyPanelOffset() {
    function nudge() {
        var el = document.querySelector('.block-container');
        if (el) {
            el.style.setProperty('margin-left', '290px', 'important');
            el.style.setProperty('max-width', '820px', 'important');
        }
    }
    nudge();
    setTimeout(nudge, 200);
    setTimeout(nudge, 600);
    new MutationObserver(nudge).observe(document.body, {childList:true, subtree:true});
})();
</script>
""", unsafe_allow_html=True)
# ─────────────────────────────────────────────────────────────────────────────


# ──────────────────────────────────────────────────────────────────────────────


# ─── Helper Functions ─────────────────────────────────────────────────────────
def add_message(role: str, content: str):
    ts = datetime.now().strftime("%I:%M %p")
    st.session_state.messages.append({
        "role": role,
        "content": content,
        "timestamp": ts
    })

def render_chat():
    """Render all chat messages as bubbles."""
    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome-msg">
            <div class="welcome-emoji">🎓</div>
            <div>Start a conversation — ask about courses, careers, or anything!</div>
        </div>
        """, unsafe_allow_html=True)
        return
    
      # 🔥 CHAT CONTAINER START
   
    

    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        ts = msg.get("timestamp", "")
        row_class = "user" if role == "user" else "assistant"

        if role == "user":
            st.markdown(f"""
            <div class="msg-row user">
                <div>
                    <div class="bubble user">{content}</div>
                    <div class="msg-meta">{ts}</div>
                </div>
                <div class="avatar user-av">👤</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="msg-row assistant">
                <div class="avatar ai">🎓</div>
                <div>
                    <div class="bubble assistant">{content}</div>
                    <div class="msg-meta ai-meta">{ts}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    

def handle_lead_capture(user_input: str) -> tuple[bool, str]:
    """
    Handle the multi-step lead capture flow.
    Returns (is_in_lead_flow, response_message).
    """
    stage = st.session_state.lead_capture_stage

    if stage == "name":
        name = user_input.strip()
        if len(name) < 2:
            return True, "I didn't quite catch that — could you share your full name? 😊"
        st.session_state.lead_data["name"] = name
        st.session_state.lead_capture_stage = "phone"
        return True, f"Great to meet you, **{name}**! 🤝 Could I get your phone number so our counselor can reach you?"

    elif stage == "phone":
        phone = user_input.strip().replace(" ", "").replace("-", "")
        if not (phone.isdigit() and 7 <= len(phone) <= 15):
            return True, "That doesn't look like a valid phone number. Could you share it again? (e.g., 9876543210)"
        st.session_state.lead_data["phone"] = phone
        st.session_state.lead_capture_stage = "course"
        return True, "Perfect! 📱 Which course are you most interested in? (e.g., AI & ML, Data Science, Web Development, Digital Marketing, MBA, Python, Cloud, UI/UX)"

    elif stage == "course":
        course = user_input.strip()
        if len(course) < 2:
            return True, "Please let me know which course interests you!"
        st.session_state.lead_data["course"] = course

        # Save to DB
        name = st.session_state.lead_data.get("name", "")
        phone = st.session_state.lead_data.get("phone", "")
        save_lead(name, phone, course)

        st.session_state.lead_capture_stage = "done"
        st.session_state.lead_data = {}

        return True, (
            f"🎉 Wonderful! Your details have been saved.\n\n"
            f"**Name:** {name}\n**Phone:** {phone}\n**Course:** {course}\n\n"
            f"Our admissions counselor will contact you within **24 hours**! "
            f"In the meantime, feel free to ask me anything about the course or career options. 😊"
        )

    elif stage == "done":
        st.session_state.lead_capture_stage = None
        return False, ""

    return False, ""

def trigger_lead_capture():
    """Start the lead capture flow."""
    st.session_state.lead_capture_stage = "name"
    add_message("assistant", "I'd love to connect you with our admissions team! 📋 Let's get your details — What's your **full name**?")

def process_user_message(user_input: str):
    """Process user input and generate AI response."""
    if not user_input.strip():
        return

    add_message("user", user_input)
    # ✅ If user confirms, start lead capture
    if user_input.strip().lower() in ["yes", "yeah", "y", "connect me"]:
     trigger_lead_capture()
     return

    # Check if in lead capture flow
    stage = st.session_state.lead_capture_stage
    if stage and stage != "done":
        in_flow, response = handle_lead_capture(user_input)
        if in_flow:
            add_message("assistant", response)
            return

    # Reset done stage
    if stage == "done":
        st.session_state.lead_capture_stage = None

    # Detect intent
    intent = detect_intent(user_input)

    # Check if should trigger lead capture
   # Check if should suggest lead capture (ASK FIRST, don't trigger)
    if should_trigger_lead_capture(intent, user_input, st.session_state.messages):
     ai_response = get_ai_response(
        [m for m in st.session_state.messages if m["role"] != "system"],
        user_input
     )
     add_message("assistant", ai_response)

     add_message (
         "assistant",
         "Would you like me to connect you with our admissions team? 😊 I can help you with enrollment and next steps."
          
     )
     return 
     

    # Regular AI response
    ai_response = get_ai_response(
        [m for m in st.session_state.messages[:-1]],  # exclude last user msg (already added)
        user_input
    )
    add_message("assistant", ai_response)

   


# ─── Welcome Message ──────────────────────────────────────────────────────────
if not st.session_state.initialized:
    add_message("assistant",
        "👋 Welcome to **EduFlow AI**! I'm your personal educational counselor.\n\n"
        "I can help you with:\n"
        "🎓 **Course information** — AI, Data Science, Web Dev, MBA & more\n"
        "💼 **Career guidance** — Job prospects, salary trends, skill paths\n"
        "💰 **Fees & scholarships** — Transparent pricing & financial options\n"
        "📋 **Admissions** — Step-by-step enrollment guidance\n\n"
        "What would you like to explore today?"
    )
    st.session_state.initialized = True


# ─── UI Layout ────────────────────────────────────────────────────────────────
# Header
st.markdown("""
<div class="hero-header">
    <div class="hero-badge">✦ AI-Powered Counselor</div>
    <div class="hero-title">AI Admission Assistant</div>
    <div class="hero-subtitle">Ask anything. Get guidance instantly.</div>
    <div class="stats-bar">
        <div class="stat-item">
            <div class="stat-num">8+</div>
            <div class="stat-label">Courses</div>
        </div>
        <div class="stat-item">
            <div class="stat-num">92%</div>
            <div class="stat-label">Placement</div>
        </div>
        <div class="stat-item">
            <div class="stat-num">200+</div>
            <div class="stat-label">Partners</div>
        </div>
        <div class="stat-item">
            <div class="stat-num">6.5L</div>
            <div class="stat-label">Avg. CTC</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Admin toggle in top-right via sidebar
with st.sidebar:
    st.markdown('<div style="font-family:\'Syne\',sans-serif;font-size:1.1rem;font-weight:700;color:#818CF8;margin-bottom:1rem;">⚙️ Admin Panel</div>', unsafe_allow_html=True)

    # ── Logged-in user info ──
    st.markdown(
        f'<div style="font-size:0.78rem;color:rgba(148,163,184,0.55);margin-bottom:0.8rem;">'
        f'👤 {st.session_state.user_email}</div>',
        unsafe_allow_html=True
    )

    lead_count = get_lead_count()
    st.metric("Total Leads", lead_count)

    if st.button("📊 View All Leads", use_container_width=True):
        st.session_state.show_admin = not st.session_state.show_admin

    st.markdown("---")

    # ── Sidebar Logout ──
    if st.button("🚪 Logout", use_container_width=True, key="sidebar-logout"):
        st.session_state.logged_in   = False
        st.session_state.user_email  = ""
        st.session_state.initialized = False
        st.session_state.messages    = []
        st.session_state.profile_open = False
        st.rerun()

    st.markdown("---")
    st.markdown('<div style="font-size:0.8rem;color:rgba(148,163,184,0.5);">EduFlow AI v1.0<br/>Powered by OpenRouter</div>', unsafe_allow_html=True)


# ── Quick suggestion buttons ──
st.markdown('<div class="section-label">Quick Questions</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
quick_questions = {
    "🎓 Courses?": "What courses are available?",
    "💰 Fees details": "Tell me about course fees and scholarships",
    "🚀 Career guidance": "What career opportunities are available after your courses?",
    "📋 How to enroll?": "How do I enroll or apply for admission?"
}

for i, (label, question) in enumerate(quick_questions.items()):
    col = [col1, col2, col3, col4][i]
    with col:
        if st.button(label, key=f"quick_{i}", use_container_width=True):
            st.session_state.quick_input = question

# ── Process quick input ──
if st.session_state.quick_input:
    qi = st.session_state.quick_input
    st.session_state.quick_input = None
    process_user_message(qi)
    st.rerun()

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

# 🔥 CHAT AFTER
render_chat()


        
        



# Auto-scroll script
st.markdown("""
<script>
    const chatBox = document.querySelector('.chat-container');
    if (chatBox) chatBox.scrollTop = chatBox.scrollHeight;
</script>
""", unsafe_allow_html=True)

# ── Input row ──
col_input, col_send = st.columns([5, 1])
with col_input:
    user_input = st.text_input(
        label="",
        placeholder="💬  Ask about courses, careers, fees, admissions...",
        key="chat_input",
        label_visibility="collapsed"
    )
with col_send:
    send_clicked = st.button("Send ↗", use_container_width=True)

# Process input
if send_clicked and user_input.strip():
    process_user_message(user_input)
    

    st.rerun()

# ── Admin Panel (below chat) ──
if st.session_state.show_admin:
    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
    st.markdown('<div class="admin-header">📊 Leads Dashboard</div>', unsafe_allow_html=True)

    leads = get_all_leads()
    if leads:
        import pandas as pd
        df = pd.DataFrame(leads, columns=["ID", "Name", "Phone", "Course Interest", "Timestamp", "Notes"])
        df = df.drop(columns=["Notes"])
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption(f"Total leads: {len(leads)}")
    else:
        st.info("No leads captured yet. Start chatting to generate leads!")

# ── Footer ──
st.markdown("""
<div style="text-align:center;padding:2rem 0 0.5rem;color:rgba(148,163,184,0.3);font-size:0.75rem;">
    EduFlow AI · Intelligent Admission Assistant · Powered by OpenRouter
</div>
""", unsafe_allow_html=True)