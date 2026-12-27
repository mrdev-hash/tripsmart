import html

import streamlit as st

from gemini import AVAILABLE_MODELS, generate_trip_plan

st.set_page_config(page_title="TripSmart", page_icon="🎫", layout="centered")

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700&family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500&display=swap');

:root {
  --ink: #13293D;
  --ink-soft: #4B5A68;
  --paper: #EEF1F0;
  --paper-raised: #FFFFFF;
  --brass: #B98B2E;
  --brass-dark: #8E6A1F;
  --stamp: #A8443A;
  --line: #C7CDC9;
}

html, body, .stApp { background: var(--paper) !important; font-family: 'IBM Plex Sans', sans-serif; color: var(--ink); }
h1, h2, h3 { font-family: 'Fraunces', serif !important; color: var(--ink); }
p, label, span { color: var(--ink); }

.block-container { max-width: 760px; padding-top: 2.5rem; }

.hero { text-align: center; margin: 0 0 28px; }
.hero-mark { font-family: 'IBM Plex Mono', monospace; font-size: 13px; letter-spacing: .08em; color: var(--brass-dark); }
.hero h1 { font-size: 2.5rem; line-height: 1.1; margin: 12px 0; }
.hero-sub { max-width: 480px; margin: 0 auto; color: var(--ink-soft); line-height: 1.5; }

.ticket-label { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: .08em; color: var(--ink-soft); margin-bottom: 6px; }

[data-testid="stForm"] { background: var(--paper-raised); border: 1px solid var(--line); border-radius: 6px; padding: 18px 20px 6px; }

[data-testid="stFormSubmitButton"] button, .stButton button {
  background: var(--brass) !important; color: #1A1304 !important; border: none !important;
  font-weight: 600 !important; border-radius: 4px !important;
}
[data-testid="stFormSubmitButton"] button:hover, .stButton button:hover {
  background: var(--brass-dark) !important; color: var(--paper-raised) !important;
}

span[data-baseweb="tag"] { background: var(--ink) !important; color: var(--paper-raised) !important; }

.error-card { border: 1px solid var(--stamp); background: var(--paper-raised); border-radius: 6px; padding: 20px 24px; }
.error-card h3 { color: var(--stamp); margin-bottom: 8px; }

.results-header { display: flex; justify-content: space-between; gap: 16px; border-bottom: 2px dashed var(--line); padding-bottom: 16px; margin-bottom: 4px; flex-wrap: wrap; }
.results-eyebrow { font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: .08em; color: var(--brass-dark); display: block; margin-bottom: 4px; }
.results-summary { color: var(--ink-soft); max-width: 520px; margin-top: 8px; line-height: 1.5; }
.results-meta { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; font-size: 14px; color: var(--ink-soft); margin: 14px 0 18px; }
.results-meta b { color: var(--ink); }
.meta-div { width: 1px; height: 14px; background: var(--line); }

.budget-card { background: var(--paper-raised); border: 1px solid var(--line); border-radius: 6px; padding: 18px 22px; margin-bottom: 18px; }
.budget-head { display: flex; justify-content: space-between; font-size: 13px; color: var(--ink-soft); margin-bottom: 10px; flex-wrap: wrap; gap: 8px; }
.budget-bar { display: flex; height: 14px; border-radius: 999px; overflow: hidden; background: var(--paper); border: 1px solid var(--line); }
.seg-lodging { background: var(--ink); } .seg-food { background: var(--brass); } .seg-activities { background: var(--stamp); } .seg-transport { background: #7D8B85; }
.budget-legend { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 12px; font-size: 13px; color: var(--ink-soft); }
.dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; margin-right: 5px; }
.budget-note { margin-top: 12px; font-size: 13px; font-style: italic; color: var(--ink-soft); }

.day-card { display: flex; gap: 16px; background: var(--paper-raised); border: 1px solid var(--line); border-radius: 6px; padding: 18px 20px; margin-bottom: 14px; }
.day-stamp { flex-shrink: 0; width: 52px; height: 52px; border: 2px solid var(--stamp); border-radius: 50%; display: flex; flex-direction: column; align-items: center; justify-content: center; color: var(--stamp); transform: rotate(-6deg); }
.day-stamp span { font-family: 'IBM Plex Mono', monospace; font-size: 8px; letter-spacing: .06em; }
.day-stamp strong { font-family: 'Fraunces', serif; font-size: 20px; line-height: 1; }
.day-body h3 { font-size: 1.1rem; margin-bottom: 10px; }
.activity-row { display: flex; gap: 10px; font-size: 14px; margin-bottom: 8px; line-height: 1.5; }
.activity-time { font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: var(--brass-dark); width: 60px; flex-shrink: 0; padding-top: 2px; }
.activity-note { color: var(--ink-soft); }
.food-wrap { border-top: 1px dashed var(--line); padding-top: 10px; margin-top: 6px; }
.food-label { font-family: 'IBM Plex Mono', monospace; font-size: 10px; letter-spacing: .06em; color: var(--ink-soft); display: block; margin-bottom: 8px; }
.food-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; }
.food-pick { background: var(--paper); border: 1px solid var(--line); border-radius: 4px; padding: 10px 12px; }
.food-top { display: flex; justify-content: space-between; font-size: 13px; }
.food-price { font-family: 'IBM Plex Mono', monospace; color: var(--brass-dark); }
.food-type { display: block; font-size: 11px; color: var(--ink-soft); margin: 2px 0 4px; }
.food-note { font-size: 12px; color: var(--ink-soft); line-height: 1.4; }

.alt-wrap { border-top: 2px dashed var(--line); padding-top: 16px; margin-top: 6px; }
.alt-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
.alt-item { background: var(--paper-raised); border: 1px solid var(--line); border-radius: 6px; padding: 14px 16px; }
.alt-item strong { display: block; margin-bottom: 4px; }
.alt-item p { font-size: 13px; color: var(--ink-soft); line-height: 1.4; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

INTEREST_OPTIONS = ["Food", "Nature", "Culture & history", "Nightlife", "Shopping", "Relaxation"]
CURRENCY_OPTIONS = ["INR", "USD", "EUR", "GBP", "JPY", "AUD", "CAD"]
PACE_OPTIONS = ["Easygoing", "Balanced", "Packed"]

if "stage" not in st.session_state:
    st.session_state.stage = "form"
    st.session_state.plan = None
    st.session_state.form_data = None
    st.session_state.error = ""


def reset():
    st.session_state.stage = "form"
    st.session_state.plan = None
    st.session_state.form_data = None
    st.session_state.error = ""


def esc(value):
    return html.escape(str(value)) if value is not None else ""


# ---------- Hero ----------
if st.session_state.stage != "results":
    st.markdown(
        """
        <div class="hero">
          <span class="hero-mark">TripSmart</span>
          <h1>Plan the trip.<br>Not the spreadsheet.</h1>
          <p class="hero-sub">Tell it your budget and what you're into. It hands back a
          day-by-day plan, real food picks, and where your money's actually going.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------- Form ----------
if st.session_state.stage == "form":
    st.markdown('<div class="ticket-label">Boarding pass &middot; Trip planner</div>', unsafe_allow_html=True)

    with st.form("trip_form"):
        destination = st.text_input(
            "Destination",
            placeholder="Lisbon, Portugal — or leave blank and let it surprise you",
        )

        col1, col2 = st.columns(2)
        with col1:
            days = st.number_input("Days", min_value=1, max_value=30, value=5)
        with col2:
            travelers = st.number_input("Travelers", min_value=1, max_value=20, value=2)

        col3, col4 = st.columns([2, 1])
        with col3:
            budget = st.number_input("Total budget", min_value=1, value=1000)
        with col4:
            currency = st.selectbox("Currency", CURRENCY_OPTIONS, index=0)

        interests = st.multiselect(
            "What matters most to you?", INTEREST_OPTIONS, default=["Food", "Culture & history"]
        )
        pace = st.select_slider("Pace", options=PACE_OPTIONS, value="Balanced")

        model_labels = [label for _, label in AVAILABLE_MODELS]
        model_choice = st.selectbox("Gemini model", model_labels, index=0)
        model_id = next(mid for mid, label in AVAILABLE_MODELS if label == model_choice)

        submitted = st.form_submit_button("Generate my trip")

    if submitted:
        form_data = {
            "destination": destination,
            "days": int(days),
            "travelers": int(travelers),
            "budget": int(budget),
            "currency": currency,
            "interests": interests,
            "pace": pace,
            "model": model_id,
        }
        with st.spinner("Stamping your itinerary together…"):
            try:
                plan = generate_trip_plan(form_data)
                st.session_state.plan = plan
                st.session_state.form_data = form_data
                st.session_state.stage = "results"
                st.rerun()
            except RuntimeError as e:
                st.session_state.error = str(e)
                st.session_state.stage = "error"
                st.rerun()

# ---------- Error ----------
elif st.session_state.stage == "error":
    st.markdown(
        f"""
        <div class="error-card">
          <h3>Couldn't finish that plan</h3>
          <p>{esc(st.session_state.error)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Back to the form"):
        reset()
        st.rerun()

# ---------- Results ----------
elif st.session_state.stage == "results":
    plan = st.session_state.plan
    form = st.session_state.form_data

    meta_bits = [
        f"<b>{form['days']}</b> days",
        f"<b>{form['travelers']}</b> traveler{'s' if form['travelers'] != 1 else ''}",
        f"<b>{esc(plan['currency'])} {form['budget']}</b> total budget",
        f"{esc(form['pace']).lower()} pace",
        f"via <b>{esc(form['model'])}</b>",
    ]
    meta_html = '<span class="meta-div"></span>'.join(f"<span>{bit}</span>" for bit in meta_bits)

    st.markdown(
        f"""
        <div class="results-header">
          <div>
            <span class="results-eyebrow">Your plan</span>
            <h2>{esc(plan['destination'])}</h2>
            <p class="results-summary">{esc(plan['tripSummary'])}</p>
          </div>
        </div>
        <div class="results-meta">{meta_html}</div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("Plan another trip"):
        reset()
        st.rerun()

    # Budget bar
    breakdown = plan["budgetBreakdown"]
    segments = [
        ("lodging", "Lodging", breakdown.get("lodging", 0)),
        ("food", "Food", breakdown.get("food", 0)),
        ("activities", "Activities", breakdown.get("activities", 0)),
        ("transport", "Transport", breakdown.get("transport", 0)),
    ]
    total = sum(v for _, _, v in segments) or 1
    bar_html = "".join(
        f'<div class="seg-{key}" style="width:{(v / total) * 100}%;"></div>'
        for key, _, v in segments if v > 0
    )
    st.markdown(
        f"""
        <div class="budget-card">
          <div class="budget-head">
            <span><strong>Where the money goes</strong></span>
            <span>{esc(plan['currency'])} {round(total)} planned of {esc(plan['currency'])} {form['budget']}</span>
          </div>
          <div class="budget-bar">{bar_html}</div>
          <div class="budget-legend">
            {''.join(f'<span><span class="dot seg-{key}"></span>{label} &middot; {esc(plan["currency"])} {round(v)}</span>' for key, label, v in segments)}
          </div>
          <p class="budget-note">{esc(plan.get('budgetNote', ''))}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Day cards
    for day in plan.get("days", []):
        activities_html = "".join(
            f'<div class="activity-row"><span class="activity-time">{esc(a.get("time",""))}</span>'
            f'<span><strong>{esc(a.get("name",""))}</strong><span class="activity-note"> — {esc(a.get("note",""))}</span></span></div>'
            for a in day.get("activities", [])
        )
        food_items = day.get("food", [])
        food_html = ""
        if food_items:
            food_cards = "".join(
                f'<div class="food-pick"><div class="food-top"><strong>{esc(f.get("name",""))}</strong>'
                f'<span class="food-price">{esc(f.get("priceLevel",""))}</span></div>'
                f'<span class="food-type">{esc(f.get("type",""))}</span>'
                f'<p class="food-note">{esc(f.get("note",""))}</p></div>'
                for f in food_items
            )
            food_html = f'<div class="food-wrap"><span class="food-label">On the table</span><div class="food-grid">{food_cards}</div></div>'

        st.markdown(
            f"""
            <div class="day-card">
              <div class="day-stamp"><span>DAY</span><strong>{day.get('dayNumber','')}</strong></div>
              <div class="day-body">
                <h3>{esc(day.get('title',''))}</h3>
                {activities_html}
                {food_html}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Alternate destinations
    alternates = plan.get("alternateDestinations", [])
    if alternates:
        items_html = "".join(
            f'<div class="alt-item"><strong>{esc(a.get("name",""))}</strong><p>{esc(a.get("reason",""))}</p></div>'
            for a in alternates
        )
        st.markdown(
            f"""
            <div class="alt-wrap">
              <h3>If you want options</h3>
              <div class="alt-grid">{items_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
