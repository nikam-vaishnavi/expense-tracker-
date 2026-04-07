import streamlit as st


def inject_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap');

    /* ── GLOBAL ── */
    html, body, [data-testid="stApp"] {
        background: #0a0a12 !important;
        color: #e2e2ef !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }
    [data-testid="stAppViewContainer"] { background: #0a0a12 !important; }
    [data-testid="stHeader"] { background: transparent !important; }
    .block-container { padding: 1.5rem 2rem !important; max-width: 1400px !important; }

    /* ── SIDEBAR ── */
    [data-testid="stSidebar"] {
        background: #0f0f1a !important;
        border-right: 1px solid rgba(108,99,255,0.2) !important;
    }
    .sidebar-logo {
        display: flex; align-items: center; gap: 8px;
        padding: 0.5rem 0 1rem;
    }
    .logo-icon { font-size: 1.8rem; }
    .logo-text {
        font-family: 'Syne', sans-serif;
        font-size: 1.5rem; font-weight: 800;
        background: linear-gradient(135deg, #6C63FF, #FF6584);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .logo-sub {
        font-size: 0.65rem; font-weight: 700;
        background: #6C63FF; color: white;
        padding: 1px 6px; border-radius: 4px;
        margin-top: -12px;
    }

    /* Nav buttons */
    [data-testid="stSidebar"] button {
        background: transparent !important;
        color: #9999bb !important;
        border: none !important;
        border-radius: 10px !important;
        text-align: left !important;
        padding: 0.5rem 0.75rem !important;
        font-size: 0.9rem !important;
        transition: all 0.2s !important;
    }
    [data-testid="stSidebar"] button:hover {
        background: rgba(108,99,255,0.15) !important;
        color: #fff !important;
    }

    .sidebar-budget {
        background: rgba(108,99,255,0.1);
        border: 1px solid rgba(108,99,255,0.25);
        border-radius: 14px;
        padding: 1rem;
    }
    .sb-label { font-size: 0.75rem; color: #888; text-transform: uppercase; letter-spacing: 0.05em; }
    .sb-amount { font-size: 1.4rem; font-weight: 700; color: #fff; margin: 0.2rem 0; }
    .sb-bar-wrap {
        background: rgba(255,255,255,0.1);
        border-radius: 99px; height: 6px; margin: 0.5rem 0;
    }
    .sb-bar {
        background: linear-gradient(90deg, #6C63FF, #FF6584);
        border-radius: 99px; height: 6px;
        transition: width 0.5s ease;
    }
    .sb-sub { font-size: 0.8rem; color: #aaa; }

    /* ── STAT CARDS ── */
    .stat-card {
        background: #13131f;
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(108,99,255,0.15);
    }
    .sc-label { font-size: 0.75rem; color: #777; text-transform: uppercase; letter-spacing: 0.06em; }
    .sc-value { font-size: 1.8rem; font-weight: 700; color: #fff; line-height: 1.2; margin: 0.2rem 0; }
    .sc-sub { font-size: 0.8rem; color: #888; }
    .sc-delta { font-size: 0.78rem; font-weight: 600; margin-top: 0.4rem; }
    .delta-normal { color: #43E97B; }
    .delta-inverse { color: #FF6584; }
    .delta-off { color: #888; }

    /* ── SURVIVAL CARD ── */
    .survival-card {
        background: linear-gradient(135deg, #13131f 0%, #1a1025 100%);
        border: 1px solid rgba(108,99,255,0.3);
        border-radius: 20px;
        padding: 1.8rem;
        position: relative;
        overflow: hidden;
    }
    .survival-card::before {
        content: '';
        position: absolute; top: -40px; right: -40px;
        width: 140px; height: 140px;
        background: radial-gradient(circle, rgba(108,99,255,0.2), transparent 70%);
        border-radius: 50%;
    }
    .sv-title { font-size: 0.75rem; color: #888; text-transform: uppercase; letter-spacing: 0.07em; }
    .sv-days { font-family: 'Syne', sans-serif; font-size: 3.5rem; font-weight: 800; line-height: 1; }
    .sv-message { font-size: 1rem; color: #ccc; margin-top: 0.3rem; }
    .sv-bar-wrap { background: rgba(255,255,255,0.08); border-radius: 99px; height: 8px; margin-top: 1rem; }
    .sv-bar { border-radius: 99px; height: 8px; transition: width 0.6s ease; }
    .sv-meta { display: flex; gap: 1.5rem; margin-top: 0.8rem; }
    .sv-meta-item { font-size: 0.8rem; color: #888; }
    .sv-meta-item b { color: #ddd; }

    /* ── PERSONALITY BADGE ── */
    .personality-card {
        border-radius: 20px;
        padding: 1.8rem;
        text-align: center;
        height: 100%;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
    }
    .pc-emoji { font-size: 2.5rem; }
    .pc-title { font-family: 'Syne', sans-serif; font-size: 1.4rem; font-weight: 800; margin: 0.5rem 0 0.2rem; }
    .pc-desc { font-size: 0.85rem; color: #aaa; line-height: 1.5; }
    .pc-tips { margin-top: 1rem; text-align: left; width: 100%; }
    .pc-tip { font-size: 0.8rem; color: #ccc; padding: 0.3rem 0; }

    /* ── INSIGHT CARD ── */
    .insight-card {
        background: #13131f;
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 14px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.7rem;
        display: flex; align-items: flex-start; gap: 0.8rem;
    }
    .ic-icon { font-size: 1.4rem; flex-shrink: 0; }
    .ic-text { font-size: 0.88rem; color: #ccc; line-height: 1.5; }
    .insight-warning { border-left: 3px solid #F7971E; }
    .insight-success { border-left: 3px solid #43E97B; }
    .insight-info { border-left: 3px solid #6C63FF; }

    /* ── DAILY LIMIT CARD ── */
    .daily-card {
        background: linear-gradient(135deg, #13131f, #1a1025);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 2rem;
    }
    .dc-limit { font-family: 'Syne', sans-serif; font-size: 3rem; font-weight: 800; }
    .dc-label { font-size: 0.8rem; color: #888; text-transform: uppercase; letter-spacing: 0.07em; }
    .dc-progress { background: rgba(255,255,255,0.08); border-radius: 99px; height: 10px; margin: 1rem 0; }
    .dc-progress-fill { border-radius: 99px; height: 10px; transition: width 0.5s ease; }
    .dc-row { display: flex; justify-content: space-between; font-size: 0.85rem; color: #888; }
    .dc-row b { color: #ddd; }

    /* ── FORM CARD ── */
    .form-card {
        background: #13131f;
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 20px;
        padding: 1.5rem;
    }
    .tip-card {
        background: rgba(108,99,255,0.08);
        border: 1px solid rgba(108,99,255,0.2);
        border-radius: 20px;
        padding: 1.5rem;
    }

    /* ── RECENT ITEMS ── */
    .recent-item {
        display: flex; align-items: center; gap: 0.8rem;
        padding: 0.6rem 0.8rem;
        border-radius: 10px;
        margin-bottom: 0.4rem;
        background: rgba(255,255,255,0.03);
        transition: background 0.15s;
    }
    .recent-item:hover { background: rgba(108,99,255,0.1); }
    .ri-emoji { font-size: 1.3rem; flex-shrink: 0; }
    .ri-info { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
    .ri-name { font-size: 0.88rem; color: #ddd; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .ri-cat { font-size: 0.75rem; color: #777; }
    .ri-amount { font-size: 0.9rem; font-weight: 600; color: #FF6584; flex-shrink: 0; }

    /* ── ML BADGE ── */
    .ml-badge {
        background: rgba(108,99,255,0.15);
        border: 1px solid rgba(108,99,255,0.3);
        border-radius: 8px;
        padding: 0.4rem 0.7rem;
        font-size: 0.82rem; color: #aab;
        margin-bottom: 0.5rem;
    }

    /* ── SETTLEMENT ── */
    .settlement-card {
        display: flex; align-items: center; gap: 1rem;
        padding: 1rem 1.2rem;
        background: #13131f;
        border-radius: 14px;
        margin-bottom: 0.6rem;
    }
    .sc-from, .sc-to { font-size: 1rem; font-weight: 600; color: #ddd; }
    .sc-arrow { color: #666; font-size: 1.2rem; }
    .sc-amount { margin-left: auto; font-size: 1.1rem; font-weight: 700; }

    /* ── SECTION TITLE ── */
    .section-title {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #777;
        font-weight: 600;
        margin-bottom: 0.75rem;
    }

    /* ── PAGE HEADER ── */
    .page-header { margin-bottom: 1.5rem; }
    .ph-title {
        font-family: 'Syne', sans-serif;
        font-size: 2rem; font-weight: 800; color: #fff;
        line-height: 1.1;
    }
    .ph-sub { font-size: 0.9rem; color: #777; margin-top: 0.2rem; }

    /* ── INPUT STYLING ── */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] > div > div {
        background: #1c1c2e !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
        color: #eee !important;
    }
    [data-testid="stSelectbox"] > div > div:hover {
        border-color: rgba(108,99,255,0.5) !important;
    }

    /* Primary button */
    [data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(135deg, #6C63FF, #9b59ff) !important;
        border: none !important;
        border-radius: 10px !important;
        color: white !important;
        font-weight: 600 !important;
        transition: all 0.2s !important;
    }
    [data-testid="stButton"] button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 20px rgba(108,99,255,0.4) !important;
    }

    /* ── TABS ── */
    [data-testid="stTabs"] button {
        color: #888 !important;
        border-radius: 8px 8px 0 0 !important;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #6C63FF !important;
        border-bottom: 2px solid #6C63FF !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0a0a12; }
    ::-webkit-scrollbar-thumb { background: #333; border-radius: 3px; }

    /* Hide streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }
    </style>
    """, unsafe_allow_html=True)
