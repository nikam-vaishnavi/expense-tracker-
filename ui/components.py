import streamlit as st


def render_header(title: str, subtitle: str = ""):
    st.markdown(f"""
    <div class="page-header">
        <div class="ph-title">{title}</div>
        {"<div class='ph-sub'>" + subtitle + "</div>" if subtitle else ""}
    </div>
    """, unsafe_allow_html=True)


def render_stat_card(label, value, sub="", delta="", delta_color="off"):
    color_map = {"normal": "delta-normal", "inverse": "delta-inverse", "off": "delta-off"}
    dc = color_map.get(delta_color, "delta-off")
    st.markdown(f"""
    <div class="stat-card">
        <div class="sc-label">{label}</div>
        <div class="sc-value">{value}</div>
        {"<div class='sc-sub'>" + sub + "</div>" if sub else ""}
        {"<div class='sc-delta " + dc + "'>" + delta + "</div>" if delta else ""}
    </div>
    """, unsafe_allow_html=True)


def render_survival_card(survival_days: int, spent: float, budget: float,
                          days_left: int, large: bool = False):
    pct = min((days_left - survival_days) / max(days_left, 1) * 100, 100)
    pct = max(pct, 0)

    if survival_days <= 0:
        color = "#FF6584"
        message = "⚠️ Budget exhausted! Time to cut spending NOW."
        bar_color = "#FF6584"
        days_text = "0"
    elif survival_days < 5:
        color = "#FF6584"
        message = f"🚨 You'll run out of money in {survival_days} days!"
        bar_color = "#FF6584"
        days_text = str(survival_days)
    elif survival_days < days_left:
        color = "#F7971E"
        message = f"⚡ Careful — you're spending above safe pace."
        bar_color = "#F7971E"
        days_text = str(survival_days)
    else:
        color = "#43E97B"
        message = f"🎉 You'll comfortably last the month!"
        bar_color = "#43E97B"
        days_text = f"{survival_days}+"

    bar_pct = min(spent / budget * 100, 100) if budget > 0 else 0
    size = "4.5rem" if large else "3.5rem"

    st.markdown(f"""
    <div class="survival-card">
        <div class="sv-title">Survival Predictor 🔮</div>
        <div class="sv-days" style="color:{color}; font-size:{size}">{days_text} <span style="font-size:1.2rem;color:#888">days left</span></div>
        <div class="sv-message">{message}</div>
        <div class="sv-bar-wrap">
            <div class="sv-bar" style="width:{bar_pct:.1f}%; background:linear-gradient(90deg,{bar_color},{color})"></div>
        </div>
        <div class="sv-meta">
            <div class="sv-meta-item">Spent <b>₹{spent:,.0f}</b></div>
            <div class="sv-meta-item">Budget <b>₹{budget:,.0f}</b></div>
            <div class="sv-meta-item">Days left <b>{days_left}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_personality_badge(personality: dict, large: bool = False):
    p_type = personality.get("type", "Balanced")
    emoji = personality.get("emoji", "🟡")
    title = personality.get("title", "The Balancer")
    desc = personality.get("description", "")
    color = personality.get("color", "#F7971E")
    bg = personality.get("badge_color", "#2b2000")
    tips = personality.get("tips", [])

    tips_html = ""
    for tip in tips[:3]:
        tips_html += f'<div class="pc-tip">→ {tip}</div>'

    st.markdown(f"""
    <div class="personality-card" style="background:{bg};border:1px solid {color}33">
        <div class="pc-emoji">{emoji}</div>
        <div class="pc-title" style="color:{color}">{title}</div>
        <div class="pc-desc">{desc}</div>
        {('<div class="pc-tips">' + tips_html + '</div>') if tips_html else ''}
    </div>
    """, unsafe_allow_html=True)


def render_insight_card(insight: dict):
    icon = insight.get("icon", "💡")
    text = insight.get("text", "")
    itype = insight.get("type", "info")
    border_map = {"warning": "insight-warning", "success": "insight-success", "info": "insight-info"}
    cls = border_map.get(itype, "insight-info")
    st.markdown(f"""
    <div class="insight-card {cls}">
        <div class="ic-icon">{icon}</div>
        <div class="ic-text">{text}</div>
    </div>
    """, unsafe_allow_html=True)


def render_daily_limit_card(daily_limit: float, today_spent: float,
                             remaining: float, days_left: int):
    pct = min(today_spent / daily_limit * 100, 100) if daily_limit > 0 else 0
    left = max(daily_limit - today_spent, 0)

    if pct <= 50:
        color = "#43E97B"
        status = "Doing great today! 🎉"
    elif pct <= 80:
        color = "#F7971E"
        status = "Getting close to limit ⚡"
    elif pct <= 100:
        color = "#FF6584"
        status = "Almost at limit ⚠️"
    else:
        color = "#FF6584"
        status = "Daily limit exceeded 🚨"
        pct = 100

    st.markdown(f"""
    <div class="daily-card">
        <div class="dc-label">Today's Safe Spending Limit</div>
        <div class="dc-limit" style="color:{color}">₹{daily_limit:,.0f}</div>
        <div style="font-size:0.9rem;color:#888;margin-top:0.3rem">{status}</div>
        <div class="dc-progress">
            <div class="dc-progress-fill" style="width:{pct:.1f}%;background:linear-gradient(90deg,{color},{color}aa)"></div>
        </div>
        <div class="dc-row">
            <span>Spent today: <b>₹{today_spent:,.0f}</b></span>
            <span>Remaining today: <b>₹{left:,.0f}</b></span>
        </div>
        <div class="dc-row" style="margin-top:0.5rem">
            <span>Month remaining: <b>₹{remaining:,.0f}</b></span>
            <span>Days left: <b>{days_left}</b></span>
        </div>
    </div>
    """, unsafe_allow_html=True)
