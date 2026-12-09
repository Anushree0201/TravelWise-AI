"""Reusable tourist-editorial theme, CSS animations, image carousel, and HTML cards for TravelWise AI."""

import base64
import html
import json
from pathlib import Path

import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

DESTINATION_IMAGE_MAP = {
    "bali": "carousel_bali.jpg",
    "ubud": "carousel_bali.jpg",
    "phuket": "carousel_coastal.jpg",
    "goa": "carousel_coastal.jpg",
    "cancun": "carousel_coastal.jpg",
    "santorini": "carousel_coastal.jpg",
    "hawaii": "carousel_coastal.jpg",
    "rio": "carousel_coastal.jpg",
    "sydney": "carousel_coastal.jpg",
    "cape town": "carousel_coastal.jpg",
    "tokyo": "carousel_kyoto.jpg",
    "kyoto": "carousel_kyoto.jpg",
    "bangkok": "carousel_kyoto.jpg",
    "seoul": "carousel_kyoto.jpg",
    "singapore": "carousel_kyoto.jpg",
    "mysuru": "carousel_mysuru.jpg",
    "mysore": "carousel_mysuru.jpg",
    "jaipur": "carousel_mysuru.jpg",
    "dubai": "carousel_mysuru.jpg",
    "marrakech": "carousel_mysuru.jpg",
    "cairo": "carousel_mysuru.jpg",
    "london": "carousel_europe.jpg",
    "paris": "carousel_europe.jpg",
    "rome": "carousel_europe.jpg",
    "amsterdam": "carousel_europe.jpg",
    "barcelona": "carousel_europe.jpg",
    "new york": "carousel_europe.jpg",
}

CAROUSEL_SLIDES = [
    {
        "file": "carousel_coastal.jpg",
        "eyebrow": "✦ Sunlit Coastal Escapes",
        "title": "Mediterranean Cliffs & Turquoise Lagoons",
        "subtitle": "Compare beach stays, seaside transit budgets, and 7-day coastal weather before you pack.",
        "tag": "Goa · Phuket · Santorini",
    },
    {
        "file": "carousel_bali.jpg",
        "eyebrow": "✦ Tropical Retreats",
        "title": "Bali Emerald Terraces & Private Villas",
        "subtitle": "Craft slow-paced wellness itineraries and discover similarly priced island escapes.",
        "tag": "Bali · Ubud · Tropics",
    },
    {
        "file": "carousel_kyoto.jpg",
        "eyebrow": "✦ Heritage & Lantern Walks",
        "title": "Kyoto Twilight Streets & Historic Temples",
        "subtitle": "Generate hour-by-hour cultural routes and spot nearby landmarks on the interactive map.",
        "tag": "Kyoto · Tokyo · East Asia",
    },
    {
        "file": "carousel_mysuru.jpg",
        "eyebrow": "✦ Royal Palaces & Markets",
        "title": "Mysuru Golden Arches & Spice Trails",
        "subtitle": "Blend heritage sightseeing with local food walks and adaptive rainy-day backup plans.",
        "tag": "Mysuru · Jaipur · Heritage",
    },
    {
        "file": "carousel_europe.jpg",
        "eyebrow": "✦ Classic Riverfront Cities",
        "title": "London & Paris Sunset Promenades",
        "subtitle": "Benchmark city-break flight fares, hotel spend patterns, and multi-tier travel packages.",
        "tag": "Paris · London · Amsterdam",
    },
]


@st.cache_data
def load_asset_data_uri(filename: str) -> str:
    """Load an image from assets/ as a base64 JPEG data URI."""
    path = ASSETS_DIR / filename
    if not path.exists():
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def pick_destination_image(destination: str) -> str:
    """Select the best-matching scenic image file for a destination string."""
    lower = destination.lower()
    for keyword, filename in DESTINATION_IMAGE_MAP.items():
        if keyword in lower:
            return filename
    fallback_cycle = [
        "carousel_coastal.jpg",
        "carousel_europe.jpg",
        "carousel_bali.jpg",
        "carousel_kyoto.jpg",
        "carousel_mysuru.jpg",
    ]
    idx = sum(ord(ch) for ch in lower) % len(fallback_cycle)
    return fallback_cycle[idx]


THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --tw-bg: #FAF7F2;
    --tw-cream: #F2ECE1;
    --tw-surface: #FFFFFF;
    --tw-teal: #0F6E7A;
    --tw-teal-deep: #094952;
    --tw-teal-soft: #E5F3F5;
    --tw-coral: #D96B43;
    --tw-coral-soft: #FDF0EA;
    --tw-amber: #C98A2C;
    --tw-sage: #2E7D5B;
    --tw-sage-soft: #EAF5EF;
    --tw-ink: #18232E;
    --tw-muted: #5A6875;
    --tw-border: rgba(15, 110, 122, 0.14);
    --tw-shadow: 0 10px 30px rgba(20, 42, 54, 0.06);
    --tw-shadow-hover: 0 18px 40px rgba(15, 110, 122, 0.16);
}

@keyframes twFadeSlideUp {
    0% {
        opacity: 0;
        transform: translateY(18px) scale(0.985);
    }
    100% {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

@keyframes twFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
}

@keyframes twGlowPulse {
    0%, 100% { opacity: 0.45; transform: scale(1); }
    50% { opacity: 0.78; transform: scale(1.08); }
}

@keyframes twShimmerBar {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--tw-ink);
}

.stApp {
    background:
        radial-gradient(circle at 92% 4%, rgba(217, 107, 67, 0.09), transparent 28%),
        radial-gradient(circle at 8% 12%, rgba(15, 110, 122, 0.09), transparent 32%),
        var(--tw-bg);
}

header[data-testid="stHeader"] {
    background: rgba(250, 247, 242, 0.72);
    backdrop-filter: blur(10px);
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1220px;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F5EFE6 0%, #EDE4D6 100%);
    border-right: 1px solid var(--tw-border);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.4rem;
}

.tw-brand {
    background: linear-gradient(135deg, #094952 0%, #0F6E7A 58%, #1B8793 100%);
    background-size: 160% 160%;
    animation: twShimmerBar 9s ease infinite;
    color: #FFFFFF;
    padding: 1.05rem 1.1rem;
    border-radius: 18px;
    margin-bottom: 1rem;
    box-shadow: 0 10px 24px rgba(15, 110, 122, 0.22);
}

.tw-brand-eyebrow {
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    opacity: 0.84;
    font-weight: 700;
    margin-bottom: 0.25rem;
}

.tw-brand-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.42rem;
    font-weight: 700;
    line-height: 1.15;
    margin: 0;
}

.tw-brand-sub {
    font-size: 0.80rem;
    opacity: 0.90;
    margin-top: 0.3rem;
}

/* Sidebar radio navigation pills */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.28rem;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255, 255, 255, 0.58);
    border: 1px solid rgba(15, 110, 122, 0.08);
    border-radius: 12px;
    padding: 0.45rem 0.75rem;
    margin: 0;
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), background 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    cursor: pointer;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #FFFFFF;
    border-color: rgba(15, 110, 122, 0.28);
    transform: translateX(4px);
    box-shadow: 0 4px 12px rgba(15, 110, 122, 0.08);
}

section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: #FFFFFF;
    border-color: var(--tw-teal);
    box-shadow: 0 5px 15px rgba(15, 110, 122, 0.14);
    font-weight: 700;
    color: var(--tw-teal-deep);
}

/* Sidebar status pills */
.tw-status-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-top: 0.6rem;
}

.tw-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.74rem;
    font-weight: 600;
    padding: 0.28rem 0.6rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.85);
    border: 1px solid var(--tw-border);
    color: var(--tw-ink);
}

.tw-dot-ok {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--tw-sage);
    display: inline-block;
    box-shadow: 0 0 0 3px rgba(46, 125, 91, 0.16);
}

.tw-dot-warn {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--tw-amber);
    display: inline-block;
}

/* Editorial Hero Banner */
.tw-hero {
    position: relative;
    overflow: hidden;
    border-radius: 24px;
    padding: 2.1rem 2.35rem;
    background: linear-gradient(125deg, #083E46 0%, #0F6E7A 52%, #D96B43 135%);
    background-size: 140% 140%;
    animation: twFadeSlideUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both, twShimmerBar 14s ease infinite;
    color: #FFFFFF;
    box-shadow: 0 18px 42px rgba(9, 73, 82, 0.22);
    margin-bottom: 1.15rem;
}

.tw-hero::after {
    content: "";
    position: absolute;
    right: -50px;
    top: -50px;
    width: 260px;
    height: 260px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0) 70%);
    animation: twGlowPulse 6s ease-in-out infinite;
    pointer-events: none;
}

.tw-hero-badge {
    display: inline-block;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.35rem 0.8rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    backdrop-filter: blur(6px);
    margin-bottom: 0.85rem;
}

.tw-hero h1 {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 2.45rem;
    line-height: 1.12;
    font-weight: 700;
    margin: 0 0 0.6rem 0;
    color: #FFFFFF;
}

.tw-hero p {
    font-size: 1rem;
    line-height: 1.55;
    max-width: 680px;
    opacity: 0.93;
    margin: 0;
}

/* Inner Page Banner — Vibrant Tourism Themes */
.tw-page-hero {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    padding: 1.55rem 1.85rem;
    background: linear-gradient(125deg, #094952 0%, #0F6E7A 58%, #2894A1 100%);
    color: #FFFFFF;
    box-shadow: 0 14px 34px rgba(12, 62, 74, 0.18);
    margin-bottom: 1.35rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.25rem;
    animation: twFadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.tw-page-hero.sunset {
    background: linear-gradient(125deg, #8B2F23 0%, #D96B43 55%, #E89D54 100%);
    box-shadow: 0 14px 34px rgba(176, 75, 42, 0.22);
}

.tw-page-hero.emerald {
    background: linear-gradient(125deg, #0F4C46 0%, #1C7C6B 58%, #41A68E 100%);
    box-shadow: 0 14px 34px rgba(21, 98, 84, 0.20);
}

.tw-page-hero.sky {
    background: linear-gradient(125deg, #0D3B66 0%, #166FA1 58%, #3FA7D6 100%);
    box-shadow: 0 14px 34px rgba(16, 84, 130, 0.22);
}

.tw-page-hero.indigo {
    background: linear-gradient(125deg, #252B5B 0%, #3E4A89 55%, #0F6E7A 105%);
    box-shadow: 0 14px 34px rgba(37, 43, 91, 0.22);
}

.tw-page-hero.gold {
    background: linear-gradient(125deg, #6A4414 0%, #B87924 55%, #D96B43 105%);
    box-shadow: 0 14px 34px rgba(154, 98, 28, 0.22);
}

.tw-page-hero::after {
    content: "";
    position: absolute;
    right: -45px;
    top: -45px;
    width: 210px;
    height: 210px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0) 70%);
    pointer-events: none;
}

.tw-page-eyebrow {
    display: inline-block;
    font-size: 0.70rem;
    font-weight: 700;
    letter-spacing: 0.10em;
    text-transform: uppercase;
    color: #FFF4E6;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    padding: 0.24rem 0.68rem;
    border-radius: 999px;
    margin-bottom: 0.45rem;
}

.tw-page-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.98rem;
    font-weight: 700;
    line-height: 1.15;
    color: #FFFFFF;
    margin: 0 0 0.35rem 0;
}

.tw-page-sub {
    font-size: 0.95rem;
    color: rgba(255, 255, 255, 0.90);
    margin: 0;
    max-width: 680px;
}

.tw-page-icon {
    font-size: 2.2rem;
    width: 66px;
    height: 66px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.30);
    backdrop-filter: blur(8px);
    animation: twFloat 4s ease-in-out infinite;
    z-index: 2;
}

.tw-page-thumb {
    width: 148px;
    height: 92px;
    border-radius: 16px;
    object-fit: cover;
    flex-shrink: 0;
    border: 2px solid rgba(255, 255, 255, 0.48);
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.22);
    z-index: 2;
}

/* Section Heading */
.tw-section-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.38rem;
    font-weight: 700;
    color: var(--tw-ink);
    margin: 1.15rem 0 0.2rem 0;
}

.tw-section-sub {
    font-size: 0.88rem;
    color: var(--tw-muted);
    margin-bottom: 0.85rem;
}

/* Staggered animation helpers */
.tw-anim {
    animation: twFadeSlideUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.tw-delay-0 { animation-delay: 0.03s; }
.tw-delay-1 { animation-delay: 0.09s; }
.tw-delay-2 { animation-delay: 0.15s; }
.tw-delay-3 { animation-delay: 0.21s; }
.tw-delay-4 { animation-delay: 0.27s; }
.tw-delay-5 { animation-delay: 0.33s; }

/* Stat Cards */
.tw-stat-card {
    background: linear-gradient(155deg, #FFFFFF 0%, #EFF8F9 100%);
    border: 1px solid var(--tw-border);
    border-radius: 18px;
    padding: 1.1rem 1.2rem;
    box-shadow: var(--tw-shadow);
    position: relative;
    overflow: hidden;
    height: 100%;
    transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.26s ease, border-color 0.26s ease;
}

.tw-stat-card.coral {
    background: linear-gradient(155deg, #FFFFFF 0%, #FDF2EC 100%);
    border-color: rgba(217, 107, 67, 0.20);
}
.tw-stat-card.amber {
    background: linear-gradient(155deg, #FFFFFF 0%, #FCF6E8 100%);
    border-color: rgba(201, 138, 44, 0.22);
}
.tw-stat-card.sage {
    background: linear-gradient(155deg, #FFFFFF 0%, #EDF8F2 100%);
    border-color: rgba(46, 125, 91, 0.20);
}
.tw-stat-card.indigo {
    background: linear-gradient(155deg, #FFFFFF 0%, #EEF1FA 100%);
    border-color: rgba(62, 74, 137, 0.20);
}

.tw-stat-card:hover {
    transform: translateY(-4px);
    box-shadow: var(--tw-shadow-hover);
    border-color: rgba(15, 110, 122, 0.34);
}

.tw-stat-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: var(--tw-teal);
}

.tw-stat-card.coral::before { background: var(--tw-coral); }
.tw-stat-card.amber::before { background: var(--tw-amber); }
.tw-stat-card.sage::before { background: var(--tw-sage); }
.tw-stat-card.indigo::before { background: #3E4A89; }

.tw-stat-label {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--tw-muted);
    margin-bottom: 0.35rem;
}

.tw-stat-value {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.85rem;
    font-weight: 700;
    color: var(--tw-ink);
    line-height: 1.15;
}

.tw-stat-hint {
    font-size: 0.80rem;
    color: var(--tw-muted);
    margin-top: 0.3rem;
}

/* Generic Card */
.tw-card {
    background: var(--tw-surface);
    border: 1px solid var(--tw-border);
    border-radius: 18px;
    padding: 1.25rem 1.35rem;
    box-shadow: var(--tw-shadow);
    transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.26s ease, border-color 0.26s ease;
    margin-bottom: 0.75rem;
}

.tw-card:hover {
    transform: translateY(-5px);
    box-shadow: var(--tw-shadow-hover);
    border-color: rgba(15, 110, 122, 0.28);
}

/* Scenic Destination Postcard */
.tw-dest-card {
    background: var(--tw-surface);
    border: 1px solid var(--tw-border);
    border-radius: 20px;
    overflow: hidden;
    box-shadow: var(--tw-shadow);
    margin-bottom: 0.65rem;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease, border-color 0.28s ease;
}

.tw-dest-card:hover {
    transform: translateY(-6px);
    box-shadow: var(--tw-shadow-hover);
    border-color: rgba(15, 110, 122, 0.32);
}

.tw-dest-img-wrap {
    position: relative;
    width: 100%;
    height: 142px;
    overflow: hidden;
    background: var(--tw-cream);
}

[data-testid="stMarkdownContainer"] img.tw-dest-img,
.tw-dest-img {
    width: 100% !important;
    height: 100% !important;
    max-width: none !important;
    object-fit: cover !important;
    display: block !important;
    margin: 0 !important;
    transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
}

.tw-dest-card:hover .tw-dest-img {
    transform: scale(1.08);
}

.tw-dest-img-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(10, 35, 42, 0.08) 0%, rgba(10, 35, 42, 0.42) 100%);
    pointer-events: none;
}

.tw-dest-badge-float {
    position: absolute;
    top: 10px;
    left: 12px;
    z-index: 2;
    backdrop-filter: blur(8px);
    background: rgba(255, 255, 255, 0.90);
    color: var(--tw-teal-deep);
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.24rem 0.65rem;
    border-radius: 999px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.tw-dest-badge-float.coral {
    color: #A64420;
}

.tw-dest-badge-float.sage {
    color: #1E5A40;
}

.tw-dest-body {
    padding: 1rem 1.2rem 1.15rem 1.2rem;
}

.tw-pill {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.22rem 0.62rem;
    border-radius: 999px;
    background: var(--tw-teal-soft);
    color: var(--tw-teal-deep);
}

.tw-pill.coral {
    background: var(--tw-coral-soft);
    color: #A64420;
}

.tw-pill.sage {
    background: var(--tw-sage-soft);
    color: #1E5A40;
}

.tw-dest-name {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--tw-ink);
    margin: 0.1rem 0 0.55rem 0;
}

.tw-meta-row {
    display: flex;
    justify-content: space-between;
    font-size: 0.84rem;
    color: var(--tw-muted);
    padding: 0.24rem 0;
    border-top: 1px dashed rgba(15, 110, 122, 0.12);
}

.tw-meta-row strong {
    color: var(--tw-ink);
}

/* AI Output & Brief Container */
.tw-brief-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.85rem 1.2rem;
    border-radius: 16px 16px 0 0;
    background: linear-gradient(90deg, var(--tw-teal-soft) 0%, #FAF5EC 100%);
    border: 1px solid var(--tw-border);
    border-bottom: none;
    font-weight: 700;
    color: var(--tw-teal-deep);
}

/* Cost split bar */
.tw-split-track {
    width: 100%;
    height: 12px;
    border-radius: 999px;
    background: var(--tw-cream);
    overflow: hidden;
    display: flex;
    margin: 0.6rem 0 0.45rem 0;
}

.tw-split-accom {
    background: var(--tw-teal);
    height: 100%;
    transition: width 0.6s ease;
}

.tw-split-trans {
    background: var(--tw-coral);
    height: 100%;
    transition: width 0.6s ease;
}

/* Weather Hero & Day Cards */
.tw-weather-hero {
    border-radius: 22px;
    padding: 1.6rem 1.8rem;
    background: linear-gradient(135deg, #0D5E6B 0%, #178998 65%, #37A7B3 100%);
    color: #FFFFFF;
    box-shadow: 0 14px 32px rgba(13, 94, 107, 0.22);
    margin-bottom: 1rem;
    animation: twFadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.tw-weather-temp {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 3rem;
    font-weight: 700;
    line-height: 1;
}

.tw-weather-day {
    background: linear-gradient(175deg, #FFFFFF 0%, #F1F8FA 100%);
    border: 1px solid rgba(23, 137, 152, 0.18);
    border-radius: 16px;
    padding: 0.85rem 0.75rem;
    text-align: center;
    box-shadow: var(--tw-shadow);
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease;
}

.tw-weather-day.sunny {
    background: linear-gradient(175deg, #FFFFFF 0%, #FFF7E8 100%);
    border-color: rgba(217, 140, 43, 0.24);
}

.tw-weather-day.rainy {
    background: linear-gradient(175deg, #FFFFFF 0%, #EAF3FA 100%);
    border-color: rgba(22, 111, 161, 0.24);
}

.tw-route-banner {
    border-radius: 18px;
    padding: 1rem 1.35rem;
    background: linear-gradient(120deg, #E8F4F7 0%, #FDF4EC 100%);
    border: 1px solid rgba(15, 110, 122, 0.16);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.8rem;
    margin-bottom: 1rem;
    animation: twFadeSlideUp 0.4s ease both;
}

.tw-match-track {
    width: 100%;
    height: 7px;
    border-radius: 999px;
    background: var(--tw-cream);
    overflow: hidden;
    margin-top: 0.55rem;
}

.tw-match-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #0F6E7A 0%, #D96B43 100%);
}

.tw-weather-day:hover {
    transform: translateY(-5px);
    box-shadow: var(--tw-shadow-hover);
}

.tw-weather-icon-anim {
    font-size: 1.55rem;
    margin: 0.25rem 0;
    display: inline-block;
    animation: twFloat 3.6s ease-in-out infinite;
}

/* Flight Boarding-Pass Card */
.tw-flight-card {
    background: var(--tw-surface);
    border: 1px solid var(--tw-border);
    border-left: 5px solid var(--tw-teal);
    border-radius: 16px;
    padding: 1rem 1.25rem;
    box-shadow: var(--tw-shadow);
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease, border-left-color 0.24s ease;
}

.tw-flight-card:hover {
    transform: translateY(-3px) translateX(2px);
    box-shadow: var(--tw-shadow-hover);
    border-left-color: var(--tw-coral);
}

.tw-flight-route {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--tw-ink);
}

.tw-flight-price {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.45rem;
    font-weight: 700;
    color: var(--tw-teal-deep);
    text-align: right;
}

/* Callout Card */
.tw-callout {
    border-radius: 16px;
    padding: 1rem 1.2rem;
    border: 1px solid var(--tw-border);
    background: var(--tw-surface);
    box-shadow: var(--tw-shadow);
    margin: 0.6rem 0;
    animation: twFadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.tw-callout.info {
    background: linear-gradient(135deg, #FFFFFF 0%, #EFF7F8 100%);
    border-left: 4px solid var(--tw-teal);
}

.tw-callout.warn {
    background: linear-gradient(135deg, #FFFFFF 0%, #FEF5EE 100%);
    border-left: 4px solid var(--tw-coral);
}

.tw-callout.ok {
    background: linear-gradient(135deg, #FFFFFF 0%, #EFF8F3 100%);
    border-left: 4px solid var(--tw-sage);
}

/* Inputs, forms, buttons, metrics */
div[data-testid="stForm"] {
    background: var(--tw-surface);
    border: 1px solid var(--tw-border);
    border-radius: 20px;
    padding: 1.35rem 1.4rem;
    box-shadow: var(--tw-shadow);
}

div[data-testid="stMetric"] {
    background: var(--tw-surface);
    border: 1px solid var(--tw-border);
    border-radius: 16px;
    padding: 0.95rem 1.1rem;
    box-shadow: var(--tw-shadow);
}

.stButton > button,
div[data-testid="stFormSubmitButton"] > button {
    border-radius: 12px;
    font-weight: 600;
    padding: 0.52rem 1.15rem;
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease, background 0.2s ease;
    border: 1px solid rgba(15, 110, 122, 0.25);
}

.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #0F6E7A 0%, #0A4D56 100%);
    color: #FFFFFF;
    border: none;
    box-shadow: 0 6px 18px rgba(15, 110, 122, 0.22);
}

.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(15, 110, 122, 0.22);
}

.stButton > button:active,
div[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(0px) scale(0.99);
}

.tw-footer {
    margin-top: 2rem;
    padding: 1rem 1.2rem;
    border-radius: 14px;
    background: rgba(242, 236, 225, 0.7);
    border: 1px solid var(--tw-border);
    font-size: 0.82rem;
    color: var(--tw-muted);
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
}

/* Auth Showcase & Traveler Profile Cards */
.tw-auth-showcase {
    border-radius: 24px;
    overflow: hidden;
    background: linear-gradient(155deg, #083E46 0%, #0F6E7A 58%, #1C7C6B 100%);
    color: #FFFFFF;
    box-shadow: 0 20px 44px rgba(8, 62, 70, 0.22);
    animation: twFadeSlideUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.tw-auth-img-wrap {
    position: relative;
    height: 220px;
    overflow: hidden;
}

[data-testid="stMarkdownContainer"] img.tw-auth-img,
.tw-auth-img {
    width: 100% !important;
    height: 100% !important;
    max-width: none !important;
    object-fit: cover !important;
    display: block !important;
    margin: 0 !important;
}

.tw-auth-img-fade {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(8, 62, 70, 0.08) 0%, rgba(8, 62, 70, 0.92) 100%);
}

.tw-auth-body {
    padding: 0.4rem 1.7rem 1.75rem 1.7rem;
}

.tw-auth-perks {
    margin-top: 1rem;
    display: grid;
    gap: 0.55rem;
}

.tw-auth-perk {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 13px;
    padding: 0.62rem 0.9rem;
    font-size: 0.88rem;
    display: flex;
    align-items: center;
    gap: 0.65rem;
}

.tw-user-chip {
    background: #FFFFFF;
    border: 1px solid var(--tw-border);
    border-radius: 16px;
    padding: 0.8rem 0.9rem;
    box-shadow: 0 6px 18px rgba(20, 42, 54, 0.06);
    display: flex;
    align-items: center;
    gap: 0.72rem;
    margin-bottom: 0.65rem;
}

.tw-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.92rem;
    color: #FFFFFF;
    background: linear-gradient(135deg, #0F6E7A 0%, #D96B43 100%);
    box-shadow: 0 4px 12px rgba(15, 110, 122, 0.22);
}

.tw-passport-card {
    border-radius: 22px;
    padding: 1.55rem 1.75rem;
    background: linear-gradient(135deg, #0A4D56 0%, #0F6E7A 60%, #D96B43 135%);
    color: #FFFFFF;
    box-shadow: 0 18px 38px rgba(10, 77, 86, 0.20);
    margin-bottom: 1rem;
    animation: twFadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}
</style>
"""


def render_html(raw_html: str):
    """Render raw HTML without blank/indented lines that CommonMark treats as code blocks."""
    cleaned = "\n".join(line.strip() for line in raw_html.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_theme():
    """Inject Google Fonts and the TravelWise tourist-editorial CSS."""
    render_html(THEME_CSS)


def render_sidebar_brand():
    """Render the boutique travel brand header in the sidebar."""
    render_html(
        """
        <div class="tw-brand">
            <div class="tw-brand-eyebrow">Boutique Travel Concierge</div>
            <div class="tw-brand-title">✈️ TravelWise AI</div>
            <div class="tw-brand-sub">Smart budgets, curated guides &amp; live trip tools</div>
        </div>
        """
    )


def render_home_hero():
    """Render the main tourist editorial hero banner on the Home page."""
    render_html(
        """
        <div class="tw-hero">
            <div class="tw-hero-badge">✦ Intelligent Travel Studio</div>
            <h1>Plan smarter. Wander farther.</h1>
            <p>
                Blend historical travel cost intelligence with AI-crafted itineraries,
                live weather forecasts, nearby landmarks, and flight discovery—all in
                one calm, sunlit workspace.
            </p>
        </div>
        """
    )


def render_tourism_carousel(slides: list[dict] | None = None, height: int = 395):
    """Render an interactive auto-playing tourism photo carousel with Ken Burns zoom & glass overlay."""
    slide_items = slides or CAROUSEL_SLIDES
    prepared = []
    for item in slide_items:
        uri = load_asset_data_uri(item["file"])
        if uri:
            prepared.append(
                {
                    "src": uri,
                    "eyebrow": item["eyebrow"],
                    "title": item["title"],
                    "subtitle": item["subtitle"],
                    "tag": item["tag"],
                }
            )
    if not prepared:
        return

    slides_json = json.dumps(prepared)
    carousel_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{ background: transparent; font-family: 'Plus Jakarta Sans', sans-serif; overflow: hidden; }}
      .carousel {{
        position: relative;
        width: 100%;
        height: {height - 10}px;
        border-radius: 24px;
        overflow: hidden;
        box-shadow: 0 18px 40px rgba(15, 50, 60, 0.18);
        border: 1px solid rgba(255,255,255,0.45);
        user-select: none;
      }}
      .slide {{
        position: absolute;
        inset: 0;
        opacity: 0;
        transform: scale(1.02);
        transition: opacity 0.85s ease, transform 0.85s ease;
        pointer-events: none;
      }}
      .slide.active {{
        opacity: 1;
        transform: scale(1);
        pointer-events: auto;
        z-index: 2;
      }}
      .slide img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        transform: scale(1);
        transition: transform 6.5s ease-out;
      }}
      .slide.active img {{
        transform: scale(1.07);
      }}
      .scrim {{
        position: absolute;
        inset: 0;
        background: linear-gradient(
          90deg,
          rgba(8, 34, 42, 0.82) 0%,
          rgba(8, 34, 42, 0.46) 48%,
          rgba(8, 34, 42, 0.14) 100%
        );
      }}
      .caption {{
        position: absolute;
        left: 28px;
        bottom: 28px;
        max-width: 560px;
        color: #FFFFFF;
        z-index: 4;
        padding: 1.15rem 1.35rem;
        border-radius: 18px;
        background: rgba(10, 38, 46, 0.46);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.22);
        transform: translateY(10px);
        opacity: 0;
        transition: transform 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.15s, opacity 0.65s ease 0.15s;
      }}
      .slide.active .caption {{
        transform: translateY(0);
        opacity: 1;
      }}
      .eyebrow {{
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #FCD5B5;
        margin-bottom: 0.32rem;
      }}
      .title {{
        font-family: 'Fraunces', Georgia, serif;
        font-size: 1.72rem;
        line-height: 1.15;
        font-weight: 700;
        margin-bottom: 0.4rem;
      }}
      .subtitle {{
        font-size: 0.90rem;
        line-height: 1.48;
        color: rgba(255,255,255,0.90);
        margin-bottom: 0.6rem;
      }}
      .tag {{
        display: inline-block;
        font-size: 0.74rem;
        font-weight: 600;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        background: rgba(255,255,255,0.18);
        border: 1px solid rgba(255,255,255,0.28);
      }}
      .controls {{
        position: absolute;
        top: 18px;
        right: 20px;
        z-index: 6;
        display: flex;
        align-items: center;
        gap: 0.5rem;
      }}
      .counter {{
        font-size: 0.76rem;
        font-weight: 700;
        color: #FFFFFF;
        padding: 0.35rem 0.7rem;
        border-radius: 999px;
        background: rgba(10, 38, 46, 0.52);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255,255,255,0.22);
      }}
      .nav-btn {{
        width: 38px;
        height: 38px;
        border-radius: 50%;
        border: 1px solid rgba(255,255,255,0.34);
        background: rgba(10, 38, 46, 0.54);
        backdrop-filter: blur(8px);
        color: #FFFFFF;
        font-size: 1.25rem;
        line-height: 1;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: transform 0.2s ease, background 0.2s ease;
      }}
      .nav-btn:hover {{
        background: rgba(15, 110, 122, 0.92);
        transform: scale(1.08);
      }}
      .dots {{
        position: absolute;
        right: 24px;
        bottom: 28px;
        z-index: 6;
        display: flex;
        gap: 0.45rem;
        padding: 0.42rem 0.65rem;
        border-radius: 999px;
        background: rgba(10, 38, 46, 0.45);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255,255,255,0.18);
      }}
      .dot {{
        width: 9px;
        height: 9px;
        border-radius: 999px;
        background: rgba(255,255,255,0.45);
        border: none;
        cursor: pointer;
        transition: width 0.28s ease, background 0.28s ease;
      }}
      .dot.active {{
        width: 26px;
        background: #FCD5B5;
      }}
      .progress {{
        position: absolute;
        left: 0;
        bottom: 0;
        height: 3px;
        background: linear-gradient(90deg, #FCD5B5, #0F6E7A);
        z-index: 7;
        width: 0%;
      }}
      @media (max-width: 700px) {{
        .caption {{ left: 14px; right: 14px; bottom: 56px; padding: 0.9rem; }}
        .title {{ font-size: 1.3rem; }}
      }}
    </style>
    </head>
    <body>
      <div class="carousel" id="twCarousel">
        <div id="slidesRoot"></div>
        <div class="controls">
          <span class="counter" id="counterLabel">01 / 0{len(prepared)}</span>
          <button class="nav-btn" id="prevBtn" aria-label="Previous slide">&#8249;</button>
          <button class="nav-btn" id="nextBtn" aria-label="Next slide">&#8250;</button>
        </div>
        <div class="dots" id="dotsRoot"></div>
        <div class="progress" id="progressBar"></div>
      </div>

      <script>
        const slides = {slides_json};
        const slidesRoot = document.getElementById('slidesRoot');
        const dotsRoot = document.getElementById('dotsRoot');
        const counterLabel = document.getElementById('counterLabel');
        const progressBar = document.getElementById('progressBar');
        const carousel = document.getElementById('twCarousel');

        let idx = 0;
        let paused = false;
        const duration = 4800;
        let elapsed = 0;
        let lastTick = performance.now();

        slides.forEach((s, i) => {{
          const el = document.createElement('div');
          el.className = 'slide' + (i === 0 ? ' active' : '');
          el.innerHTML = `
            <img src="${{s.src}}" alt="${{s.title}}" />
            <div class="scrim"></div>
            <div class="caption">
              <div class="eyebrow">${{s.eyebrow}}</div>
              <div class="title">${{s.title}}</div>
              <div class="subtitle">${{s.subtitle}}</div>
              <span class="tag">${{s.tag}}</span>
            </div>
          `;
          slidesRoot.appendChild(el);

          const dot = document.createElement('button');
          dot.className = 'dot' + (i === 0 ? ' active' : '');
          dot.setAttribute('aria-label', 'Slide ' + (i + 1));
          dot.onclick = () => goTo(i);
          dotsRoot.appendChild(dot);
        }});

        function goTo(newIdx) {{
          const slideEls = slidesRoot.querySelectorAll('.slide');
          const dotEls = dotsRoot.querySelectorAll('.dot');
          slideEls[idx].classList.remove('active');
          dotEls[idx].classList.remove('active');
          idx = (newIdx + slides.length) % slides.length;
          slideEls[idx].classList.add('active');
          dotEls[idx].classList.add('active');
          counterLabel.textContent =
            String(idx + 1).padStart(2, '0') + ' / ' + String(slides.length).padStart(2, '0');
          elapsed = 0;
        }}

        document.getElementById('prevBtn').onclick = () => goTo(idx - 1);
        document.getElementById('nextBtn').onclick = () => goTo(idx + 1);
        carousel.addEventListener('mouseenter', () => {{ paused = true; }});
        carousel.addEventListener('mouseleave', () => {{ paused = false; lastTick = performance.now(); }});

        function tick(now) {{
          const dt = now - lastTick;
          lastTick = now;
          if (!paused) {{
            elapsed += dt;
            if (elapsed >= duration) {{
              goTo(idx + 1);
            }}
            progressBar.style.width = Math.min(100, (elapsed / duration) * 100) + '%';
          }}
          requestAnimationFrame(tick);
        }}
        requestAnimationFrame(tick);
      </script>
    </body>
    </html>
    """
    st.iframe(carousel_html, width="stretch", height=height)


def render_page_hero(
    eyebrow: str,
    title: str,
    subtitle: str,
    icon: str = "🧭",
    tone: str = "teal",
    image_file: str | None = None,
):
    """Render a vibrant, content-themed tourist-magazine page header banner."""
    tone_cls = tone if tone in {"teal", "sunset", "emerald", "sky", "indigo", "gold"} else "teal"
    right_html = f'<div class="tw-page-icon">{html.escape(icon)}</div>'
    if image_file:
        uri = load_asset_data_uri(image_file)
        if uri:
            right_html = f'<img class="tw-page-thumb" src="{uri}" alt="{html.escape(title)}" />'

    render_html(
        f"""
        <div class="tw-page-hero {tone_cls}">
            <div>
                <div class="tw-page-eyebrow">{html.escape(eyebrow)}</div>
                <h1 class="tw-page-title">{html.escape(title)}</h1>
                <p class="tw-page-sub">{html.escape(subtitle)}</p>
            </div>
            {right_html}
        </div>
        """
    )


def render_section_heading(title: str, subtitle: str = ""):
    """Render a serif editorial section header."""
    sub_html = f'<div class="tw-section-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    render_html(f'<div class="tw-section-title">{html.escape(title)}</div>{sub_html}')


def render_stat_card(label: str, value: str, hint: str = "", accent: str = "teal", delay_idx: int = 0):
    """Render a styled, animated KPI stat card."""
    accent_cls = accent if accent in {"teal", "coral", "amber", "sage", "indigo"} else "teal"
    delay_cls = f"tw-delay-{delay_idx % 6}"
    hint_html = f'<div class="tw-stat-hint">{html.escape(hint)}</div>' if hint else ""
    render_html(
        f"""
        <div class="tw-stat-card {accent_cls} tw-anim {delay_cls}">
            <div class="tw-stat-label">{html.escape(label)}</div>
            <div class="tw-stat-value">{html.escape(value)}</div>
            {hint_html}
        </div>
        """
    )


def render_destination_card(
    name: str,
    badge: str,
    rows: list[tuple[str, str]],
    badge_tone: str = "teal",
    image_file: str | None = None,
    delay_idx: int = 0,
    match_pct: int | None = None,
):
    """Render an animated scenic destination postcard with photo zoom & key stats."""
    tone_cls = badge_tone if badge_tone in {"teal", "coral", "sage"} else "teal"
    delay_cls = f"tw-delay-{delay_idx % 6}"
    chosen_file = image_file or pick_destination_image(name)
    img_uri = load_asset_data_uri(chosen_file)

    if img_uri:
        header_html = (
            f'<div class="tw-dest-img-wrap">'
            f'<img class="tw-dest-img" src="{img_uri}" alt="{html.escape(name)}" />'
            f'<div class="tw-dest-img-overlay"></div>'
            f'<span class="tw-dest-badge-float {tone_cls}">{html.escape(badge)}</span>'
            f'</div>'
        )
    else:
        header_html = f'<div style="padding:1rem 1.2rem 0 1.2rem;"><span class="tw-pill {tone_cls}">{html.escape(badge)}</span></div>'

    meta_html = "".join(
        f'<div class="tw-meta-row"><span>{html.escape(k)}</span><strong>{html.escape(v)}</strong></div>'
        for k, v in rows
    )
    match_html = ""
    if match_pct is not None:
        clamped = max(15, min(100, int(match_pct)))
        match_html = (
            f'<div style="margin-top:0.55rem;font-size:0.74rem;font-weight:700;color:var(--tw-teal-deep);'
            f'display:flex;justify-content:space-between;"><span>Similarity match</span><span>{clamped}%</span></div>'
            f'<div class="tw-match-track"><div class="tw-match-fill" style="width:{clamped}%"></div></div>'
        )
    render_html(
        f"""
        <div class="tw-dest-card tw-anim {delay_cls}">
            {header_html}
            <div class="tw-dest-body">
                <div class="tw-dest-name">{html.escape(name)}</div>
                {meta_html}
                {match_html}
            </div>
        </div>
        """
    )


def render_feature_card(icon: str, category: str, title: str, description: str, delay_idx: int = 0):
    """Render an animated feature highlight card on the Home hub."""
    delay_cls = f"tw-delay-{delay_idx % 6}"
    render_html(
        f"""
        <div class="tw-card tw-anim {delay_cls}">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.45rem;">
                <span class="tw-pill">{html.escape(category)}</span>
                <span style="font-size:1.35rem;">{html.escape(icon)}</span>
            </div>
            <div style="font-family:'Fraunces',Georgia,serif;font-size:1.15rem;font-weight:700;margin-bottom:0.35rem;">
                {html.escape(title)}
            </div>
            <div style="font-size:0.88rem;color:var(--tw-muted);line-height:1.48;">
                {html.escape(description)}
            </div>
        </div>
        """
    )


def render_callout(title: str, body: str, tone: str = "info"):
    """Render an editorial callout box."""
    tone_cls = tone if tone in {"info", "warn", "ok"} else "info"
    render_html(
        f"""
        <div class="tw-callout {tone_cls}">
            <div style="font-weight:700;margin-bottom:0.2rem;">{html.escape(title)}</div>
            <div style="font-size:0.9rem;color:var(--tw-muted);line-height:1.45;">{html.escape(body)}</div>
        </div>
        """
    )


def render_weather_hero(
    city_label: str,
    temp: float,
    feels_like: float,
    humidity: float,
    wind: float,
    precip: float,
):
    """Render the current weather hero banner."""
    render_html(
        f"""
        <div class="tw-weather-hero">
            <div style="display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:1rem;">
                <div>
                    <div style="font-size:0.78rem;text-transform:uppercase;letter-spacing:0.1em;opacity:0.85;font-weight:700;">
                        Current Conditions
                    </div>
                    <div style="font-family:'Fraunces',Georgia,serif;font-size:1.75rem;font-weight:700;margin:0.15rem 0 0.45rem 0;">
                        {html.escape(city_label)}
                    </div>
                    <div class="tw-weather-temp">{temp:.1f}°C</div>
                    <div style="font-size:0.9rem;opacity:0.9;margin-top:0.3rem;">Feels like {feels_like:.1f}°C</div>
                </div>
                <div style="display:flex;gap:1.4rem;flex-wrap:wrap;">
                    <div><div style="font-size:0.75rem;opacity:0.8;">HUMIDITY</div><div style="font-size:1.2rem;font-weight:700;">{humidity:.0f}%</div></div>
                    <div><div style="font-size:0.75rem;opacity:0.8;">WIND</div><div style="font-size:1.2rem;font-weight:700;">{wind:.1f} km/h</div></div>
                    <div><div style="font-size:0.75rem;opacity:0.8;">PRECIPITATION</div><div style="font-size:1.2rem;font-weight:700;">{precip:.1f} mm</div></div>
                </div>
            </div>
        </div>
        """
    )


def render_weather_day_card(day_name: str, date_str: str, tmax: float, tmin: float, rain_mm: float, delay_idx: int = 0):
    """Render an animated daily forecast card with weather-tinted surface."""
    icon = "🌧️" if rain_mm >= 2.0 else ("🌦️" if rain_mm > 0.2 else "☀️")
    mood_cls = "rainy" if rain_mm >= 1.5 else "sunny"
    delay_cls = f"tw-delay-{delay_idx % 6}"
    render_html(
        f"""
        <div class="tw-weather-day {mood_cls} tw-anim {delay_cls}">
            <div style="font-weight:700;font-size:0.86rem;">{html.escape(day_name)}</div>
            <div style="font-size:0.74rem;color:var(--tw-muted);margin-bottom:0.35rem;">{html.escape(date_str)}</div>
            <div class="tw-weather-icon-anim">{icon}</div>
            <div style="font-weight:700;font-size:0.95rem;">{tmax:.0f}° / <span style="color:var(--tw-muted);font-weight:500;">{tmin:.0f}°</span></div>
            <div style="font-size:0.75rem;color:var(--tw-teal);margin-top:0.25rem;">💧 {rain_mm:.1f} mm</div>
        </div>
        """
    )


def render_route_banner(origin: str, dest: str, dep_str: str, pax: int):
    """Render a live boarding-pass route preview strip."""
    render_html(
        f"""
        <div class="tw-route-banner">
            <div>
                <span class="tw-pill">Live Route Preview</span>
                <div style="font-family:'Fraunces',Georgia,serif;font-size:1.35rem;font-weight:700;margin-top:0.3rem;">
                    {html.escape(origin or '---')} &nbsp;✈️&nbsp; {html.escape(dest or '---')}
                </div>
            </div>
            <div style="display:flex;gap:1.25rem;flex-wrap:wrap;font-size:0.88rem;color:var(--tw-muted);">
                <div>Departure<br><strong style="color:var(--tw-ink);">{html.escape(dep_str)}</strong></div>
                <div>Travelers<br><strong style="color:var(--tw-ink);">{pax} Adult{'s' if pax > 1 else ''}</strong></div>
                <div>Cabin<br><strong style="color:var(--tw-ink);">Economy</strong></div>
            </div>
        </div>
        """
    )


def render_flight_card(
    airline: str,
    origin: str,
    dest: str,
    dep_time: str,
    arr_time: str,
    stops: int,
    price: str,
    currency: str,
    delay_idx: int = 0,
):
    """Render an animated boarding-pass-style flight offer card."""
    stops_label = "Nonstop" if stops == 0 else f"{stops} stop{'s' if stops > 1 else ''}"
    tone = "sage" if stops == 0 else "coral"
    delay_cls = f"tw-delay-{delay_idx % 6}"
    render_html(
        f"""
        <div class="tw-flight-card tw-anim {delay_cls}">
            <div style="min-width:170px;">
                <span class="tw-pill {tone}">{html.escape(stops_label)}</span>
                <div style="font-weight:700;font-size:1.02rem;margin-top:0.4rem;">{html.escape(airline)}</div>
            </div>
            <div style="flex:1;min-width:220px;">
                <div class="tw-flight-route">{html.escape(origin)} ✈️ {html.escape(dest)}</div>
                <div style="font-size:0.85rem;color:var(--tw-muted);margin-top:0.2rem;">
                    Departs <strong>{html.escape(dep_time)}</strong> &nbsp;→&nbsp; Arrives <strong>{html.escape(arr_time)}</strong>
                </div>
            </div>
            <div class="tw-flight-price">
                <div style="font-size:0.72rem;font-family:'Plus Jakarta Sans',sans-serif;color:var(--tw-muted);text-transform:uppercase;">Total Fare</div>
                {html.escape(currency)} {html.escape(price)}
            </div>
        </div>
        """
    )


def _initials(name: str) -> str:
    parts = [p[0].upper() for p in name.strip().split() if p]
    return "".join(parts[:2]) or "TW"


def render_auth_showcase():
    """Render the scenic left-hand tourism showcase on the Sign In / Sign Up portal."""
    img_uri = load_asset_data_uri("carousel_coastal.jpg")
    img_block = (
        f'<div class="tw-auth-img-wrap">'
        f'<img class="tw-auth-img" src="{img_uri}" alt="TravelWise AI Scenic Horizon" />'
        f'<div class="tw-auth-img-fade"></div>'
        f'</div>'
        if img_uri
        else ""
    )
    render_html(
        f"""
        <div class="tw-auth-showcase">
            {img_block}
            <div class="tw-auth-body">
                <span class="tw-hero-badge" style="margin-bottom:0.6rem;">✦ TravelWise AI Studio</span>
                <h2 style="font-family:'Fraunces',Georgia,serif;font-size:1.95rem;line-height:1.15;margin:0 0 0.5rem 0;color:#FFFFFF;">
                    Your intelligent travel studio awaits.
                </h2>
                <p style="font-size:0.94rem;opacity:0.9;line-height:1.5;margin:0;">
                    Sign in or create a free traveler profile to unlock cost forecasts,
                    Gemini itineraries, live weather, landmark maps, and flight discovery.
                </p>
                <div class="tw-auth-perks">
                    <div class="tw-auth-perk"><span>💰</span><span>Historical expense predictions &amp; budget anomaly checks</span></div>
                    <div class="tw-auth-perk"><span>🗓️</span><span>Personalized AI itineraries, packages &amp; live trip replanning</span></div>
                    <div class="tw-auth-perk"><span>🌍</span><span>7-day Open-Meteo forecasts, maps &amp; Duffel flight search</span></div>
                </div>
            </div>
        </div>
        """
    )


def render_sidebar_user_card(user: dict):
    """Render the signed-in traveler card in the sidebar."""
    name = str(user.get("full_name", "Traveler"))
    email = str(user.get("email", ""))
    home_city = str(user.get("home_city", "Mysuru"))
    render_html(
        f"""
        <div class="tw-user-chip">
            <div class="tw-avatar">{html.escape(_initials(name))}</div>
            <div style="min-width:0;flex:1;">
                <div style="font-weight:700;font-size:0.9rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                    {html.escape(name)}
                </div>
                <div style="font-size:0.74rem;color:var(--tw-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                    {html.escape(email)}
                </div>
                <span class="tw-pill" style="margin-top:0.25rem;font-size:0.68rem;">📍 {html.escape(home_city)}</span>
            </div>
        </div>
        """
    )


def render_passport_card(user: dict):
    """Render a digital traveler passport summary card on the Account & Logout page."""
    name = str(user.get("full_name", "Traveler"))
    email = str(user.get("email", ""))
    home_city = str(user.get("home_city", "Mysuru"))
    joined = str(user.get("created_at", ""))[:10] or "Active"
    render_html(
        f"""
        <div class="tw-passport-card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:1rem;">
                <div>
                    <div style="font-size:0.72rem;text-transform:uppercase;letter-spacing:0.12em;opacity:0.84;font-weight:700;">
                        TravelWise Digital Passport
                    </div>
                    <div style="font-family:'Fraunces',Georgia,serif;font-size:1.85rem;font-weight:700;margin:0.2rem 0;">
                        {html.escape(name)}
                    </div>
                    <div style="font-size:0.9rem;opacity:0.9;">{html.escape(email)}</div>
                </div>
                <span class="tw-hero-badge" style="margin:0;">✓ Verified Session</span>
            </div>
            <div style="display:flex;gap:1.8rem;flex-wrap:wrap;margin-top:1.2rem;padding-top:0.95rem;border-top:1px solid rgba(255,255,255,0.22);font-size:0.86rem;">
                <div><span style="opacity:0.78;">Home City</span><br><strong>{html.escape(home_city)}</strong></div>
                <div><span style="opacity:0.78;">Member Since</span><br><strong>{html.escape(joined)}</strong></div>
                <div><span style="opacity:0.78;">Account Status</span><br><strong>Active</strong></div>
            </div>
        </div>
        """
    )


def render_intro_splash(user: dict, height: int = 580):
    """Render a post-login scenic moving carousel with an airplane writing 'TravelWise'."""
    full_name = str(user.get("full_name", "Traveler")).strip()
    first_name = html.escape(full_name.split()[0] if full_name else "Traveler")

    gallery_cards = []
    for item in CAROUSEL_SLIDES:
        uri = load_asset_data_uri(item["file"])
        if uri:
            gallery_cards.append(
                {
                    "src": uri,
                    "label": html.escape(item["tag"]),
                }
            )

    strip_items = gallery_cards + gallery_cards
    cards_html = "".join(
        f'<div class="strip-card"><img src="{c["src"]}" alt="{c["label"]}" />'
        f'<span class="strip-tag">{c["label"]}</span></div>'
        for c in strip_items
    )

    splash_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet">
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{
        background: transparent;
        font-family: 'Plus Jakarta Sans', sans-serif;
        overflow: hidden;
      }}
      .stage {{
        position: relative;
        width: 100%;
        height: {height - 10}px;
        border-radius: 26px;
        overflow: hidden;
        background: linear-gradient(135deg, #072F36 0%, #0D5561 55%, #194A5A 100%);
        box-shadow: 0 24px 56px rgba(7, 47, 54, 0.28);
        border: 1px solid rgba(255, 255, 255, 0.28);
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      /* Moving trip image carousel strip */
      .carousel-backdrop {{
        position: absolute;
        inset: 0;
        display: flex;
        align-items: center;
        overflow: hidden;
        opacity: 0.92;
      }}
      .strip-track {{
        display: flex;
        gap: 18px;
        padding: 0 9px;
        width: max-content;
        animation: glideCarousel 18s linear infinite;
      }}
      @keyframes glideCarousel {{
        0% {{ transform: translateX(0); }}
        100% {{ transform: translateX(-50%); }}
      }}
      .strip-card {{
        position: relative;
        width: 340px;
        height: 410px;
        border-radius: 22px;
        overflow: hidden;
        flex-shrink: 0;
        box-shadow: 0 18px 36px rgba(0, 0, 0, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.22);
        transform: rotate(-1.5deg);
      }}
      .strip-card:nth-child(even) {{
        transform: rotate(1.5deg) translateY(16px);
      }}
      .strip-card img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
      }}
      .strip-tag {{
        position: absolute;
        left: 14px;
        bottom: 14px;
        font-size: 0.72rem;
        font-weight: 700;
        color: #FFFFFF;
        padding: 0.28rem 0.72rem;
        border-radius: 999px;
        background: rgba(8, 34, 42, 0.62);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.22);
      }}
      /* Atmospheric scrim so the plane & TravelWise wordmark pop cleanly */
      .scrim {{
        position: absolute;
        inset: 0;
        background: radial-gradient(
          circle at 50% 50%,
          rgba(7, 41, 48, 0.84) 0%,
          rgba(7, 41, 48, 0.68) 55%,
          rgba(7, 41, 48, 0.82) 100%
        );
        backdrop-filter: blur(3px);
        z-index: 2;
      }}
      /* Foreground Flight + TravelWise Wordmark Reveal */
      .center-box {{
        position: relative;
        z-index: 4;
        width: min(640px, 92%);
        text-align: center;
        color: #FFFFFF;
        padding: 2.2rem 1.8rem;
        border-radius: 26px;
        background: rgba(8, 44, 52, 0.48);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.22);
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.28);
      }}
      .sky-eyebrow {{
        display: inline-block;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #FCD5B5;
        margin-bottom: 1.15rem;
      }}
      .flight-stage {{
        position: relative;
        height: 112px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 0.8rem auto;
        overflow: hidden;
      }}
      /* Contrail line left behind the airplane */
      .contrail {{
        position: absolute;
        left: 6%;
        right: 6%;
        top: 52%;
        height: 2px;
        background: repeating-linear-gradient(
          90deg,
          rgba(252, 213, 181, 0.85) 0 10px,
          rgba(252, 213, 181, 0) 10px 18px
        );
        clip-path: inset(0 100% 0 0);
        animation: revealWake 2.6s cubic-bezier(0.28, 0.12, 0.25, 1) 0.25s forwards;
        z-index: 1;
      }}
      .wordmark-wrap {{
        position: relative;
        display: inline-flex;
        align-items: baseline;
        gap: 0.45rem;
        z-index: 2;
        padding: 0 0.6rem;
        background: radial-gradient(circle, rgba(8, 44, 52, 0.68) 40%, rgba(8, 44, 52, 0) 100%);
      }}
      .wordmark {{
        font-family: 'Fraunces', Georgia, serif;
        font-size: clamp(2.8rem, 7vw, 4.35rem);
        font-weight: 700;
        letter-spacing: -0.01em;
        line-height: 1;
        color: #FFFDF9;
        text-shadow: 0 8px 28px rgba(0, 0, 0, 0.35), 0 0 24px rgba(252, 213, 181, 0.28);
        clip-path: inset(0 100% 0 0);
        animation: revealWake 2.6s cubic-bezier(0.28, 0.12, 0.25, 1) 0.25s forwards;
      }}
      .ai-badge {{
        font-size: 0.88rem;
        font-weight: 800;
        letter-spacing: 0.1em;
        padding: 0.3rem 0.68rem;
        border-radius: 999px;
        background: linear-gradient(135deg, #D96B43 0%, #E89D54 100%);
        color: #FFFFFF;
        box-shadow: 0 6px 18px rgba(217, 107, 67, 0.45);
        opacity: 0;
        transform: scale(0.7);
        animation: popBadge 0.45s cubic-bezier(0.22, 1, 0.36, 1) 2.55s forwards;
      }}
      @keyframes revealWake {{
        0% {{ clip-path: inset(0 100% 0 0); }}
        100% {{ clip-path: inset(0 0% 0 0); }}
      }}
      @keyframes popBadge {{
        0% {{ opacity: 0; transform: scale(0.6) translateY(6px); }}
        100% {{ opacity: 1; transform: scale(1) translateY(0); }}
      }}
      /* Plane flying from left to right across the wordmark */
      .plane-flyer {{
        position: absolute;
        top: 50%;
        left: -10%;
        width: 54px;
        height: 54px;
        z-index: 5;
        transform: translate(-50%, -52%);
        filter: drop-shadow(0 8px 18px rgba(0, 0, 0, 0.42));
        animation: flyAcross 2.75s cubic-bezier(0.28, 0.12, 0.25, 1) 0.2s forwards;
      }}
      @keyframes flyAcross {{
        0% {{
          left: -6%;
          top: 58%;
          transform: translate(-50%, -50%) rotate(-6deg) scale(0.92);
          opacity: 0;
        }}
        10% {{
          opacity: 1;
        }}
        50% {{
          top: 44%;
          transform: translate(-50%, -50%) rotate(2deg) scale(1.08);
        }}
        90% {{
          opacity: 1;
        }}
        100% {{
          left: 108%;
          top: 38%;
          transform: translate(-50%, -50%) rotate(-8deg) scale(0.95);
          opacity: 0;
        }}
      }}
      .greeting {{
        font-size: 1.02rem;
        color: rgba(255, 255, 255, 0.92);
        margin-bottom: 1.15rem;
      }}
      .loader-track {{
        width: 78%;
        height: 7px;
        margin: 0 auto 0.7rem auto;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.18);
        overflow: hidden;
      }}
      .loader-fill {{
        height: 100%;
        width: 0%;
        border-radius: 999px;
        background: linear-gradient(90deg, #FCD5B5 0%, #D96B43 55%, #37A7B3 100%);
        animation: loadBar 3.6s ease-out forwards;
      }}
      @keyframes loadBar {{
        0% {{ width: 0%; }}
        100% {{ width: 100%; }}
      }}
      .status-line {{
        font-size: 0.80rem;
        color: rgba(255, 255, 255, 0.78);
        letter-spacing: 0.04em;
      }}
    </style>
    </head>
    <body>
      <div class="stage">
        <div class="carousel-backdrop">
          <div class="strip-track">{cards_html}</div>
        </div>
        <div class="scrim"></div>
        <div class="center-box">
          <div class="sky-eyebrow">✦ Boarding Your Travel Studio</div>
          <div class="flight-stage">
            <div class="contrail"></div>
            <div class="wordmark-wrap">
              <span class="wordmark">TravelWise</span>
              <span class="ai-badge">AI</span>
            </div>
            <svg class="plane-flyer" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M58 32L40 28L22 10L16 12L26 28L12 30L6 23L2 25L8 34L2 43L6 45L12 38L26 40L16 56L22 58L40 40L58 36C60.5 35.4 61.5 32.6 58 32Z" fill="#FFFDF9"/>
              <path d="M40 28L58 32C60.5 32.6 60.5 35.4 58 36L40 40L44 34L40 28Z" fill="#FCD5B5"/>
            </svg>
          </div>
          <div class="greeting">Welcome aboard, <strong>{first_name}</strong> — preparing your curated itineraries &amp; live tools...</div>
          <div class="loader-track"><div class="loader-fill"></div></div>
          <div class="status-line" id="statusText">Loading destination insights &amp; live travel feeds</div>
        </div>
      </div>
      <script>
        const msgs = [
          "Loading destination insights & live travel feeds",
          "Syncing weather forecasts & nearby landmarks",
          "Opening your TravelWise Home studio..."
        ];
        let m = 0;
        setInterval(() => {{
          m = (m + 1) % msgs.length;
          const el = document.getElementById("statusText");
          if (el) el.textContent = msgs[m];
        }}, 1200);
      </script>
    </body>
    </html>
    """
    st.iframe(splash_html, width="stretch", height=height)
