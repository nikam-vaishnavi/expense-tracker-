import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os

# Page config
st.set_page_config(
    page_title="SpendSense AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import modules
from models.ml_model import ExpenseMLModel
from models.predictor import SurvivalPredictor
from models.personality import PersonalityClassifier
from utils.daily_limit import DailyLimitCalculator
from utils.roommate import RoomateSplitter
from utils.insights import BehaviorInsights
from utils.data_manager import DataManager
from ui.styles import inject_styles
from ui.components import (
    render_survival_card, render_personality_badge,
    render_daily_limit_card, render_insight_card,
    render_stat_card, render_header
)

# Inject global styles
inject_styles()

# Initialize session state
if "data_manager" not in st.session_state:
    st.session_state.data_manager = DataManager()
if "ml_model" not in st.session_state:
    st.session_state.ml_model = ExpenseMLModel()
if "page" not in st.session_state:
    st.session_state.page = "dashboard"

dm = st.session_state.data_manager
ml_model = st.session_state.ml_model

# ── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <span class="logo-icon">🧠</span>
        <span class="logo-text">SpendSense</span>
        <span class="logo-sub">AI</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    nav_items = {
        "🏠  Dashboard": "dashboard",
        "➕  Add Expense": "add_expense",
        "🔮  Survival Predictor": "survival",
        "💡  Insights": "insights",
        "🎯  Daily Limit": "daily_limit",
        "🤝  Split Bills": "roommate",
        "📊  Analytics": "analytics",
        "⚙️  Settings": "settings",
    }

    for label, page in nav_items.items():
        active = "nav-active" if st.session_state.page == page else ""
        if st.button(label, key=f"nav_{page}", use_container_width=True):
            st.session_state.page = page
            st.rerun()

    st.markdown("---")
    # Budget overview in sidebar
    budget = dm.get_budget()
    spent = dm.get_total_spent_this_month()
    remaining = budget - spent
    pct = min(spent / budget * 100, 100) if budget > 0 else 0

    st.markdown(f"""
    <div class="sidebar-budget">
        <div class="sb-label">Monthly Budget</div>
        <div class="sb-amount">₹{budget:,.0f}</div>
        <div class="sb-bar-wrap">
            <div class="sb-bar" style="width:{pct:.1f}%"></div>
        </div>
        <div class="sb-sub">₹{remaining:,.0f} remaining</div>
    </div>
    """, unsafe_allow_html=True)


# ── PAGES ────────────────────────────────────────────────────────────────────
page = st.session_state.page

# ─── DASHBOARD ───────────────────────────────────────────────────────────────
if page == "dashboard":
    render_header("Good day! 👋", "Here's your financial snapshot")

    expenses = dm.get_expenses()
    budget = dm.get_budget()
    spent = dm.get_total_spent_this_month()
    remaining = budget - spent
    days_left = dm.get_days_left_in_month()

    # Survival prediction
    predictor = SurvivalPredictor(expenses, budget)
    survival_days = predictor.predict_survival_days()

    # Personality
    personality_clf = PersonalityClassifier(expenses, budget)
    personality = personality_clf.classify()

    # Daily safe limit
    dlc = DailyLimitCalculator(remaining, days_left)
    daily_limit = dlc.calculate()

    # Top row KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_stat_card("Spent This Month", f"₹{spent:,.0f}", f"of ₹{budget:,.0f} budget",
                         delta=f"{spent/budget*100:.0f}%" if budget else "–", delta_color="inverse")
    with c2:
        render_stat_card("Remaining", f"₹{remaining:,.0f}", f"{days_left} days left",
                         delta="On Track" if remaining > 0 else "Over Budget",
                         delta_color="normal" if remaining > 0 else "inverse")
    with c3:
        render_stat_card("Today's Safe Limit", f"₹{daily_limit:,.0f}", "spend safely today",
                         delta="Daily allowance", delta_color="off")
    with c4:
        today_spent = dm.get_today_spent()
        render_stat_card("Spent Today", f"₹{today_spent:,.0f}", f"of ₹{daily_limit:,.0f} limit",
                         delta="Within limit" if today_spent <= daily_limit else "Exceeded!",
                         delta_color="normal" if today_spent <= daily_limit else "inverse")

    st.markdown("<br>", unsafe_allow_html=True)

    # Survival + Personality row
    col_l, col_r = st.columns([1.4, 1])
    with col_l:
        render_survival_card(survival_days, spent, budget, days_left)
    with col_r:
        render_personality_badge(personality)

    st.markdown("<br>", unsafe_allow_html=True)

    # Spending chart + recent expenses
    col_chart, col_recent = st.columns([1.6, 1])
    with col_chart:
        st.markdown('<div class="section-title">📈 Spending Trend</div>', unsafe_allow_html=True)
        daily_df = dm.get_daily_spending_df()
        if not daily_df.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily_df["date"], y=daily_df["amount"],
                fill="tozeroy", line=dict(color="#6C63FF", width=2.5),
                fillcolor="rgba(108,99,255,0.15)",
                mode="lines+markers",
                marker=dict(color="#6C63FF", size=5)
            ))
            # Daily limit line
            fig.add_hline(y=daily_limit, line_dash="dot", line_color="#FF6584",
                          annotation_text=f"Daily Limit ₹{daily_limit:.0f}")
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0),
                height=220,
                xaxis=dict(showgrid=False, color="#888"),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.07)", color="#888"),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No spending data yet. Add your first expense!")

    with col_recent:
        st.markdown('<div class="section-title">🕐 Recent Expenses</div>', unsafe_allow_html=True)
        recent = dm.get_recent_expenses(6)
        if not recent.empty:
            for _, row in recent.iterrows():
                cat_emoji = dm.CATEGORY_EMOJI.get(row["category"], "💸")
                st.markdown(f"""
                <div class="recent-item">
                    <span class="ri-emoji">{cat_emoji}</span>
                    <div class="ri-info">
                        <span class="ri-name">{row['description'][:18]}</span>
                        <span class="ri-cat">{row['category']}</span>
                    </div>
                    <span class="ri-amount">₹{row['amount']:,.0f}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No expenses yet.")

    st.markdown("<br>", unsafe_allow_html=True)

    # Category breakdown
    st.markdown('<div class="section-title">🗂️ Category Breakdown</div>', unsafe_allow_html=True)
    cat_df = dm.get_category_breakdown()
    if not cat_df.empty:
        col_pie, col_bar = st.columns(2)
        with col_pie:
            fig_pie = go.Figure(go.Pie(
                labels=cat_df["category"],
                values=cat_df["amount"],
                hole=0.55,
                marker=dict(colors=["#6C63FF","#FF6584","#43E97B","#F7971E","#4FACFE",
                                    "#FA709A","#00F2FE","#43CBFF","#9708CC"]),
                textinfo="percent",
                hovertemplate="%{label}: ₹%{value:,.0f}<extra></extra>"
            ))
            fig_pie.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=0, b=0),
                height=240,
                showlegend=True,
                legend=dict(font=dict(color="#ccc"), bgcolor="rgba(0,0,0,0)")
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_bar:
            fig_bar = go.Figure(go.Bar(
                x=cat_df["amount"],
                y=cat_df["category"],
                orientation="h",
                marker=dict(
                    color=cat_df["amount"],
                    colorscale=[[0,"#6C63FF"],[1,"#FF6584"]]
                ),
                text=[f"₹{v:,.0f}" for v in cat_df["amount"]],
                textposition="outside",
            ))
            fig_bar.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=0, b=0),
                height=240,
                xaxis=dict(showgrid=False, visible=False),
                yaxis=dict(showgrid=False, color="#ccc"),
                showlegend=False,
            )
            st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Add expenses to see category breakdown.")


# ─── ADD EXPENSE ─────────────────────────────────────────────────────────────
elif page == "add_expense":
    render_header("➕ Add Expense", "Log a new transaction")

    col_form, col_tip = st.columns([1.2, 1])

    with col_form:
        st.markdown('<div class="form-card">', unsafe_allow_html=True)

        amount = st.number_input("💰 Amount (₹)", min_value=0.0, step=10.0, format="%.2f")
        description = st.text_input("📝 Description", placeholder="e.g. Swiggy dinner, Auto fare...")

        # ML-powered auto category
        predicted_cat = None
        if description and len(description) > 2:
            predicted_cat = ml_model.predict_category(description)

        categories = list(dm.CATEGORY_EMOJI.keys())
        default_idx = categories.index(predicted_cat) if predicted_cat in categories else 0

        if predicted_cat:
            st.markdown(f'<div class="ml-badge">🤖 ML Suggests: <b>{predicted_cat}</b></div>',
                        unsafe_allow_html=True)

        category = st.selectbox("🗂️ Category", categories, index=default_idx)
        expense_date = st.date_input("📅 Date", value=date.today())

        # Payment mode
        payment_mode = st.selectbox("💳 Payment Mode",
                                    ["UPI", "Cash", "Card", "Net Banking", "Wallet"])

        col_b1, col_b2 = st.columns(2)
        with col_b1:
            if st.button("✅ Add Expense", use_container_width=True, type="primary"):
                if amount > 0 and description:
                    dm.add_expense(amount, description, category, expense_date, payment_mode)
                    st.success(f"✅ ₹{amount:,.0f} added as {category}!")
                else:
                    st.error("Please fill amount and description.")
        with col_b2:
            if st.button("🗑️ Clear", use_container_width=True):
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    with col_tip:
        st.markdown('<div class="tip-card">', unsafe_allow_html=True)
        st.markdown("### 🤖 How ML Works Here")
        st.markdown("""
        Type a description and our ML model **automatically predicts** the category:

        - *"Swiggy"* → 🍕 Food
        - *"Ola cab"* → 🚗 Transport
        - *"Netflix"* → 🎬 Entertainment
        - *"Medicine"* → 💊 Health

        The model learns from your past expenses to improve predictions!
        """)
        st.markdown('</div>', unsafe_allow_html=True)

        # Show last 5
        st.markdown('<div class="section-title" style="margin-top:1rem">Recent Logs</div>',
                    unsafe_allow_html=True)
        recent = dm.get_recent_expenses(5)
        if not recent.empty:
            for _, row in recent.iterrows():
                emoji = dm.CATEGORY_EMOJI.get(row["category"], "💸")
                st.markdown(f"""
                <div class="recent-item">
                    <span class="ri-emoji">{emoji}</span>
                    <div class="ri-info">
                        <span class="ri-name">{row['description'][:20]}</span>
                        <span class="ri-cat">{row['date']}</span>
                    </div>
                    <span class="ri-amount">₹{row['amount']:,.0f}</span>
                </div>
                """, unsafe_allow_html=True)


# ─── SURVIVAL PREDICTOR ──────────────────────────────────────────────────────
elif page == "survival":
    render_header("🔮 Survival Predictor", "Will you make it to the end of the month?")

    expenses = dm.get_expenses()
    budget = dm.get_budget()
    spent = dm.get_total_spent_this_month()
    remaining = budget - spent
    days_left = dm.get_days_left_in_month()

    predictor = SurvivalPredictor(expenses, budget)
    survival_days = predictor.predict_survival_days()
    avg_daily = predictor.get_avg_daily_spend()
    projected_total = predictor.get_projected_monthly_total()
    risk_level = predictor.get_risk_level()

    # Big survival display
    render_survival_card(survival_days, spent, budget, days_left, large=True)

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        render_stat_card("Avg Daily Spend", f"₹{avg_daily:,.0f}", "last 7 days average",
                         delta=risk_level, delta_color="inverse" if risk_level == "High Risk" else "normal")
    with c2:
        render_stat_card("Projected Monthly", f"₹{projected_total:,.0f}",
                         f"vs ₹{budget:,.0f} budget",
                         delta=f"{'Over' if projected_total > budget else 'Under'} by ₹{abs(projected_total - budget):,.0f}",
                         delta_color="inverse" if projected_total > budget else "normal")
    with c3:
        safe_daily = remaining / days_left if days_left > 0 else 0
        render_stat_card("Safe Daily Limit", f"₹{safe_daily:,.0f}", "to survive the month",
                         delta="Recommended", delta_color="off")

    st.markdown("<br>", unsafe_allow_html=True)

    # Burn rate chart
    st.markdown('<div class="section-title">🔥 Budget Burn Rate</div>', unsafe_allow_html=True)
    burn_df = predictor.get_burn_rate_projection()
    if not burn_df.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=burn_df["date"], y=burn_df["actual"],
            name="Actual Spend", line=dict(color="#6C63FF", width=2.5),
            mode="lines+markers"
        ))
        fig.add_trace(go.Scatter(
            x=burn_df["date"], y=burn_df["projected"],
            name="Projected", line=dict(color="#FF6584", width=2, dash="dot"),
            mode="lines"
        ))
        fig.add_hline(y=budget, line_color="#43E97B", line_dash="dash",
                      annotation_text=f"Budget ₹{budget:,.0f}")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0),
            height=300,
            xaxis=dict(showgrid=False, color="#888"),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.07)", color="#888"),
            legend=dict(font=dict(color="#ccc"), bgcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig, use_container_width=True)


# ─── INSIGHTS ────────────────────────────────────────────────────────────────
elif page == "insights":
    render_header("💡 Smart Insights", "AI-powered behavior analysis")

    expenses = dm.get_expenses()
    insights_engine = BehaviorInsights(expenses)
    insights = insights_engine.generate_insights()

    personality_clf = PersonalityClassifier(expenses, dm.get_budget())
    personality = personality_clf.classify()

    col_p, col_i = st.columns([1, 2])
    with col_p:
        render_personality_badge(personality, large=True)

    with col_i:
        st.markdown('<div class="section-title">🧠 Behavior Insights</div>', unsafe_allow_html=True)
        for insight in insights:
            render_insight_card(insight)

    st.markdown("<br>", unsafe_allow_html=True)

    # Weekly pattern
    st.markdown('<div class="section-title">📅 Weekly Spending Pattern</div>', unsafe_allow_html=True)
    weekly_df = insights_engine.get_weekly_pattern()
    if not weekly_df.empty:
        fig = go.Figure(go.Bar(
            x=weekly_df["day"],
            y=weekly_df["amount"],
            marker=dict(
                color=weekly_df["amount"],
                colorscale=[[0,"#4FACFE"],[1,"#6C63FF"]],
                showscale=False
            ),
            text=[f"₹{v:,.0f}" for v in weekly_df["amount"]],
            textposition="outside",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0),
            height=260,
            xaxis=dict(showgrid=False, color="#ccc"),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.07)", color="#888", visible=False),
        )
        st.plotly_chart(fig, use_container_width=True)

    # Category frequency
    col_freq, col_top = st.columns(2)
    with col_freq:
        st.markdown('<div class="section-title">🔄 Category Frequency</div>', unsafe_allow_html=True)
        freq_df = insights_engine.get_category_frequency()
        if not freq_df.empty:
            fig2 = go.Figure(go.Bar(
                x=freq_df["count"],
                y=[f"{dm.CATEGORY_EMOJI.get(c,'💸')} {c}" for c in freq_df["category"]],
                orientation="h",
                marker=dict(color="#6C63FF"),
                text=freq_df["count"],
                textposition="outside",
            ))
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=0, b=0),
                height=250,
                xaxis=dict(showgrid=False, visible=False),
                yaxis=dict(color="#ccc"),
            )
            st.plotly_chart(fig2, use_container_width=True)

    with col_top:
        st.markdown('<div class="section-title">💸 Top Spending Days</div>', unsafe_allow_html=True)
        top_days = insights_engine.get_top_spending_days()
        if not top_days.empty:
            for _, row in top_days.iterrows():
                st.markdown(f"""
                <div class="recent-item">
                    <span class="ri-emoji">📅</span>
                    <div class="ri-info">
                        <span class="ri-name">{row['date']}</span>
                        <span class="ri-cat">{row['count']} transactions</span>
                    </div>
                    <span class="ri-amount">₹{row['amount']:,.0f}</span>
                </div>
                """, unsafe_allow_html=True)


# ─── DAILY LIMIT ─────────────────────────────────────────────────────────────
elif page == "daily_limit":
    render_header("🎯 Daily Limit System", "Smart per-day budget allocation")

    budget = dm.get_budget()
    spent = dm.get_total_spent_this_month()
    remaining = budget - spent
    days_left = dm.get_days_left_in_month()
    today_spent = dm.get_today_spent()

    dlc = DailyLimitCalculator(remaining, days_left)
    daily_limit = dlc.calculate()

    render_daily_limit_card(daily_limit, today_spent, remaining, days_left)

    st.markdown("<br>", unsafe_allow_html=True)

    # Hourly breakdown today
    st.markdown('<div class="section-title">⏰ Today\'s Spending Timeline</div>',
                unsafe_allow_html=True)
    today_df = dm.get_today_expenses()
    if not today_df.empty:
        for _, row in today_df.iterrows():
            emoji = dm.CATEGORY_EMOJI.get(row["category"], "💸")
            st.markdown(f"""
            <div class="recent-item">
                <span class="ri-emoji">{emoji}</span>
                <div class="ri-info">
                    <span class="ri-name">{row['description']}</span>
                    <span class="ri-cat">{row['category']} · {row.get('payment_mode','UPI')}</span>
                </div>
                <span class="ri-amount">₹{row['amount']:,.0f}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No expenses logged today yet. Your daily limit is fresh! 🎉")

    st.markdown("<br>", unsafe_allow_html=True)

    # 7-day daily limit trend
    st.markdown('<div class="section-title">📊 Daily Limit vs Actual (7 Days)</div>',
                unsafe_allow_html=True)
    limit_trend = dm.get_daily_limit_trend(7, daily_limit)
    if not limit_trend.empty:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=limit_trend["date"], y=limit_trend["spent"],
            name="Actual", marker_color=["#FF6584" if s > daily_limit else "#43E97B"
                                          for s in limit_trend["spent"]]
        ))
        fig.add_hline(y=daily_limit, line_color="#6C63FF", line_dash="dash",
                      annotation_text=f"Daily Limit ₹{daily_limit:.0f}")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=240,
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(color="#ccc", showgrid=False),
            yaxis=dict(color="#888", showgrid=True, gridcolor="rgba(255,255,255,0.07)"),
        )
        st.plotly_chart(fig, use_container_width=True)


# ─── ROOMMATE SPLIT ──────────────────────────────────────────────────────────
elif page == "roommate":
    render_header("🤝 Split Bills", "Track shared expenses fairly")

    splitter = RoomateSplitter(dm)

    tab1, tab2 = st.tabs(["➕ Add Shared Expense", "💰 Settlement"])

    with tab1:
        col_f, col_s = st.columns([1.2, 1])
        with col_f:
            st.markdown('<div class="form-card">', unsafe_allow_html=True)
            r_amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0, key="r_amt")
            r_desc = st.text_input("Description", placeholder="Rent, Electricity, Groceries...", key="r_desc")
            r_paid_by = st.text_input("Paid By", placeholder="Your name", key="r_paid")
            r_split_with = st.text_area("Split With (comma-separated names)",
                                        placeholder="Alice, Bob, Charlie", key="r_split")
            if st.button("Add Shared Expense", type="primary", use_container_width=True):
                if r_amount > 0 and r_desc and r_paid_by and r_split_with:
                    members = [m.strip() for m in r_split_with.split(",") if m.strip()]
                    splitter.add_shared_expense(r_amount, r_desc, r_paid_by, members)
                    st.success("✅ Shared expense added!")
                else:
                    st.error("Fill all fields.")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_s:
            shared = splitter.get_shared_expenses()
            if not shared.empty:
                st.markdown('<div class="section-title">Recent Shared</div>',
                            unsafe_allow_html=True)
                for _, row in shared.tail(6).iterrows():
                    st.markdown(f"""
                    <div class="recent-item">
                        <span class="ri-emoji">🤝</span>
                        <div class="ri-info">
                            <span class="ri-name">{row['description'][:20]}</span>
                            <span class="ri-cat">Paid by {row['paid_by']}</span>
                        </div>
                        <span class="ri-amount">₹{row['amount']:,.0f}</span>
                    </div>
                    """, unsafe_allow_html=True)

    with tab2:
        settlement = splitter.calculate_settlement()
        if settlement:
            st.markdown('<div class="section-title">Who Owes Whom 💸</div>',
                        unsafe_allow_html=True)
            for s in settlement:
                color = "#FF6584" if s["amount"] > 0 else "#43E97B"
                st.markdown(f"""
                <div class="settlement-card" style="border-left: 4px solid {color}">
                    <span class="sc-from">{s['from']}</span>
                    <span class="sc-arrow">→</span>
                    <span class="sc-to">{s['to']}</span>
                    <span class="sc-amount" style="color:{color}">₹{s['amount']:,.0f}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Add shared expenses first to see settlement summary.")
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️ Clear Shared Expenses", type="secondary"):
            splitter.clear_shared_expenses()
            st.success("Shared expenses cleared!")
            st.rerun()


# ─── ANALYTICS ───────────────────────────────────────────────────────────────
elif page == "analytics":
    render_header("📊 Analytics", "Deep-dive into your spending DNA")

    expenses = dm.get_expenses()

    if expenses.empty:
        st.info("Add some expenses to unlock analytics!")
    else:
        tab1, tab2, tab3 = st.tabs(["📅 Monthly", "🗂️ Categories", "📈 Trends"])

        with tab1:
            monthly_df = dm.get_monthly_summary()
            if not monthly_df.empty:
                fig = go.Figure(go.Bar(
                    x=monthly_df["month"], y=monthly_df["amount"],
                    marker=dict(
                        color=monthly_df["amount"],
                        colorscale=[[0,"#4FACFE"],[1,"#6C63FF"]]
                    ),
                    text=[f"₹{v:,.0f}" for v in monthly_df["amount"]],
                    textposition="outside"
                ))
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=320,
                    margin=dict(l=0, r=0, t=10, b=0),
                    xaxis=dict(color="#ccc", showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.07)",
                               color="#888", visible=False),
                )
                st.plotly_chart(fig, use_container_width=True)

        with tab2:
            cat_df = dm.get_category_breakdown()
            if not cat_df.empty:
                col1, col2 = st.columns(2)
                with col1:
                    fig = px.treemap(cat_df, path=["category"], values="amount",
                                     color="amount",
                                     color_continuous_scale=["#4FACFE","#6C63FF","#FF6584"])
                    fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        margin=dict(l=0,r=0,t=0,b=0), height=300
                    )
                    st.plotly_chart(fig, use_container_width=True)
                with col2:
                    st.dataframe(cat_df.style.format({"amount": "₹{:,.0f}"}),
                                 use_container_width=True)

        with tab3:
            daily_df = dm.get_daily_spending_df()
            if not daily_df.empty:
                # 7-day rolling average
                daily_df["rolling"] = daily_df["amount"].rolling(7, min_periods=1).mean()
                fig = go.Figure()
                fig.add_trace(go.Bar(x=daily_df["date"], y=daily_df["amount"],
                                     name="Daily", marker_color="rgba(108,99,255,0.4)"))
                fig.add_trace(go.Scatter(x=daily_df["date"], y=daily_df["rolling"],
                                         name="7-day avg", line=dict(color="#FF6584", width=2)))
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=300,
                    margin=dict(l=0,r=0,t=10,b=0),
                    xaxis=dict(color="#ccc", showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.07)", color="#888"),
                    legend=dict(font=dict(color="#ccc"), bgcolor="rgba(0,0,0,0)")
                )
                st.plotly_chart(fig, use_container_width=True)


# ─── SETTINGS ────────────────────────────────────────────────────────────────
elif page == "settings":
    render_header("⚙️ Settings", "Customize your experience")

    col_s, col_r = st.columns([1.2, 1])

    with col_s:
        st.markdown('<div class="form-card">', unsafe_allow_html=True)
        st.markdown("### 💰 Budget Settings")
        current_budget = dm.get_budget()
        new_budget = st.number_input("Monthly Budget (₹)", value=float(current_budget),
                                     min_value=100.0, step=500.0)
        if st.button("Save Budget", type="primary"):
            dm.set_budget(new_budget)
            st.success(f"✅ Budget set to ₹{new_budget:,.0f}")

        st.markdown("---")
        st.markdown("### 🗑️ Data Management")
        col_e1, col_e2 = st.columns(2)
        with col_e1:
            # Export
            expenses_df = dm.get_expenses()
            if not expenses_df.empty:
                csv = expenses_df.to_csv(index=False)
                st.download_button("📥 Export CSV", csv, "expenses.csv", "text/csv",
                                   use_container_width=True)
        with col_e2:
            if st.button("⚠️ Clear All Data", use_container_width=True):
                dm.clear_all()
                st.warning("All data cleared.")
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    with col_r:
        st.markdown('<div class="tip-card">', unsafe_allow_html=True)
        st.markdown("### 📥 Import Expenses")
        uploaded = st.file_uploader("Upload CSV", type=["csv"])
        if uploaded:
            try:
                import_df = pd.read_csv(uploaded)
                dm.import_expenses(import_df)
                st.success(f"✅ Imported {len(import_df)} expenses!")
            except Exception as e:
                st.error(f"Import failed: {e}")

        st.markdown("---")
        st.markdown("### 🎲 Load Sample Data")
        if st.button("Load Demo Data", use_container_width=True):
            dm.load_sample_data()
            st.success("✅ Sample data loaded!")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
