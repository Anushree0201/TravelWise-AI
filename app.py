from datetime import date, datetime, timedelta
import html
import os
from pathlib import Path
import time
from urllib.parse import quote

import altair as alt
import joblib
import pandas as pd
import requests
import streamlit as st

from auth import (
    authenticate_user,
    init_auth_db,
    register_user,
    update_user_profile,
)
from ui_theme import (
    inject_theme,
    pick_destination_image,
    render_auth_showcase,
    render_callout,
    render_destination_card,
    render_feature_card,
    render_flight_card,
    render_home_hero,
    render_html,
    render_intro_splash,
    render_page_hero,
    render_passport_card,
    render_route_banner,
    render_section_heading,
    render_sidebar_brand,
    render_sidebar_user_card,
    render_stat_card,
    render_tourism_carousel,
    render_weather_day_card,
    render_weather_hero,
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "TravelWise_AI_Cleaned_Data.csv"
MODELS = ROOT / "models"

NAV_OPTIONS = [
    "🏠 Home",
    "💰 Travel Expense Prediction",
    "🧭 Destination Recommendation",
    "🔎 Expense Anomaly Detection",
    "🧩 Destination Clusters",
    "🗓️ AI Itinerary Generator",
    "🧳 AI Travel Packages",
    "💬 Travel Chatbot",
    "🔄 Trip Replanning",
    "🌦️ Weather Information",
    "🗺️ Maps and Places",
    "✈️ Flight Search",
    "👤 Account & Logout",
]

st.set_page_config(
    page_title="TravelWise AI · Intelligent Travel Studio",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_theme()


def load_local_env():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(
                    key.strip(),
                    value.strip().strip('"').strip("'"),
                )


load_local_env()


@st.cache_data
def load_data():
    try:
        df = pd.read_csv(DATA)
    except (UnicodeDecodeError, pd.errors.ParserError):
        df = pd.read_excel(DATA)
    for col in ["Accommodation cost", "Transportation cost", "Duration (days)", "Traveler age"]:
        if col in df:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", "", regex=False).str.replace("$", "", regex=False),
                errors="coerce",
            )
    for col in ["Start date", "End date"]:
        if col in df:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


@st.cache_resource
def load_artifact(name):
    p = MODELS / name
    return joblib.load(p) if p.exists() else None


def feature_row(destination, start, end, age, gender, nationality, stay, transport):
    return pd.DataFrame(
        [
            {
                "Destination": destination,
                "Start Year": start.year,
                "Start Month": start.month,
                "Start Day": start.day,
                "End Year": end.year,
                "End Month": end.month,
                "End Day": end.day,
                "Duration (days)": (end - start).days,
                "Traveler age": age,
                "Traveler gender": gender,
                "Traveler nationality": nationality,
                "Accommodation type": stay,
                "Transportation type": transport,
            }
        ]
    )


@st.cache_resource
def get_gemini_client():
    """Create one shared Gemini client using the server-side environment key."""
    from google import genai

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


def gemini(prompt):
    try:
        client = get_gemini_client()
        if client is None:
            return (
                "Gemini is not configured. Add `GEMINI_API_KEY` to the "
                "project-root `.env` file and restart Streamlit."
            )
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            contents=prompt,
        )
        return response.text or "No response returned."
    except ImportError:
        return "Gemini SDK is missing. Run: `pip install google-genai`"
    except Exception as e:
        return f"Gemini request failed: {e}"


@st.cache_data(ttl=600)
def geocode(city):
    r = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=20,
    )
    r.raise_for_status()
    hits = r.json().get("results", [])
    return hits[0] if hits else None


def navigate_to(nav_label: str, prefill_city: str | None = None):
    """Switch sidebar navigation safely via session state callback."""
    st.session_state["nav_page"] = nav_label
    if prefill_city:
        st.session_state["prefill_city"] = prefill_city


def format_iso_time(iso_str: str) -> str:
    if not iso_str:
        return "—"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%d %b · %H:%M")
    except ValueError:
        return iso_str


def render_home(df: pd.DataFrame):
    render_home_hero()

    # Quick launch actions
    q1, q2, q3, q4 = st.columns(4)
    q1.button(
        "🗓️ Plan AI Itinerary",
        width="stretch",
        type="primary",
        on_click=navigate_to,
        args=("🗓️ AI Itinerary Generator",),
    )
    q2.button(
        "💰 Estimate Trip Cost",
        width="stretch",
        on_click=navigate_to,
        args=("💰 Travel Expense Prediction",),
    )
    q3.button(
        "🗺️ Explore Maps & Places",
        width="stretch",
        on_click=navigate_to,
        args=("🗺️ Maps and Places",),
    )
    q4.button(
        "✈️ Search Live Flights",
        width="stretch",
        on_click=navigate_to,
        args=("✈️ Flight Search",),
    )

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)
    render_tourism_carousel(height=395)
    st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)

    # Top KPI strip
    dest_count = int(df["Destination"].nunique()) if not df.empty and "Destination" in df else 0
    model_count = len(list(MODELS.glob("*.joblib")))
    avg_days = (
        f"{df['Duration (days)'].dropna().mean():.1f} days"
        if not df.empty and "Duration (days)" in df
        else "—"
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_stat_card("Historical Trips", f"{len(df)}", "Curated travel records", "teal", delay_idx=0)
    with c2:
        render_stat_card("Destinations", f"{dest_count}", "Global cities & getaways", "coral", delay_idx=1)
    with c3:
        render_stat_card("Average Stay", avg_days, "Typical itinerary length", "amber", delay_idx=2)
    with c4:
        render_stat_card("ML Artifacts", f"{model_count}", "Ready cost & cluster models", "sage", delay_idx=3)

    # Featured destinations from dataset
    if not df.empty and "Destination" in df:
        render_section_heading(
            "Trending Destinations in Your Dataset",
            "Explore historical trip profiles and jump straight into planning or weather checks.",
        )
        summary = (
            df.dropna(subset=["Destination"])
            .groupby("Destination", as_index=False)
            .agg(
                trips=("Destination", "count"),
                avg_days=("Duration (days)", "mean"),
                avg_accom=("Accommodation cost", "mean"),
                avg_trans=("Transportation cost", "mean"),
            )
            .sort_values(["trips", "avg_accom"], ascending=[False, True])
            .head(6)
        )
        cols = st.columns(3)
        for idx, (_, row) in enumerate(summary.iterrows()):
            col = cols[idx % 3]
            with col:
                dest_name = str(row["Destination"])
                render_destination_card(
                    name=dest_name,
                    badge=f"{int(row['trips'])} trip{'s' if int(row['trips']) != 1 else ''}",
                    rows=[
                        ("Avg duration", f"{row['avg_days']:.1f} days" if pd.notna(row["avg_days"]) else "—"),
                        ("Avg stay cost", f"${row['avg_accom']:,.0f}" if pd.notna(row["avg_accom"]) else "—"),
                        ("Avg transport", f"${row['avg_trans']:,.0f}" if pd.notna(row["avg_trans"]) else "—"),
                    ],
                    badge_tone="teal" if idx % 2 == 0 else "coral",
                    delay_idx=idx,
                )
                b1, b2 = st.columns(2)
                b1.button(
                    "Plan trip",
                    key=f"home_plan_{idx}",
                    width="stretch",
                    on_click=navigate_to,
                    args=("🗓️ AI Itinerary Generator", dest_name),
                )
                b2.button(
                    "Weather",
                    key=f"home_weather_{idx}",
                    width="stretch",
                    on_click=navigate_to,
                    args=("🌦️ Weather Information", dest_name.split(",")[0].strip()),
                )

    render_section_heading(
        "Inside TravelWise Studio",
        "Everything you need from rough budget sizing to day-by-day local discovery.",
    )
    f1, f2, f3 = st.columns(3)
    with f1:
        render_feature_card(
            "📊",
            "ML Insights",
            "Expense & Cluster Intelligence",
            "Predict stay and transit costs, detect unusual spend patterns, and compare destination cost tiers.",
            delay_idx=0,
        )
    with f2:
        render_feature_card(
            "✨",
            "Gemini Concierge",
            "Itineraries, Packages & Replanning",
            "Generate tailored multi-day schedules, compare Economy–Premium packages, or adapt plans when weather shifts.",
            delay_idx=1,
        )
    with f3:
        render_feature_card(
            "🌍",
            "Live Travel APIs",
            "Weather, Maps & Flight Offers",
            "Check 7-day Open-Meteo forecasts, inspect nearby Wikipedia sights on an interactive map, and browse Duffel fares.",
            delay_idx=2,
        )

    render_callout(
        "Workspace Notes",
        "Pre-trained expense and clustering models are loaded from models/. Landmark image recognition stays disabled until the 50-class landmark_images dataset is supplied.",
        tone="info",
    )


def render_expense_prediction(df: pd.DataFrame):
    render_page_hero(
        "Cost Intelligence",
        "Travel Expense Prediction",
        "Estimate accommodation and transportation budgets from historical travel patterns.",
        "💰",
        tone="emerald",
        image_file="carousel_coastal.jpg",
    )
    if df.empty:
        st.error("Travel dataset missing. Put it in `data/`.")
        return

    left, right = st.columns([1.15, 1], gap="large")
    with left:
        with st.form("expense_form"):
            st.markdown("#### Configure Your Trip")
            destinations = sorted(df["Destination"].dropna().astype(str).unique())
            dest = st.selectbox("Destination", destinations)

            c1, c2 = st.columns(2)
            start = c1.date_input("Start date", date.today() + timedelta(days=30))
            end = c2.date_input("End date", start + timedelta(days=5))

            c1, c2 = st.columns(2)
            age = c1.number_input("Traveler age", 18, 100, 28)
            gender = c2.selectbox("Gender", sorted(df["Traveler gender"].dropna().astype(str).unique()))

            c1, c2 = st.columns(2)
            nat = c1.selectbox("Nationality", sorted(df["Traveler nationality"].dropna().astype(str).unique()))
            stay = c2.selectbox("Accommodation type", sorted(df["Accommodation type"].dropna().astype(str).unique()))

            transport = st.selectbox(
                "Transportation type",
                sorted(df["Transportation type"].dropna().astype(str).unique()),
            )
            go = st.form_submit_button("Predict travel expenses", width="stretch")

    with right:
        trip_days = (end - start).days
        st.markdown("#### Trip Snapshot & Estimate")
        render_destination_card(
            name=dest,
            badge=f"{max(trip_days, 0)} nights · {stay}",
            rows=[
                ("Travel window", f"{start:%d %b %Y} → {end:%d %b %Y}"),
                ("Transit mode", str(transport)),
                ("Traveler profile", f"{age} yrs · {gender} · {nat}"),
            ],
            badge_tone="teal",
            image_file=pick_destination_image(dest),
        )
        if go:
            if trip_days <= 0:
                st.error("End date must be after start date.")
            else:
                row = feature_row(dest, start, end, age, gender, nat, stay, transport)
                accom_model = load_artifact("accommodation_model.joblib")
                trans_model = load_artifact("transportation_model.joblib")
                if accom_model is None or trans_model is None:
                    st.warning("Models not trained yet. Run `python train_models.py`.")
                else:
                    p1 = max(0.0, float(accom_model.predict(row)[0]))
                    p2 = max(0.0, float(trans_model.predict(row)[0]))
                    total = p1 + p2
                    per_day = total / max(trip_days, 1)
                    accom_pct = (p1 / total * 100) if total > 0 else 50.0
                    trans_pct = 100.0 - accom_pct

                    m1, m2 = st.columns(2)
                    with m1:
                        render_stat_card("Accommodation", f"${p1:,.0f}", f"{stay} · {trip_days} nights", "teal", delay_idx=0)
                    with m2:
                        render_stat_card("Transportation", f"${p2:,.0f}", f"Via {transport}", "coral", delay_idx=1)

                    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)
                    m3, m4 = st.columns(2)
                    with m3:
                        render_stat_card("Combined Estimate", f"${total:,.0f}", f"Destination: {dest}", "sage", delay_idx=2)
                    with m4:
                        render_stat_card("Daily Pace", f"${per_day:,.0f} / day", f"{start:%d %b} → {end:%d %b}", "amber", delay_idx=3)

                    render_html(
                        f"""
                        <div class="tw-card" style="margin-top:0.8rem;">
                            <div style="display:flex;justify-content:space-between;font-size:0.84rem;font-weight:600;">
                                <span>Stay share ({accom_pct:.0f}%)</span>
                                <span>Transit share ({trans_pct:.0f}%)</span>
                            </div>
                            <div class="tw-split-track">
                                <div class="tw-split-accom" style="width:{accom_pct:.1f}%"></div>
                                <div class="tw-split-trans" style="width:{trans_pct:.1f}%"></div>
                            </div>
                            <div style="font-size:0.8rem;color:var(--tw-muted);">
                                Learned from historical records; treat as directional estimates rather than live quotes.
                            </div>
                        </div>
                        """
                    )
        else:
            render_callout(
                "Ready to calculate",
                "Adjust your destination, dates, and preferences on the left, then click Predict travel expenses to compute your stay & transit split.",
                tone="info",
            )


def render_destination_recommendation():
    render_page_hero(
        "Smart Discovery",
        "Similar Destination Recommendations",
        "Find destinations with comparable historical budgets, trip lengths, and traveler profiles.",
        "🧭",
        tone="sunset",
        image_file="carousel_bali.jpg",
    )
    bundle = load_artifact("destination_knn.joblib")
    if bundle is None:
        st.warning("Run `python train_models.py` first.")
        return

    profile = bundle["profile"]
    names = profile["Destination"].tolist()

    c1, c2 = st.columns([2, 1])
    chosen = c1.selectbox("Choose a destination you like", names)
    top_n = c2.slider("Number of matches", 3, min(8, max(3, len(names) - 1)), min(5, max(3, len(names) - 1)))

    if st.button("Recommend similar destinations", type="primary"):
        idx_pos = names.index(chosen)
        row = profile.drop(columns=["Destination"]).iloc[[idx_pos]].astype(float)
        z = bundle["scaler"].transform(row)
        dist, idx = bundle["neighbors"].kneighbors(z, n_neighbors=min(top_n + 1, len(profile)))

        base = profile.iloc[idx_pos]
        render_section_heading("Your Reference Destination", "Baseline metrics used for similarity matching.")
        render_destination_card(
            name=str(base["Destination"]),
            badge="Reference Profile",
            rows=[
                ("Avg accommodation", f"${base['accommodation_mean']:,.0f}"),
                ("Avg transportation", f"${base['transport_mean']:,.0f}"),
                ("Avg duration", f"{base['duration_mean']:.1f} days"),
                ("Trips recorded", f"{int(base['trip_count'])}"),
            ],
            badge_tone="sage",
        )

        out = profile.iloc[idx[0][1:]].copy()
        out["Similarity distance"] = dist[0][1:]

        render_section_heading("Closest Destination Matches", "Higher match % indicates a closer budget and duration profile.")
        cols = st.columns(3)
        for card_i, (_, match) in enumerate(out.iterrows()):
            dist_val = float(match["Similarity distance"])
            match_pct = int(round(100.0 / (1.0 + dist_val * 0.45)))
            with cols[card_i % 3]:
                render_destination_card(
                    name=str(match["Destination"]),
                    badge=f"Distance {dist_val:.2f}",
                    rows=[
                        ("Avg accommodation", f"${match['accommodation_mean']:,.0f}"),
                        ("Avg transportation", f"${match['transport_mean']:,.0f}"),
                        ("Avg duration", f"{match['duration_mean']:.1f} days"),
                        ("Trips recorded", f"{int(match['trip_count'])}"),
                    ],
                    badge_tone="teal" if card_i < 2 else "coral",
                    delay_idx=card_i,
                    match_pct=match_pct,
                )

        with st.expander("View full comparison table"):
            st.dataframe(out, hide_index=True, width="stretch")
        st.caption("Recommendations compare historical average costs, duration, and traveler age—not personal interests.")


def render_expense_anomaly():
    render_page_hero(
        "Budget Guard",
        "Expense Anomaly Detection",
        "Spot whether a trip budget sits within typical historical patterns or stands out as unusual.",
        "🔎",
        tone="gold",
        image_file="carousel_europe.jpg",
    )
    model = load_artifact("expense_anomaly.joblib")
    if model is None:
        st.warning("Run `python train_models.py` first.")
        return

    st.markdown("**Quick sample scenarios:**")
    presets = [
        ("🎒 Backpacker (4d)", 280.0, 140.0, 4),
        ("🏖️ Standard Holiday (5d)", 900.0, 500.0, 5),
        ("💎 Luxury Outlier (3d)", 4800.0, 2400.0, 3),
    ]
    pcols = st.columns(len(presets))
    auto_check = False
    for i, (label_txt, p_ac, p_tr, p_dur) in enumerate(presets):
        if pcols[i].button(label_txt, key=f"anom_preset_{i}", width="stretch"):
            st.session_state["anom_ac"] = p_ac
            st.session_state["anom_tr"] = p_tr
            st.session_state["anom_dur"] = p_dur
            auto_check = True

    with st.container(border=True):
        x1, x2, x3 = st.columns(3)
        ac = x1.number_input("Accommodation cost ($)", min_value=0.0, value=float(st.session_state.get("anom_ac", 900.0)), step=50.0)
        tr = x2.number_input("Transportation cost ($)", min_value=0.0, value=float(st.session_state.get("anom_tr", 500.0)), step=50.0)
        dur = x3.number_input("Trip duration (days)", min_value=1, value=int(st.session_state.get("anom_dur", 5)))
        check = st.button("Check expense pattern", type="primary") or auto_check

    if check:
        label = int(model.predict([[ac, tr, dur]])[0])
        score = float(model.decision_function([[ac, tr, dur]])[0])
        total = ac + tr
        per_day = total / max(dur, 1)
        accom_pct = (ac / total * 100) if total > 0 else 50.0
        trans_pct = 100.0 - accom_pct

        k1, k2, k3 = st.columns(3)
        with k1:
            render_stat_card("Total Budget", f"${total:,.0f}", f"{dur}-day itinerary", "teal", delay_idx=0)
        with k2:
            render_stat_card("Daily Average", f"${per_day:,.0f} / day", "Stay + transit combined", "amber", delay_idx=1)
        with k3:
            render_stat_card("Isolation Score", f"{score:.4f}", "Positive = closer to typical", "sage" if label == 1 else "coral", delay_idx=2)

        render_html(
            f"""
            <div class="tw-card" style="margin-top:0.75rem;">
                <div style="display:flex;justify-content:space-between;font-size:0.84rem;font-weight:600;">
                    <span>Accommodation ({accom_pct:.0f}%)</span>
                    <span>Transportation ({trans_pct:.0f}%)</span>
                </div>
                <div class="tw-split-track">
                    <div class="tw-split-accom" style="width:{accom_pct:.1f}%"></div>
                    <div class="tw-split-trans" style="width:{trans_pct:.1f}%"></div>
                </div>
            </div>
            """
        )

        if label == 1:
            render_callout(
                "Typical expense pattern",
                "This budget combination aligns well with historical trips of similar duration in the training data.",
                tone="ok",
            )
        else:
            render_callout(
                "Potentially unusual expense pattern detected",
                "Compared with historical trips of this length, your accommodation or transport spend stands out. Double-check quotes or trip duration—this is a statistical flag, not a fraud check.",
                tone="warn",
            )


def render_destination_clusters():
    render_page_hero(
        "Destination Segments",
        "Destination Cost Clusters",
        "Visualize how destinations group together by average accommodation, transit cost, and stay length.",
        "🧩",
        tone="indigo",
        image_file="carousel_kyoto.jpg",
    )
    bundle = load_artifact("destination_clusters.joblib")
    if bundle is None:
        st.warning("At least three destinations and trained artifacts are required. Run `train_models.py`.")
        return

    prof = bundle["profile"].sort_values("cluster").copy()
    prof["Cluster Label"] = prof["cluster"].apply(lambda c: f"Cluster {int(c)}")

    cluster_summary = (
        prof.groupby("Cluster Label", as_index=False)
        .agg(
            destinations=("Destination", "count"),
            avg_accom=("accommodation_mean", "mean"),
            avg_trans=("transport_mean", "mean"),
            avg_days=("duration_mean", "mean"),
        )
    )

    cols = st.columns(len(cluster_summary))
    accents = ["teal", "coral", "amber", "sage"]
    for idx, (_, row) in enumerate(cluster_summary.iterrows()):
        with cols[idx]:
            render_stat_card(
                row["Cluster Label"],
                f"{int(row['destinations'])} places",
                f"Stay ${row['avg_accom']:,.0f} · Transit ${row['avg_trans']:,.0f} · {row['avg_days']:.1f}d",
                accents[idx % len(accents)],
            )

    render_section_heading("Cost Landscape", "Hover any destination point to inspect its historical averages.")
    chart = (
        alt.Chart(prof)
        .mark_circle(opacity=0.85, stroke="#FFFFFF", strokeWidth=1.2)
        .encode(
            x=alt.X("accommodation_mean:Q", title="Avg Accommodation Cost ($)"),
            y=alt.Y("transport_mean:Q", title="Avg Transportation Cost ($)"),
            color=alt.Color(
                "Cluster Label:N",
                scale=alt.Scale(range=["#0F6E7A", "#D96B43", "#C98A2C", "#2E7D5B"]),
                legend=alt.Legend(title="Segment"),
            ),
            size=alt.Size("trip_count:Q", scale=alt.Scale(range=[80, 420]), legend=alt.Legend(title="Trips")),
            tooltip=[
                alt.Tooltip("Destination:N"),
                alt.Tooltip("Cluster Label:N", title="Cluster"),
                alt.Tooltip("accommodation_mean:Q", title="Avg Stay ($)", format=",.0f"),
                alt.Tooltip("transport_mean:Q", title="Avg Transit ($)", format=",.0f"),
                alt.Tooltip("duration_mean:Q", title="Avg Days", format=".1f"),
                alt.Tooltip("trip_count:Q", title="Trips"),
            ],
        )
        .properties(height=400)
        .interactive()
    )
    st.altair_chart(chart, width="stretch")

    selected_cluster = st.multiselect(
        "Filter table by cluster",
        options=sorted(prof["Cluster Label"].unique()),
        default=sorted(prof["Cluster Label"].unique()),
    )
    filtered = prof[prof["Cluster Label"].isin(selected_cluster)].drop(columns=["Cluster Label"])
    st.dataframe(filtered, hide_index=True, width="stretch")
    st.caption(
        "Clusters are based on historical average accommodation cost, transportation cost, trip duration, traveler age, and trip count."
    )


def render_ai_brief_output(title: str, content: str, filename: str):
    """Render AI-generated markdown inside a clean tourist brief frame with download."""
    st.markdown(
        f'<div class="tw-brief-header"><span>✦ {html.escape(title)}</span><span class="tw-pill">AI Draft</span></div>',
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.markdown(content)
        st.download_button(
            "Download brief (.md)",
            data=content,
            file_name=filename,
            mime="text/markdown",
        )


def render_ai_suite(page_key: str):
    default_city = st.session_state.pop("prefill_city", None)

    if page_key == "🗓️ AI Itinerary Generator":
        render_page_hero(
            "AI Travel Concierge",
            "AI Itinerary Generator",
            "Craft a balanced morning-to-evening plan tuned to your pace, budget tier, and interests.",
            "🗓️",
            tone="sunset",
            image_file="carousel_mysuru.jpg",
        )
        presets = [
            ("Mysuru · Heritage", "Mysuru, India", 3, "Comfort", "palaces, local filter coffee, silk markets", "carousel_mysuru.jpg", "teal"),
            ("Goa · Coastal", "Goa, India", 4, "Economy", "beaches, sunset forts, seafood shacks", "carousel_coastal.jpg", "coral"),
            ("Bali · Wellness", "Bali, Indonesia", 5, "Comfort", "rice terraces, temples, slow cafes", "carousel_bali.jpg", "sage"),
            ("Tokyo · City", "Tokyo, Japan", 5, "Premium", "neighborhood walks, ramen, museums", "carousel_kyoto.jpg", "teal"),
        ]
        pcols = st.columns(len(presets))
        for i, (label_text, p_city, p_days, p_budget, p_interests, p_img, p_tone) in enumerate(presets):
            with pcols[i]:
                render_destination_card(
                    name=label_text,
                    badge=f"{p_days}d · {p_budget}",
                    rows=[("Focus", p_interests.split(",")[0].strip().title())],
                    badge_tone=p_tone,
                    image_file=p_img,
                    delay_idx=i,
                )
                if st.button("Use mood", width="stretch", key=f"it_preset_{i}"):
                    st.session_state["it_city"] = p_city
                    st.session_state["it_days"] = p_days
                    st.session_state["it_budget"] = p_budget
                    st.session_state["it_interests"] = p_interests

        if default_city:
            st.session_state["it_city"] = default_city

        with st.form("itinerary_form"):
            c1, c2, c3 = st.columns([1.6, 0.7, 1])
            city = c1.text_input("Destination", st.session_state.get("it_city", "Mysuru, India"))
            days = c2.number_input("Days", 1, 30, int(st.session_state.get("it_days", 3)))
            budget_opts = ["Economy", "Comfort", "Premium"]
            cur_budget = st.session_state.get("it_budget", "Comfort")
            budget = c3.selectbox("Budget tier", budget_opts, index=budget_opts.index(cur_budget) if cur_budget in budget_opts else 1)
            interests = st.text_input("Interests & vibe", st.session_state.get("it_interests", "heritage, food, nature"))
            go = st.form_submit_button("Generate itinerary", width="stretch")

        if go:
            prompt = (
                f"Create a practical {days}-day itinerary for {city}. "
                f"Budget: {budget}. Interests: {interests}. "
                "Organize morning, afternoon and evening. Include local transit tips, "
                "estimated daily budget ranges, and clearly label estimates without claiming live availability."
            )
            with st.spinner("Crafting your personalized itinerary..."):
                st.session_state["last_itinerary"] = (city, gemini(prompt))

        if "last_itinerary" in st.session_state:
            out_city, out_text = st.session_state["last_itinerary"]
            render_ai_brief_output(f"{out_city} Itinerary", out_text, "travelwise_itinerary.md")

    elif page_key == "🧳 AI Travel Packages":
        render_page_hero(
            "Curated Tiers",
            "AI Travel Packages",
            "Compare Economy, Comfort, and Premium package blueprints for your group size.",
            "🧳",
            tone="teal",
            image_file="carousel_bali.jpg",
        )
        t1, t2, t3 = st.columns(3)
        with t1:
            render_destination_card(
                name="Economy Explorer",
                badge="Value Tier",
                rows=[("Stays", "Boutique hostels & guesthouses"), ("Transit", "Local rail, bus & shared rides")],
                badge_tone="sage",
                image_file="carousel_coastal.jpg",
                delay_idx=0,
            )
        with t2:
            render_destination_card(
                name="Comfort Retreat",
                badge="Most Popular",
                rows=[("Stays", "3–4★ design hotels & villas"), ("Transit", "Express trains & private cabs")],
                badge_tone="teal",
                image_file="carousel_bali.jpg",
                delay_idx=1,
            )
        with t3:
            render_destination_card(
                name="Premium Concierge",
                badge="Luxury Tier",
                rows=[("Stays", "5★ resorts & heritage suites"), ("Transit", "Chauffeur & direct flights")],
                badge_tone="coral",
                image_file="carousel_europe.jpg",
                delay_idx=2,
            )
        with st.form("packages_form"):
            c1, c2, c3 = st.columns([1.8, 0.8, 0.8])
            city = c1.text_input("Destination", default_city or "Goa, India")
            days = c2.number_input("Days", 1, 30, 4)
            people = c3.number_input("Travelers", 1, 20, 2)
            go = st.form_submit_button("Create package options", width="stretch")

        if go:
            prompt = (
                f"Create economy, comfort and premium travel packages for {people} "
                f"travellers visiting {city} for {days} days. Include accommodation "
                "style, transport, signature activities and indicative budget ranges. "
                "Clearly note that prices are estimates."
            )
            with st.spinner("Designing Economy, Comfort & Premium packages..."):
                st.session_state["last_packages"] = (city, gemini(prompt))

        if "last_packages" in st.session_state:
            out_city, out_text = st.session_state["last_packages"]
            render_ai_brief_output(f"{out_city} Package Tiers", out_text, "travelwise_packages.md")

    elif page_key == "💬 Travel Chatbot":
        render_page_hero(
            "Ask Anything",
            "TravelWise Chatbot",
            "Chat naturally about packing lists, neighborhood picks, local etiquette, and route ideas.",
            "💬",
            tone="indigo",
            image_file="carousel_kyoto.jpg",
        )
        if "chat_messages" not in st.session_state:
            st.session_state["chat_messages"] = []

        top_l, top_r = st.columns([4, 1])
        top_l.caption("Multi-turn assistant powered by Gemini. Responses avoid inventing live prices or availability.")
        if top_r.button("Clear chat", width="stretch"):
            st.session_state["chat_messages"] = []
            st.rerun()

        if not st.session_state["chat_messages"]:
            render_callout(
                "Your personal travel desk is open",
                "Ask about local food spots, neighborhood stays, visa/packing checklists, or multi-city transit pacing.",
                tone="info",
            )
            st.markdown("**Try a starter prompt:**")
            starters = [
                "Plan a relaxed 3-day weekend in Mysuru for food & heritage lovers.",
                "What should I pack for a 5-day beach & scooter trip to Goa?",
                "How should a first-time visitor split 5 days in Tokyo?",
            ]
            scols = st.columns(3)
            for i, s_text in enumerate(starters):
                if scols[i].button(s_text, key=f"starter_{i}", width="stretch"):
                    st.session_state["pending_chat_prompt"] = s_text
                    st.rerun()

        for msg in st.session_state["chat_messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        typed_q = st.chat_input("Ask a travel question...")
        question = typed_q or st.session_state.pop("pending_chat_prompt", None)

        if question:
            st.session_state["chat_messages"].append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            recent_turns = st.session_state["chat_messages"][-6:]
            convo_context = "\n".join(
                f"{'Traveler' if m['role'] == 'user' else 'TravelWise AI'}: {m['content']}"
                for m in recent_turns[:-1]
            )
            prompt = (
                "You are TravelWise AI, a helpful boutique travel concierge. "
                "Answer practically and concisely. Do not invent live prices, weather, availability, or bookings.\n"
                + (f"Recent conversation:\n{convo_context}\n" if convo_context else "")
                + f"Traveler: {question}"
            )
            with st.chat_message("assistant"):
                with st.spinner("TravelWise AI is thinking..."):
                    reply = gemini(prompt)
                st.markdown(reply)
            st.session_state["chat_messages"].append({"role": "assistant", "content": reply})

    else:
        render_page_hero(
            "Adaptive Planning",
            "Trip Replanning",
            "Pivot smoothly when rain, delays, or budget changes disrupt your original schedule.",
            "🔄",
            tone="sunset",
            image_file="carousel_mysuru.jpg",
        )
        scenarios = [
            ("🌧️ Sudden Rainstorm", "Heavy rain expected tomorrow; suggest cozy indoor museums, cafes & covered markets.", "Keep costs low"),
            ("🚆 Delayed Arrival", "Arriving 5 hours late; compress Day 1 into an easy evening walk and dinner.", "Minimize transit"),
            ("💸 Budget Trim", "Need to cut daily spending by 30% without losing signature sights.", "Prioritize free & low-cost spots"),
            ("☕ Slow Recovery Day", "Feeling tired mid-trip; swap intense sightseeing for a relaxed scenic day.", "Low walking effort"),
        ]
        sc_cols = st.columns(len(scenarios))
        for i, (sc_lbl, sc_issue, sc_const) in enumerate(scenarios):
            if sc_cols[i].button(sc_lbl, key=f"replan_sc_{i}", width="stretch"):
                st.session_state["rp_issue"] = sc_issue
                st.session_state["rp_const"] = sc_const

        with st.form("replan_form"):
            c1, c2 = st.columns(2)
            city = c1.text_input("Destination", default_city or "Mysuru")
            constraints = c2.text_input("Constraints", st.session_state.get("rp_const", "Keep costs low"))
            issue = st.text_area(
                "What changed?",
                st.session_state.get("rp_issue", "It may rain tomorrow; suggest indoor alternatives."),
                height=100,
            )
            go = st.form_submit_button("Replan trip", width="stretch")

        if go:
            prompt = (
                f"Replan a trip to {city}. Change: {issue}. Constraints: "
                f"{constraints}. Provide structured backup alternatives, and do not claim live weather "
                "or availability unless verified."
            )
            with st.spinner("Finding smooth backup options..."):
                st.session_state["last_replan"] = (city, gemini(prompt))

        if "last_replan" in st.session_state:
            out_city, out_text = st.session_state["last_replan"]
            render_ai_brief_output(f"{out_city} Backup Plan", out_text, "travelwise_replan.md")


def render_weather():
    render_page_hero(
        "Live Forecast",
        "Weather Information",
        "Check current conditions and 7-day temperature & rainfall outlooks via Open-Meteo.",
        "🌦️",
        tone="sky",
        image_file="carousel_coastal.jpg",
    )
    prefill = st.session_state.pop("prefill_city", None)
    if prefill:
        st.session_state["weather_city_input"] = prefill

    quick_cities = ["Mysuru", "Goa", "London", "Tokyo", "Bali"]
    qcols = st.columns(len(quick_cities))
    auto_fetch = False
    for i, qc in enumerate(quick_cities):
        if qcols[i].button(qc, key=f"w_quick_{qc}", width="stretch"):
            st.session_state["weather_city_input"] = qc
            auto_fetch = True

    c1, c2 = st.columns([3.2, 1])
    city = c1.text_input(
        "City name",
        value=st.session_state.get("weather_city_input", "Mysuru"),
        label_visibility="collapsed",
        placeholder="Enter a city (e.g. Mysuru, Lisbon, Kyoto)",
    )
    fetch = c2.button("Get weather", type="primary", width="stretch") or auto_fetch or bool(prefill)

    if fetch and city.strip():
        try:
            with st.spinner(f"Fetching forecast for {city}..."):
                p = geocode(city.strip())
                if not p:
                    st.error("City not found. Try a broader city name.")
                    return
                r = requests.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": p["latitude"],
                        "longitude": p["longitude"],
                        "current": [
                            "temperature_2m",
                            "relative_humidity_2m",
                            "apparent_temperature",
                            "precipitation",
                            "wind_speed_10m",
                        ],
                        "daily": ["temperature_2m_max", "temperature_2m_min", "precipitation_sum"],
                        "forecast_days": 7,
                        "timezone": "auto",
                    },
                    timeout=25,
                )
                r.raise_for_status()
                w = r.json()

            cur = w["current"]
            city_label = f"{p['name']}, {p.get('country', '')}".strip(", ")
            render_weather_hero(
                city_label=city_label,
                temp=float(cur["temperature_2m"]),
                feels_like=float(cur["apparent_temperature"]),
                humidity=float(cur["relative_humidity_2m"]),
                wind=float(cur["wind_speed_10m"]),
                precip=float(cur["precipitation"]),
            )

            daily = w["daily"]
            total_rain = sum(float(v) for v in daily["precipitation_sum"])
            avg_high = sum(float(v) for v in daily["temperature_2m_max"]) / max(len(daily["temperature_2m_max"]), 1)
            if total_rain >= 15:
                pack_tip = ("Rain-ready packing tip", "Expect wet spells this week—pack a compact umbrella, light rain shell, and quick-dry shoes.", "warn")
            elif avg_high >= 28:
                pack_tip = ("Warm-weather packing tip", "Sunny & warm week ahead—bring breathable cotton/linen layers, sunglasses, and SPF.", "ok")
            else:
                pack_tip = ("Mild-weather packing tip", "Comfortable sightseeing temperatures—pack light layers and a sweater for breezy evenings.", "info")
            render_callout(*pack_tip)

            render_section_heading("7-Day Outlook", "Daily highs, lows, and expected rainfall.")
            day_cols = st.columns(len(daily["time"]))
            for i, d_str in enumerate(daily["time"]):
                dt = datetime.strptime(d_str, "%Y-%m-%d")
                with day_cols[i]:
                    render_weather_day_card(
                        day_name=dt.strftime("%a"),
                        date_str=dt.strftime("%d %b"),
                        tmax=float(daily["temperature_2m_max"][i]),
                        tmin=float(daily["temperature_2m_min"][i]),
                        rain_mm=float(daily["precipitation_sum"][i]),
                        delay_idx=i,
                    )

            forecast_df = pd.DataFrame(
                {
                    "Date": daily["time"],
                    "Max °C": daily["temperature_2m_max"],
                    "Min °C": daily["temperature_2m_min"],
                    "Rain mm": daily["precipitation_sum"],
                }
            )
            melted = forecast_df.melt(
                id_vars=["Date"],
                value_vars=["Max °C", "Min °C"],
                var_name="Metric",
                value_name="Temp (°C)",
            )
            temp_chart = (
                alt.Chart(melted)
                .mark_line(point=True, strokeWidth=2.5)
                .encode(
                    x=alt.X("Date:N", title="Date"),
                    y=alt.Y("Temp (°C):Q", title="Temperature (°C)"),
                    color=alt.Color("Metric:N", scale=alt.Scale(range=["#D96B43", "#0F6E7A"])),
                    tooltip=["Date:N", "Metric:N", "Temp (°C):Q"],
                )
                .properties(height=250)
            )
            st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
            st.altair_chart(temp_chart, width="stretch")

            with st.expander("View daily forecast table"):
                st.dataframe(forecast_df, hide_index=True, width="stretch")
        except Exception as e:
            st.error(f"Weather service error: {e}")


def _select_map_city(city_name: str):
    st.session_state["map_city_input"] = city_name
    st.session_state["map_trigger_search"] = True


def render_maps_places():
    render_page_hero(
        "Local Discovery",
        "Maps and Places",
        "Explore nearby landmarks and points of interest within 10 km on an interactive map.",
        "🗺️",
        tone="emerald",
        image_file="carousel_europe.jpg",
    )
    if "map_city_input" not in st.session_state:
        st.session_state["map_city_input"] = "Mysuru"

    quick_places = ["Mysuru", "Paris", "Kyoto", "London", "Jaipur"]
    pcols = st.columns(len(quick_places))
    for i, qp in enumerate(quick_places):
        pcols[i].button(
            qp,
            key=f"map_quick_{qp}",
            width="stretch",
            on_click=_select_map_city,
            args=(qp,),
        )

    c1, c2 = st.columns([3.2, 1])
    city = c1.text_input(
        "Destination",
        key="map_city_input",
        label_visibility="collapsed",
        placeholder="Enter a city or destination",
    )
    auto_search = st.session_state.pop("map_trigger_search", False)
    find = c2.button("Find places", type="primary", width="stretch") or auto_search

    if find and city.strip():
        try:
            with st.spinner(f"Scanning nearby highlights for {city}..."):
                p = geocode(city.strip())
                if not p:
                    st.session_state.pop("maps_places_result", None)
                    st.error("Destination not found.")
                else:
                    params = {
                        "action": "query",
                        "list": "geosearch",
                        "gscoord": f"{p['latitude']}|{p['longitude']}",
                        "gsradius": 10000,
                        "gsnamespace": 0,
                        "gslimit": 50,
                        "format": "json",
                    }
                    r = requests.get(
                        "https://en.wikipedia.org/w/api.php",
                        params=params,
                        headers={"User-Agent": "TravelWiseAI/1.0 (educational app)"},
                        timeout=25,
                    )
                    r.raise_for_status()
                    hits = r.json().get("query", {}).get("geosearch", [])
                    if not hits:
                        st.session_state.pop("maps_places_result", None)
                        st.info("No Wikipedia geosearch results for this area.")
                    else:
                        st.session_state["maps_places_result"] = {"place": p, "hits": hits}
        except Exception as e:
            st.error(f"Places search failed: {e}")

    saved = st.session_state.get("maps_places_result")
    if saved:
        p = saved["place"]
        places = pd.DataFrame(saved["hits"])

        k1, k2, k3 = st.columns(3)
        with k1:
            render_stat_card("Location", f"{p['name']}", p.get("country", ""), "teal")
        with k2:
            render_stat_card("Places Found", f"{len(places)}", "Within 10 km radius", "coral")
        with k3:
            render_stat_card("Coordinates", f"{p['latitude']:.2f}, {p['longitude']:.2f}", "Center pin", "amber")

        st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)
        map_col, list_col = st.columns([1.35, 1], gap="large")

        with map_col:
            try:
                import folium
                from streamlit_folium import st_folium

                m = folium.Map(
                    location=[p["latitude"], p["longitude"]],
                    zoom_start=12,
                    tiles="OpenStreetMap",
                )
                folium.Marker(
                    [p["latitude"], p["longitude"]],
                    tooltip=f"📍 {p['name']} (Center)",
                    icon=folium.Icon(color="darkred", icon="star"),
                ).add_to(m)
                for _, row in places.iterrows():
                    folium.Marker(
                        [row.lat, row.lon],
                        tooltip=f"{row.title} ({int(row.dist)} m)",
                        icon=folium.Icon(color="cadetblue", icon="info-sign"),
                    ).add_to(m)
                st_folium(
                    m,
                    key=f"folium_map_{p['latitude']:.4f}_{p['longitude']:.4f}",
                    returned_objects=[],
                    use_container_width=True,
                    height=490,
                )
            except ImportError:
                st.info("Install `folium` and `streamlit-folium` for the interactive map.")

        with list_col:
            st.markdown("#### Nearby Highlights")
            with st.container(height=450):
                for _, row in places.head(20).iterrows():
                    dist_val = float(row["dist"])
                    dist_txt = f"{dist_val:.0f} m" if dist_val < 1000 else f"{dist_val / 1000:.1f} km"
                    pill_tone = "sage" if dist_val < 1000 else ("teal" if dist_val < 3500 else "coral")
                    wiki_url = f"https://en.wikipedia.org/wiki/{quote(str(row['title']).replace(' ', '_'))}"
                    render_html(
                        f"""
                        <div class="tw-card" style="padding:0.75rem 0.95rem;margin-bottom:0.5rem;">
                            <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
                                <a href="{wiki_url}" target="_blank" style="font-weight:700;color:var(--tw-teal-deep);text-decoration:none;">
                                    {html.escape(str(row['title']))} ↗
                                </a>
                                <span class="tw-pill {pill_tone}">{html.escape(dist_txt)}</span>
                            </div>
                        </div>
                        """
                    )

        with st.expander("View all places table"):
            st.dataframe(places[["title", "lat", "lon", "dist"]], hide_index=True, width="stretch")


def render_flight_search():
    render_page_hero(
        "Live Fares · Duffel Test Mode",
        "Flight Search",
        "Look up live sample flight offers using 3-letter IATA airport codes.",
        "✈️",
        tone="sky",
        image_file="carousel_coastal.jpg",
    )
    routes = [("BLR", "DEL"), ("DEL", "BOM"), ("BLR", "GOI"), ("LHR", "JFK")]
    rcols = st.columns(len(routes))
    for i, (ro, rd) in enumerate(routes):
        if rcols[i].button(f"{ro} → {rd}", key=f"route_{ro}_{rd}", width="stretch"):
            st.session_state["fl_origin"] = ro
            st.session_state["fl_dest"] = rd

    with st.form("flight_search_form"):
        c1, c2, c3, c4 = st.columns([1, 1, 1.2, 0.8])
        origin = c1.text_input("Origin (IATA)", st.session_state.get("fl_origin", "BLR")).strip().upper()
        dest = c2.text_input("Destination (IATA)", st.session_state.get("fl_dest", "DEL")).strip().upper()
        dep = c3.date_input(
            "Departure date",
            date.today() + timedelta(days=30),
            min_value=date.today() + timedelta(days=1),
        )
        pax = c4.number_input("Passengers", 1, 9, 1)
        search = st.form_submit_button("Search flights", width="stretch")

    render_route_banner(origin, dest, dep.strftime("%d %b %Y"), int(pax))

    if search:
        token = os.getenv("DUFFEL_API_TOKEN")
        if not token:
            st.error(
                "Duffel is not configured. Add `DUFFEL_API_TOKEN` "
                "to the project-root `.env` file and restart Streamlit."
            )
            return
        if len(origin) != 3 or len(dest) != 3:
            st.error("Use 3-letter airport codes (e.g., BLR, DEL, LHR).")
            return

        try:
            with st.spinner(f"Searching test fares for {origin} → {dest}..."):
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Duffel-Version": "v2",
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                }
                payload = {
                    "data": {
                        "slices": [
                            {
                                "origin": origin,
                                "destination": dest,
                                "departure_date": dep.isoformat(),
                            }
                        ],
                        "passengers": [{"type": "adult"} for _ in range(int(pax))],
                        "cabin_class": "economy",
                    }
                }
                r = requests.post(
                    "https://api.duffel.com/air/offer_requests",
                    headers=headers,
                    json=payload,
                    timeout=45,
                )
                r.raise_for_status()
                oid = r.json()["data"]["id"]

                rr = requests.get(
                    "https://api.duffel.com/air/offers",
                    headers=headers,
                    params={"offer_request_id": oid, "limit": 50},
                    timeout=45,
                )
                rr.raise_for_status()
                offers = rr.json().get("data", [])

            rows = []
            for o in offers:
                segments = o.get("slices", [{}])[0].get("segments", [])
                rows.append(
                    {
                        "Airline": (
                            segments[0].get("operating_carrier", {}).get("name", "Unknown")
                            if segments
                            else "Unknown"
                        ),
                        "Departure": segments[0].get("departing_at", "") if segments else "",
                        "Arrival": segments[-1].get("arriving_at", "") if segments else "",
                        "Stops": max(len(segments) - 1, 0),
                        "Price": o.get("total_amount"),
                        "Currency": o.get("total_currency"),
                    }
                )

            if not rows:
                st.info(
                    "No offers returned. Try another route or date. "
                    "Duffel test results are not guaranteed bookable fares."
                )
                return

            offers_df = pd.DataFrame(rows)
            offers_df["_price_num"] = pd.to_numeric(offers_df["Price"], errors="coerce")
            offers_df = offers_df.sort_values("_price_num", na_position="last")

            st.success(f"Found {len(offers_df)} flight offers for {origin} → {dest}.")

            tab_cards, tab_table = st.tabs(["🎫 Boarding Pass View", "📋 Full Offers Table"])
            with tab_cards:
                for f_idx, (_, frow) in enumerate(offers_df.head(12).iterrows()):
                    render_flight_card(
                        airline=str(frow["Airline"]),
                        origin=origin,
                        dest=dest,
                        dep_time=format_iso_time(str(frow["Departure"])),
                        arr_time=format_iso_time(str(frow["Arrival"])),
                        stops=int(frow["Stops"]),
                        price=str(frow["Price"]),
                        currency=str(frow["Currency"]),
                        delay_idx=f_idx,
                    )
                if len(offers_df) > 12:
                    st.caption(f"Showing top 12 lowest-priced offers out of {len(offers_df)}. Switch to the Full Offers Table tab to view all.")
            with tab_table:
                st.dataframe(offers_df.drop(columns=["_price_num"]), hide_index=True, width="stretch")

        except requests.exceptions.HTTPError as e:
            response = e.response
            if response is not None:
                try:
                    details = response.json()
                except ValueError:
                    details = response.text
                st.error(f"Duffel API error ({response.status_code}): {details}")
            else:
                st.error(f"Duffel request failed: {e}")
        except requests.exceptions.RequestException as e:
            st.error(f"Duffel connection failed: {e}")
        except Exception as e:
            st.error(f"Flight search error: {e}")


def logout_user():
    """Clear the active traveler session and return to the login portal."""
    for key in (
        "auth_user",
        "show_intro_splash",
        "chat_messages",
        "last_itinerary",
        "last_packages",
        "last_replan",
        "prefill_city",
        "maps_places_result",
        "map_trigger_search",
    ):
        st.session_state.pop(key, None)
    st.session_state["nav_page"] = NAV_OPTIONS[0]
    st.session_state["auth_notice"] = "You have been securely logged out. Sign in anytime to continue planning."


def dismiss_splash():
    """Skip the post-login splash animation and enter Home immediately."""
    st.session_state["show_intro_splash"] = False


def complete_login(user: dict):
    """Store authenticated user session and trigger the onboarding splash transition."""
    st.session_state["auth_user"] = user
    st.session_state["nav_page"] = NAV_OPTIONS[0]
    st.session_state["show_intro_splash"] = True
    st.rerun()


def render_auth_gate():
    """Render the professional tourist Sign In / Create Account portal."""
    with st.sidebar:
        render_sidebar_brand()
        render_callout(
            "Traveler Access",
            "Sign in or create a free account to open the full TravelWise studio.",
            tone="info",
        )
        st.caption("Demo login: `demo@travelwise.ai`")

    notice = st.session_state.pop("auth_notice", None)
    if notice:
        st.success(notice)

    left, right = st.columns([1.1, 1], gap="large")
    with left:
        render_auth_showcase()

    with right:
        render_page_hero(
            "Member Portal",
            "Welcome Back, Traveler",
            "Access your personalized budget studio, AI concierge, and trip tools.",
            "🔐",
            tone="teal",
        )
        tab_login, tab_signup = st.tabs(["🔐 Sign In", "✨ Create Account"])

        with tab_login:
            with st.form("login_form"):
                login_email = st.text_input("Email address", placeholder="you@example.com")
                login_pass = st.text_input("Password", type="password", placeholder="Enter your password")
                login_submit = st.form_submit_button("Sign In", width="stretch")

            if login_submit:
                ok, msg, user = authenticate_user(login_email, login_pass)
                if ok and user:
                    complete_login(user)
                else:
                    st.error(msg)

            st.markdown("<div style='height:0.35rem'></div>", unsafe_allow_html=True)
            if st.button("✨ Try Instant Demo Account", key="demo_login_btn", width="stretch"):
                ok, msg, user = authenticate_user("demo@travelwise.ai", "TravelWise2026!")
                if ok and user:
                    complete_login(user)
                else:
                    st.error(msg)

        with tab_signup:
            with st.form("signup_form"):
                s_name = st.text_input("Full name", placeholder="e.g. Priya Sharma")
                c1, c2 = st.columns([1.35, 1])
                s_email = c1.text_input("Email address", placeholder="priya@example.com")
                s_city = c2.text_input("Home city", value="Mysuru")
                c3, c4 = st.columns(2)
                s_pass = c3.text_input("Password (min 6 chars)", type="password")
                s_confirm = c4.text_input("Confirm password", type="password")
                signup_submit = st.form_submit_button("Create Account & Enter", width="stretch")

            if signup_submit:
                ok, msg, user = register_user(
                    full_name=s_name,
                    email=s_email,
                    password=s_pass,
                    confirm_password=s_confirm,
                    home_city=s_city,
                )
                if ok and user:
                    complete_login(user)
                else:
                    st.error(msg)


def render_account_page(user: dict):
    """Render the Traveler Profile, Preferences & Logout page."""
    render_page_hero(
        "Traveler Account",
        "Profile & Session",
        "Manage your travel preferences or securely sign out of your current session.",
        "👤",
        tone="teal",
        image_file="carousel_europe.jpg",
    )
    render_passport_card(user)

    left, right = st.columns([1.25, 1], gap="large")
    with left:
        with st.form("profile_update_form"):
            st.markdown("#### Update Traveler Profile")
            p_name = st.text_input("Full name", value=user.get("full_name", ""))
            p_city = st.text_input("Home city", value=user.get("home_city", "Mysuru"))
            save_profile = st.form_submit_button("Save profile changes", width="stretch")

        if save_profile:
            ok, msg, updated = update_user_profile(
                user_id=int(user["id"]),
                full_name=p_name,
                home_city=p_city,
            )
            if ok and updated:
                st.session_state["auth_user"] = updated
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with right:
        render_callout(
            "Session Security",
            "Your account credentials are stored locally in SQLite with PBKDF2-HMAC-SHA256 salted password hashing.",
            tone="ok",
        )
        with st.container(border=True):
            st.markdown("#### Ready to leave?")
            st.write("Logging out clears your active session and returns you to the TravelWise Sign In screen.")
            st.button(
                "🚪 Log Out of TravelWise AI",
                type="primary",
                width="stretch",
                key="account_logout_btn",
                on_click=logout_user,
            )


# Main app execution
init_auth_db()
df = load_data() if DATA.exists() else pd.DataFrame()
if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = NAV_OPTIONS[0]

auth_user = st.session_state.get("auth_user")

if auth_user is None:
    render_auth_gate()
elif st.session_state.get("show_intro_splash", False):
    with st.sidebar:
        render_sidebar_brand()
        render_sidebar_user_card(auth_user)
        st.caption("Boarding your TravelWise studio...")
    render_intro_splash(auth_user, height=580)
    _, skip_col, _ = st.columns([2, 1, 2])
    skip_col.button(
        "Enter Home Now →",
        key="skip_splash_btn",
        width="stretch",
        on_click=dismiss_splash,
    )
    time.sleep(3.9)
    st.session_state["show_intro_splash"] = False
    st.rerun()
else:
    with st.sidebar:
        render_sidebar_brand()
        render_sidebar_user_card(auth_user)
        st.button(
            "🚪 Log Out",
            key="sidebar_logout_btn",
            width="stretch",
            on_click=logout_user,
        )
        page = st.radio("Explore Workspace", NAV_OPTIONS, key="nav_page")

        gemini_ok = bool(os.getenv("GEMINI_API_KEY"))
        duffel_ok = bool(os.getenv("DUFFEL_API_TOKEN"))
        models_ok = (MODELS / "accommodation_model.joblib").exists()

        render_html(
            f"""
            <div class="tw-status-grid">
                <span class="tw-status-pill"><span class="{'tw-dot-ok' if models_ok else 'tw-dot-warn'}"></span>ML Models</span>
                <span class="tw-status-pill"><span class="{'tw-dot-ok' if gemini_ok else 'tw-dot-warn'}"></span>Gemini AI</span>
                <span class="tw-status-pill"><span class="{'tw-dot-ok' if duffel_ok else 'tw-dot-warn'}"></span>Duffel API</span>
            </div>
            """
        )
        st.caption("Academic prototype · verify provider details before booking.")

    if page == "🏠 Home":
        render_home(df)
    elif page == "💰 Travel Expense Prediction":
        render_expense_prediction(df)
    elif page == "🧭 Destination Recommendation":
        render_destination_recommendation()
    elif page == "🔎 Expense Anomaly Detection":
        render_expense_anomaly()
    elif page == "🧩 Destination Clusters":
        render_destination_clusters()
    elif page in {
        "🗓️ AI Itinerary Generator",
        "🧳 AI Travel Packages",
        "💬 Travel Chatbot",
        "🔄 Trip Replanning",
    }:
        render_ai_suite(page)
    elif page == "🌦️ Weather Information":
        render_weather()
    elif page == "🗺️ Maps and Places":
        render_maps_places()
    elif page == "✈️ Flight Search":
        render_flight_search()
    elif page == "👤 Account & Logout":
        render_account_page(auth_user)

render_html(
    """
    <div class="tw-footer">
        <span><strong>TravelWise AI</strong> · Boutique Travel Studio</span>
        <span>Predictions are historical-data estimates; confirm live prices &amp; schedules with providers.</span>
    </div>
    """
)
