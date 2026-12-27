
from __future__ import annotations

from html import escape
from pathlib import Path
import math

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# ZIPPTO NIGHT OWL | Operations Intelligence Dashboard
# ============================================================

st.set_page_config(
    page_title="Zippto Night Owl | Operations Intelligence",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
LAUNCH_TS = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
NIGHT_LABEL = "00-03 Night"
HOUR_BANDS = [
    NIGHT_LABEL,
    "04-05 Early morning",
    "06-21 Day",
    "22-23 Late night",
]

# ------------------------- Theme -----------------------------


DARK = {
    "scheme": "dark",
    "bg": "#111C2A",
    "panel": "#1B2A3A",
    "panel2": "#22364A",
    "sidebar": "#172638",
    "text": "#E3ECF5",
    "muted": "#9AADC0",
    "border": "#30465C",
    "grid": "#2B4055",
    "accent": "#579ACB",
    "on_accent": "#FFFFFF",
    "blue": "#6BA9D6",
    "gold": "#C5A66F",
    "red": "#D78383",
    "green": "#79B69A",
    "shadow": "0 3px 14px rgba(0,0,0,.20)",

    # Blue gradient
    "hero_start": "#315B7D",
    "hero_end": "#18364F",
    "hero_text": "#EAF3FA",

    "tag_bg": "#29445D",
    "tag_text": "#9CC9E8",
}


LIGHT = {
    "scheme": "light",
    "bg": "#EAF1F7",
    "panel": "#F9FCFF",
    "panel2": "#E4EDF5",
    "sidebar": "#E1EAF2",
    "text": "#263B50",
    "muted": "#71869A",
    "border": "#D1DFEA",
    "grid": "#DCE6EF",
    "accent": "#2878A8",
    "on_accent": "#FFFFFF",
    "blue": "#4C91C5",
    "gold": "#B99B68",
    "red": "#C77D7D",
    "green": "#729B87",
    "shadow": "0 3px 12px rgba(40,70,100,.07)",

    # Blue gradient
    "hero_start": "#C5DDEE",
    "hero_end": "#8FB9D8",
    "hero_text": "#24445F",

    "tag_bg": "#DCEAF4",
    "tag_text": "#356889",
}


st.sidebar.markdown(
    '<div class="brand">🦉 Zippto Night Owl</div>'
    '<div class="brand-sub">Operations intelligence</div>',
    unsafe_allow_html=True,
)
appearance = st.sidebar.radio(
    "Appearance",
    ["Dark", "Light"],
    horizontal=True,
    index=0,
    key="appearance_mode",
)
C = DARK if appearance == "Dark" else LIGHT

BAND_COLORS = {
    HOUR_BANDS[0]: C["accent"],
    HOUR_BANDS[1]: C["gold"],
    HOUR_BANDS[2]: C["blue"],
    HOUR_BANDS[3]: C["red"],
}
PERIOD_COLORS = {"Night": C["accent"], "Day": C["blue"]}

# CSS variables are rebuilt on every Streamlit rerun, so the whole app,
# including widgets, tables and custom cards, follows the selected theme.
css_vars = ":root{" + "".join(
    f"--{key.replace('_', '-')}: {value};"
    for key, value in C.items()
    if key != "scheme"
) + f"color-scheme:{C['scheme']};}}"

CSS = """
.stApp {
    background:var(--bg) !important;
    color:var(--text) !important;
    font-family:Inter,Arial,sans-serif;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background:var(--bg) !important;
}
[data-testid="stHeader"] { background:transparent !important; }
.block-container {
    max-width:1500px;
    padding-top:1.7rem;
    padding-bottom:2.5rem;
}
[data-testid="stSidebar"] {
    background:var(--sidebar) !important;
    border-right:1px solid var(--border);
}
[data-testid="stSidebar"] * { color:var(--text); }
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] label,
[data-testid="stSubheader"],
[data-testid="stWidgetLabel"] p {
    color:var(--text);
}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color:var(--muted) !important;
}
.brand {
    color:var(--text);
    font-size:1.15rem;
    font-weight:800;
    letter-spacing:-.02em;
}
.brand-sub {
    color:var(--muted);
    font-size:.8rem;
    margin:.15rem 0 .7rem;
}
.side-title {
    color:var(--text);
    font-size:.95rem;
    font-weight:750;
}
/* ============================================================
   INPUTS, SELECTBOXES AND DROPDOWNS
   ============================================================ */

/* Text inputs, number inputs and text areas */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
[data-baseweb="input"],
[data-baseweb="input"] > div {
    background:var(--panel) !important;
    color:var(--text) !important;
    border:1px solid var(--border) !important;
    -webkit-text-fill-color:var(--text) !important;
}

/* Input placeholders */
.stTextInput input::placeholder,
.stNumberInput input::placeholder,
.stTextArea textarea::placeholder {
    color:var(--muted) !important;
    -webkit-text-fill-color:var(--muted) !important;
}

/* Input focus */
.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border-color:var(--accent) !important;
    box-shadow:0 0 0 1px var(--accent) !important;
}

/* Selectbox and multiselect fields */
.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"],
[data-baseweb="select"] > div {
    background:var(--panel) !important;
    border-color:var(--border) !important;
    color:var(--text) !important;
}

[data-baseweb="select"] div,
[data-baseweb="select"] input,
[data-baseweb="select"] svg {
    color:var(--text) !important;
    fill:var(--muted) !important;
}

/* Dropdown popup */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="popover"] ul,
div[data-baseweb="menu"],
ul[role="listbox"] {
    background:var(--panel) !important;
    border-color:var(--border) !important;
}

/* Dropdown options */
div[data-baseweb="popover"] li,
div[data-baseweb="menu"] li,
li[role="option"],
div[role="option"] {
    background:var(--panel) !important;
    color:var(--text) !important;
}

li[role="option"] *,
div[role="option"] * {
    color:var(--text) !important;
}

/* Dropdown hover and selected option */
li[role="option"]:hover,
div[role="option"]:hover,
li[aria-selected="true"],
div[role="option"][aria-selected="true"] {
    background:var(--panel2) !important;
    color:var(--text) !important;
}

/* Dropdown scrollbar */
div[data-baseweb="popover"]::-webkit-scrollbar {
    width:8px;
}

div[data-baseweb="popover"]::-webkit-scrollbar-thumb {
    background:var(--muted);
    border-radius:10px;
}

div[data-baseweb="popover"]::-webkit-scrollbar-track {
    background:var(--panel2);
}

/* Sidebar multiselect controls: explicitly theme the BaseWeb control surface.
   Streamlit/BaseWeb can otherwise retain its default dark control background. */
[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] > div,
[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] [role="combobox"],
[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] input {
    background: var(--panel) !important;
    background-color: var(--panel) !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    border-color: var(--border) !important;
}

/* Selected city/hour/week/experiment chips follow the active appearance. */
[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"],
[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="tag"],
[data-testid="stSidebar"] .stMultiSelect span[data-baseweb="tag"] {
    background: var(--tag-bg) !important;
    background-color: var(--tag-bg) !important;
    color: var(--tag-text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 7px !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] *,
[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] span {
    color: var(--tag-text) !important;
    -webkit-text-fill-color: var(--tag-text) !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] svg,
[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] button {
    color: var(--tag-text) !important;
    fill: var(--tag-text) !important;
    background: transparent !important;
}

/* Keep the filter field and its border readable in both appearance modes. */
[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] {
    background: var(--panel) !important;
    border-color: var(--border) !important;
    border-radius: 9px !important;
}

[data-testid="stMetric"] {
    background:var(--panel) !important;
    border:1px solid var(--border) !important;
    padding:13px 15px;
    border-radius:12px;
    box-shadow:var(--shadow);
}
[data-testid="stMetricLabel"] p {
    color:var(--muted) !important;
    font-weight:650;
}
[data-testid="stMetricValue"] {
    color:var(--text) !important;
    font-weight:750;
}
[data-testid="stTabs"] button[role="tab"] {
    color:var(--muted) !important;
    font-weight:650;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color:var(--accent) !important;
}
[data-baseweb="tab-highlight"] { background:var(--accent) !important; }

/* ============================================================
   EXPANDER STYLING
   ============================================================ */

div[data-testid="stExpander"] details {
    background:var(--panel) !important;
    border:1px solid var(--border) !important;
    border-radius:12px !important;
    overflow:hidden;
}

/* Expander heading */
div[data-testid="stExpander"] details summary {
    background:var(--panel2) !important;
    color:var(--text) !important;
}

/* Expander heading text and icon */
div[data-testid="stExpander"] details summary p,
div[data-testid="stExpander"] details summary span,
div[data-testid="stExpander"] details summary svg {
    color:var(--text) !important;
    fill:var(--text) !important;
}

/* Hover and expanded state */
div[data-testid="stExpander"] details summary:hover,
div[data-testid="stExpander"] details[open] summary,
div[data-testid="stExpander"] details summary:focus {
    background:var(--panel2) !important;
    color:var(--text) !important;
}
[data-testid="stAlert"] {
    background:var(--panel) !important;
    color:var(--text) !important;
    border:1px solid var(--border) !important;
    border-radius:10px;
}

/* Download buttons */
[data-testid="stDownloadButton"] button,
[data-testid="stDownloadButton"] button[kind="secondary"],
[data-testid="stDownloadButton"] button[kind="primary"] {
    background: var(--tag-bg) !important;
    background-color: var(--tag-bg) !important;
    color: var(--tag-text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
    font-weight: 700 !important;
    box-shadow: none !important;
}

/* Download button text and icons */
[data-testid="stDownloadButton"] button *,
[data-testid="stDownloadButton"] button svg {
    color: var(--tag-text) !important;
    fill: var(--tag-text) !important;
}

/* Download button hover */
[data-testid="stDownloadButton"] button:hover {
    background: var(--tag-bg) !important;
    background-color: var(--tag-bg) !important;
    border-color: var(--accent) !important;
    filter: brightness(0.95);
}

a { color:var(--accent) !important; }
[data-testid="stPlotlyChart"] {
    border:1px solid var(--border);
    border-radius:12px;
    overflow:hidden;
    box-shadow:var(--shadow);
}
hr { border-color:var(--border) !important; }

/* HERO SECTION - MODE RESPONSIVE GRADIENT */

.hero {
    padding: 1.15rem 1.4rem;
    border-radius: 15px;
    border: 1px solid var(--border);
    background: linear-gradient(
        115deg,
        var(--hero-start),
        var(--hero-end)
    ) !important;
    color: var(--hero-text) !important;
    margin-bottom: 1rem;
    overflow: hidden;
    box-shadow: var(--shadow);
    transition: background 0.3s ease;
}

.hero h1 {
    color: var(--hero-text) !important;
    margin: 0;
    font-size: 1.8rem;
    font-weight: 800;
}

.hero p {
    color: var(--hero-text) !important;
    opacity: 0.94;
    margin: 0.35rem 0 0;
    font-size: 1rem;
}


.page-head {
    border-bottom:1px solid var(--border);
    padding-bottom:.9rem;
    margin-bottom:1rem;
}
.page-title {
    color:var(--text);
    font-size:1.65rem;
    font-weight:800;
}
.page-sub {
    color:var(--muted);
    font-size:.9rem;
    margin-top:.2rem;
}
.section-title {
    color:var(--text);
    font-size:1.08rem;
    font-weight:750;
    margin-top:.55rem;
}
.section-sub {
    color:var(--muted);
    font-size:.85rem;
    line-height:1.5;
    margin:.15rem 0 .7rem;
}
.kpi-grid {
    display:grid;
    gap:12px;
    grid-template-columns:repeat(3,minmax(0,1fr));
    margin-bottom:12px;
}
.kpi {
    background:var(--panel);
    border:1px solid var(--border);
    border-radius:12px;
    padding:.9rem 1rem;
    box-shadow:var(--shadow);
    min-width:0;
}
.kpi-label {
    color:var(--muted);
    font-size:.78rem;
    font-weight:650;
}
.kpi-value {
    color:var(--text);
    font-size:1.48rem;
    font-weight:800;
    margin:.3rem 0 .15rem;
    font-variant-numeric:tabular-nums;
    overflow-wrap:anywhere;
}
.kpi-note {
    color:var(--muted);
    font-size:.74rem;
}
.kpi-grid.small .kpi {
    background:var(--panel2);
    box-shadow:none;
    padding:.7rem 1rem;
}
.kpi-grid.small .kpi-value { font-size:1.12rem; }
.table-wrap {
    background:var(--panel);
    border:1px solid var(--border);
    border-radius:11px;
    overflow:auto;
    max-height:560px;
    margin:.3rem 0 1rem;
}
.table-wrap table {
    width:100%;
    border-collapse:collapse;
    margin:0;
    font-size:.82rem;
    color:var(--text);
}
.table-wrap th {
    position:sticky;
    top:0;
    background:var(--panel2);
    color:var(--muted);
    font-weight:700;
    text-align:left;
    white-space:nowrap;
    padding:.65rem .85rem;
    border:0;
}
.table-wrap td {
    color:var(--text);
    white-space:nowrap;
    padding:.58rem .85rem;
    border:0;
    border-top:1px solid var(--border);
}
.table-wrap .num {
    text-align:right;
    font-variant-numeric:tabular-nums;
}
.table-wrap tbody tr:hover td { background:var(--panel2); }
.note {
    background:var(--panel2);
    border-radius:10px;
    padding:.8rem 1rem;
    color:var(--text);
    font-size:.85rem;
    line-height:1.5;
}
.footer {
    color:var(--muted);
    font-size:.76rem;
    border-top:1px solid var(--border);
    margin-top:2rem;
    padding-top:1rem;
}
@media(max-width:900px) {
    .kpi-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
}
@media(max-width:520px) {
    .kpi-grid { grid-template-columns:1fr; }
}

/* ============================================================
   THEME CONTRAST PATCH: alerts, tabs, charts and interactive areas
   ============================================================ */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    opacity:1 !important;
}
[data-testid="stAlert"] svg {
    fill:var(--accent) !important;
    color:var(--accent) !important;
}
/* Streamlit may render some alert types with a tinted surface; preserve
   readable foreground text regardless of the alert variant. */
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] a {
    color:var(--accent) !important;
}

/* Consistent readable text for all buttons, including Ask Data controls. */
.stButton > button,
[data-testid="stFormSubmitButton"] > button,
[data-testid="stDownloadButton"] > button {
    color:var(--text) !important;
    border-color:var(--border) !important;
}
.stButton > button *,
[data-testid="stFormSubmitButton"] > button * {
    color:inherit !important;
    -webkit-text-fill-color:currentColor !important;
}

/* Keep tab labels visible and clearly identify the active tab. */
[data-testid="stTabs"] [role="tab"] p,
[data-testid="stTabs"] [role="tab"] span {
    color:var(--muted) !important;
    -webkit-text-fill-color:var(--muted) !important;
    opacity:1 !important;
}
[data-testid="stTabs"] [role="tab'][aria-selected="true"] p,
[data-testid="stTabs"] [role="tab'][aria-selected="true"] span {
    color:var(--accent) !important;
    -webkit-text-fill-color:var(--accent) !important;
    font-weight:800 !important;
}

/* Plotly chart title, axes, legends and labels use the selected palette. */
[data-testid="stPlotlyChart"] .main-svg text,
[data-testid="stPlotlyChart"] .gtitle,
[data-testid="stPlotlyChart"] .xtitle,
[data-testid="stPlotlyChart"] .ytitle {
    fill:var(--text) !important;
}
[data-testid="stPlotlyChart"] .gtitle {
    font-weight:750 !important;
}

/* Data editor/table controls and pagination stay legible in both themes. */
[data-testid="stDataFrame"],
[data-testid="stTable"],
[data-testid="stNumberInput"] button,
[data-testid="stSelectbox"] button {
    color:var(--text) !important;
}
[data-testid="stDataFrame"] *,
[data-testid="stTable"] * {
    color:var(--text) !important;
}

/* ============================================================
   FINAL CONTRAST FIX: all five dashboard tabs + sidebar
   These rules intentionally style presentation only; they do
   not change data, calculations, widget keys or interactions.
   ============================================================ */

/* Alerts and callouts (st.info / st.warning / st.success / st.error). */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] strong,
[data-testid="stAlert"] a {
    background-color:var(--panel) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    opacity:1 !important;
}
[data-testid="stAlert"] {
    border:1px solid var(--border) !important;
    border-radius:10px !important;
}

/* Inputs: cover the outer widget, BaseWeb control and native field. */
[data-testid="stTextInput"],
[data-testid="stNumberInput"],
[data-testid="stTextArea"],
[data-testid="stTextInput"] > div,
[data-testid="stNumberInput"] > div,
[data-testid="stTextArea"] > div,
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stTextArea"] [data-baseweb="textarea"],
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {
    background:var(--panel) !important;
    background-color:var(--panel) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    border-color:var(--border) !important;
    caret-color:var(--text) !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stNumberInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color:var(--muted) !important;
    -webkit-text-fill-color:var(--muted) !important;
    opacity:1 !important;
}

/* Sidebar filter labels, select surfaces, tags and clear/remove icons. */
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
}
[data-testid="stSidebar"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [role="combobox"] {
    background:var(--panel) !important;
    background-color:var(--panel) !important;
    color:var(--text) !important;
    border-color:var(--border) !important;
}
[data-testid="stSidebar"] [data-baseweb="tag"],
[data-testid="stSidebar"] [data-baseweb="tag"] * {
    background:var(--tag-bg) !important;
    color:var(--tag-text) !important;
    -webkit-text-fill-color:var(--tag-text) !important;
    fill:var(--tag-text) !important;
}
[data-testid="stSidebar"] [data-baseweb="tag"] button,
[data-testid="stSidebar"] [data-baseweb="tag"] svg {
    color:var(--tag-text) !important;
    fill:var(--tag-text) !important;
}

/* Buttons, including Ask the Data submit and clear controls. */
.stButton > button,
[data-testid="stFormSubmitButton"] button,
[data-testid="stDownloadButton"] button,
[data-testid="stNumberInput"] button,
[data-testid="stSelectbox"] button {
    background:var(--panel2) !important;
    background-color:var(--panel2) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    border:1px solid var(--border) !important;
}
.stButton > button:hover,
[data-testid="stFormSubmitButton"] button:hover,
[data-testid="stDownloadButton"] button:hover {
    border-color:var(--accent) !important;
    filter:brightness(1.04);
}
.stButton > button *,
[data-testid="stFormSubmitButton"] button *,
[data-testid="stDownloadButton"] button * {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    fill:var(--text) !important;
}

/* Tab titles, headings and supporting copy. */
[data-testid="stTabs"] [role="tab"] p,
[data-testid="stTabs"] [role="tab"] span,
[data-testid="stSubheader"] p,
[data-testid="stHeader"] *,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4 {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    opacity:1 !important;
}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] *,
[data-testid="stMarkdownContainer"] small {
    color:var(--muted) !important;
    -webkit-text-fill-color:var(--muted) !important;
    opacity:1 !important;
}

/* Forecast and other Plotly charts: readable title, axes, ticks,
   legend and hover text. Plotly layout is also themed in render_plot(). */
[data-testid="stPlotlyChart"] .main-svg text,
[data-testid="stPlotlyChart"] .gtitle,
[data-testid="stPlotlyChart"] .xtitle,
[data-testid="stPlotlyChart"] .ytitle,
[data-testid="stPlotlyChart"] .legend text,
[data-testid="stPlotlyChart"] .infolayer text {
    fill:var(--text) !important;
    color:var(--text) !important;
}
[data-testid="stPlotlyChart"] .gtitle {
    font-weight:750 !important;
}

/* Order Explorer pagination and select controls. */
[data-testid="stNumberInput"] button svg,
[data-testid="stSelectbox"] svg {
    fill:var(--text) !important;
    color:var(--text) !important;
}


/* ============================================================
   HARD OVERRIDE: sidebar + Experiment Lab theme responsiveness
   Uses the CSS variables rebuilt from the Appearance selector.
   ============================================================ */

/* Sidebar surfaces: Streamlit has multiple nested sidebar layers. */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebar"] > div:first-child,
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"],
[data-testid="stSidebar"] section {
    background:var(--sidebar) !important;
    background-color:var(--sidebar) !important;
    color:var(--text) !important;
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"],
[data-testid="stSidebar"] [data-testid="stElementContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color:var(--text) !important;
}

/* All sidebar filter widgets, including BaseWeb's inner layers. */
[data-testid="stSidebar"] [data-testid="stMultiSelect"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] > div,
[data-testid="stSidebar"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"],
[data-testid="stSidebar"] [data-baseweb="select"] input {
    background:var(--panel) !important;
    background-color:var(--panel) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    border-color:var(--border) !important;
    box-shadow:none !important;
}
[data-testid="stSidebar"] [data-baseweb="tag"],
[data-testid="stSidebar"] [data-baseweb="tag"] > span,
[data-testid="stSidebar"] [data-baseweb="tag"] > div,
[data-testid="stSidebar"] [data-baseweb="tag"] span,
[data-testid="stSidebar"] [data-baseweb="tag"] p {
    background:var(--tag-bg) !important;
    background-color:var(--tag-bg) !important;
    color:var(--tag-text) !important;
    -webkit-text-fill-color:var(--tag-text) !important;
    border-color:var(--border) !important;
    opacity:1 !important;
}
[data-testid="stSidebar"] [data-baseweb="tag"] svg,
[data-testid="stSidebar"] [data-baseweb="tag"] button,
[data-testid="stSidebar"] [data-baseweb="tag"] button svg {
    color:var(--tag-text) !important;
    fill:var(--tag-text) !important;
    background:transparent !important;
    opacity:1 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] input::placeholder {
    color:var(--muted) !important;
    -webkit-text-fill-color:var(--muted) !important;
}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label *,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    opacity:1 !important;
}
[data-testid="stSidebar"] [data-baseweb="popover"],
[data-testid="stSidebar"] [data-baseweb="popover"] *,
[data-testid="stSidebar"] [role="listbox"],
[data-testid="stSidebar"] [role="option"] {
    background:var(--panel) !important;
    background-color:var(--panel) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
}
[data-testid="stSidebar"] [role="option"][aria-selected="true"] {
    background:var(--panel2) !important;
    color:var(--text) !important;
}

/* Appearance radio and other sidebar controls. */
[data-testid="stSidebar"] [role="radiogroup"] *,
[data-testid="stSidebar"] [role="radio"] {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
}
[data-testid="stSidebar"] [role="radio"] > div:first-child {
    border-color:var(--accent) !important;
}

/* Experiment Lab: headings, copy, metrics, tables and alerts. */
[data-testid="stTabs"] [role="tabpanel"] h1,
[data-testid="stTabs"] [role="tabpanel"] h2,
[data-testid="stTabs"] [role="tabpanel"] h3,
[data-testid="stTabs"] [role="tabpanel"] h4,
[data-testid="stTabs"] [role="tabpanel"] p,
[data-testid="stTabs"] [role="tabpanel"] li,
[data-testid="stTabs"] [role="tabpanel"] label,
[data-testid="stTabs"] [role="tabpanel"] span,
[data-testid="stTabs"] [role="tabpanel"] strong {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    opacity:1 !important;
}
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stCaptionContainer"],
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stCaptionContainer"] * {
    color:var(--muted) !important;
    -webkit-text-fill-color:var(--muted) !important;
    opacity:1 !important;
}
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stMetric"],
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stMetric"] > div {
    background:var(--panel) !important;
    background-color:var(--panel) !important;
    border-color:var(--border) !important;
}
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stMetricLabel"] *,
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stMetricValue"] * {
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
}
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"],
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] > div,
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] * {
    background-color:var(--panel) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    border-color:var(--border) !important;
    opacity:1 !important;
}
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stDataFrame"],
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stTable"] {
    background:var(--panel) !important;
    color:var(--text) !important;
}
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stPlotlyChart"] {
    background:var(--panel) !important;
    color:var(--text) !important;
}


/* ============================================================
   SUBMISSION FIX: sidebar multiselects + Experiment Lab warning
   These overrides are deliberately last so BaseWeb/Streamlit
   defaults cannot reintroduce dark fields or red chips in Light mode.
   ============================================================ */
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [role="combobox"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="value-container"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="input"] {
    background:var(--panel) !important;
    background-color:var(--panel) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    border-color:var(--border) !important;
    box-shadow:none !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] > span,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] > div {
    background:var(--tag-bg) !important;
    background-color:var(--tag-bg) !important;
    color:var(--tag-text) !important;
    -webkit-text-fill-color:var(--tag-text) !important;
    border:1px solid var(--border) !important;
    border-radius:7px !important;
    box-shadow:none !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] *,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] button,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] svg {
    color:var(--tag-text) !important;
    -webkit-text-fill-color:var(--tag-text) !important;
    fill:var(--tag-text) !important;
    background:transparent !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] svg {
    color:var(--muted) !important;
    fill:var(--muted) !important;
}

/* Keep the Experiment Lab statistical caveat readable in both themes. */
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"],
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] > div,
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] p,
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] span,
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] strong {
    background:var(--panel) !important;
    background-color:var(--panel) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    opacity:1 !important;
}
[data-testid="stTabs"] [role="tabpanel"] [data-testid="stAlert"] {
    border:1px solid var(--border) !important;
    border-left:4px solid var(--accent) !important;
    border-radius:10px !important;
}



/* FINAL VISIBILITY OVERRIDES — sidebar filters + Experiment Lab callouts */
/* Keep the BaseWeb multiselect surface consistent with the selected theme. */
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="select"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [role="combobox"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="value-container"] {
    background: var(--panel) !important;
    background-color: var(--panel) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] input,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] input::placeholder {
    color: var(--muted) !important;
    -webkit-text-fill-color: var(--muted) !important;
    background: transparent !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="tag"],
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="tag"] > span {
    background: var(--tag-bg) !important;
    background-color: var(--tag-bg) !important;
    color: var(--tag-text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 7px !important;
    opacity: 1 !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="tag"] *,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="tag"] svg,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="tag"] button {
    color: var(--tag-text) !important;
    fill: var(--tag-text) !important;
    -webkit-text-fill-color: var(--tag-text) !important;
    opacity: 1 !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] svg {
    color: var(--muted) !important;
    fill: var(--muted) !important;
    opacity: 1 !important;
}

/* Streamlit alerts can retain their own warning tint; override the complete
   alert surface and text so the Experiment Lab caveat is readable in both themes. */
.stApp [data-testid="stAlert"],
.stApp [data-testid="stAlert"] > div,
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stAlert"] [data-testid="stAlertContent"] {
    background: var(--panel) !important;
    background-color: var(--panel) !important;
    border-color: var(--border) !important;
    opacity: 1 !important;
}
.stApp [data-testid="stAlert"],
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] span,
.stApp [data-testid="stAlert"] strong,
.stApp [data-testid="stAlert"] li,
.stApp [data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    opacity: 1 !important;
}
.stApp [data-testid="stAlert"] svg {
    color: var(--accent) !important;
    fill: var(--accent) !important;
}
.stApp [data-testid="stAlert"] a {
    color: var(--accent) !important;
    -webkit-text-fill-color: var(--accent) !important;
    text-decoration: underline !important;
}

"""

st.markdown(
    f"<style>{css_vars}{CSS}</style>",
    unsafe_allow_html=True
)


# ---------------------- Data utilities -----------------------

def read_optional_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    try:
        return pd.read_csv(path)
    except Exception as exc:
        st.error(f"Could not read {path.name}: {exc}")
        return None


def parse_ist_timestamp(value):
    """Naive values are treated as IST wall-clock values; aware values convert to IST.

    IMPORTANT: If your source CSV stores naive UTC timestamps instead, replace
    ts.tz_localize('Asia/Kolkata') with ts.tz_localize('UTC').tz_convert('Asia/Kolkata').
    """
    if pd.isna(value):
        return pd.NaT
    try:
        ts = pd.Timestamp(value)
        if ts.tzinfo is None:
            return ts.tz_localize("Asia/Kolkata")
        return ts.tz_convert("Asia/Kolkata")
    except (TypeError, ValueError):
        return pd.NaT


def parse_bool_series(series: pd.Series) -> pd.Series:
    mapping = {
        "true": True, "1": True, "yes": True, "y": True,
        "false": False, "0": False, "no": False, "n": False,
    }
    normalized = series.astype("string").str.strip().str.lower()
    return normalized.map(mapping).astype("boolean")


@st.cache_data(show_spinner="Loading cleaned delivered orders…")
def load_data():
    orders_path = DATA_DIR / "cleaned_delivered_orders.csv.gz"
    assignment_path = DATA_DIR / "experiment_assignment.csv"

    if not orders_path.exists():
        raise FileNotFoundError(
            f"Missing file: {orders_path}. Put cleaned_delivered_orders.csv.gz in the project's data folder."
        )

    orders = pd.read_csv(orders_path, compression="gzip")
    required = {
        "order_id", "customer_id", "city", "created_at_ist", "gmv", "contribution"
    }
    missing = sorted(required - set(orders.columns))
    if missing:
        raise ValueError(
            "Cleaned orders file is missing required columns: " + ", ".join(missing)
        )

    orders["customer_id"] = orders["customer_id"].astype("string").str.strip()

    # Validate Order IDs.
    orders["order_id"] = orders["order_id"].astype("string").str.strip()

    if (
        orders["order_id"].isna()
        | orders["order_id"].eq("")
    ).any():
        raise ValueError(
            "Missing or blank order_id values found in the cleaned orders dataset."
        )

    if orders["order_id"].duplicated().any():
        duplicate_count = int(orders["order_id"].duplicated().sum())

        raise ValueError(
            f"Found {duplicate_count:,} duplicate order rows. "
            "The dashboard expects one row per order. "
            "Resolve duplicates in the cleaning notebook before loading the data."
        )

    orders["created_at_ist"] = orders["created_at_ist"].map(parse_ist_timestamp)
    orders = orders.dropna(subset=["created_at_ist"]).copy()

    if "launch" in orders.columns:
        launch_flag = (
            orders["launch"].astype("string").str.strip().str.lower()
            .isin(["true", "1", "yes", "y"])
        )

        # An explicit launch flag is authoritative when it is present.
        orders = orders[launch_flag].copy()

    else:
        orders = orders[
            orders["created_at_ist"] >= LAUNCH_TS
        ].copy()

    # Keep financial missing values as missing. Do not silently convert them to zero.
    numeric_columns = [
        "gmv", "net_gmv", "contribution", "discount", "delivery_fee",
        "rider_cost", "packaging_cost", "night_store_cost_alloc",
        "refund_gmv", "promised_minutes", "delivered_minutes",
    ]

    numeric_invalid_counts = {}

    for column in numeric_columns:
        if column in orders.columns:
            original = orders[column]
            converted = pd.to_numeric(original, errors="coerce")

            numeric_invalid_counts[column] = int(
                (original.notna() & converted.isna()).sum()
            )

            orders[column] = converted

    if "on_time" in orders.columns:
        orders["on_time"] = parse_bool_series(orders["on_time"])

    orders["hour"] = orders["created_at_ist"].dt.hour
    orders["is_night"] = orders["hour"].between(0, 3)
    orders["hour_band"] = pd.cut(
        orders["hour"],
        bins=[-1, 3, 5, 21, 23],
        labels=HOUR_BANDS,
    ).astype("string")
    orders["week"] = (
        orders["created_at_ist"]
        .dt.tz_localize(None)
        .dt.to_period("W-SUN")
        .map(lambda p: p.start_time.date().isoformat())
    )

    # Experiment assignment is optional for the operational dashboard.
    assignment = read_optional_csv(assignment_path)
    if assignment is not None:
        needed = {"customer_id", "experiment_group"}
        if not needed.issubset(assignment.columns):
            raise ValueError(
                "experiment_assignment.csv must contain customer_id and experiment_group."
            )
        orders["customer_id"] = (
        orders["customer_id"].astype("string").str.strip()
        )
        assignment["customer_id"] = (
            assignment["customer_id"].astype("string").str.strip()
        )

        assignment = assignment[["customer_id", "experiment_group"]].copy()

        # Standardise customer IDs and experiment group names.
        assignment["customer_id"] = (
            assignment["customer_id"].astype("string").str.strip()
        )

        assignment["experiment_group"] = (
            assignment["experiment_group"].astype("string").str.strip().str.lower()
        )

        # Reject missing or blank customer IDs.
        if (
            assignment["customer_id"].isna()
            | assignment["customer_id"].eq("")
        ).any():
            raise ValueError(
                "Missing or blank customer_id values found in experiment_assignment.csv."
            )

        # Reject missing or blank experiment groups.
        if (
            assignment["experiment_group"].isna()
            | assignment["experiment_group"].eq("")
        ).any():
            raise ValueError(
                "Missing or blank experiment_group values found in experiment_assignment.csv."
            )

        # Only the two expected experiment groups are allowed.
        valid_groups = {"free_delivery", "control"}

        invalid_groups = (
            set(assignment["experiment_group"].dropna().unique())
            - valid_groups
        )

        if invalid_groups:
            raise ValueError(
                "Invalid experiment_group values found: "
                + ", ".join(sorted(invalid_groups))
                + ". Expected only 'free_delivery' and 'control'."
            )

        # A customer must have only one assignment.
        if assignment["customer_id"].duplicated().any():
            raise ValueError(
                "Duplicate customer_id values found in experiment_assignment.csv. "
                "Resolve conflicting assignments instead of silently choosing one."
            )
        
        orders = orders.drop(columns=["experiment_group"], errors="ignore").merge(
            assignment,
            on="customer_id",
            how="left",
            validate="many_to_one",
        )
    elif "experiment_group" not in orders.columns:
        orders["experiment_group"] = pd.NA
    else:
        orders["experiment_group"] = (
            orders["experiment_group"].astype("string").str.strip().str.lower()
        )

    orders["experiment_group"] = orders["experiment_group"].fillna("Unassigned")
    return orders, assignment, numeric_invalid_counts


@st.cache_data(show_spinner=False)  
def load_output(filename: str):
    return read_optional_csv(OUTPUT_DIR / filename)


# ---------------------- Formatting ---------------------------

def money(value):
    if pd.isna(value):
        return "—"
    return f"{'-' if value < 0 else ''}₹{abs(float(value)):,.2f}"


def money_compact(value):
    if pd.isna(value):
        return "—"
    number = abs(float(value))
    sign = "-" if value < 0 else ""
    if number >= 10_000_000:
        return f"{sign}₹{number / 10_000_000:,.2f} Cr"
    if number >= 100_000:
        return f"{sign}₹{number / 100_000:,.2f} L"
    return f"{sign}₹{number:,.0f}"


def number(value):
    return "—" if pd.isna(value) else f"{value:,.0f}"


def decimal(value):
    return "—" if pd.isna(value) else f"{value:,.2f}"


def pct(value):
    return "—" if pd.isna(value) else f"{value:.1f}%"


def section(title, subtitle=""):
    html = f'<div class="section-title">{escape(str(title))}</div>'
    if subtitle:
        html += f'<div class="section-sub">{escape(str(subtitle))}</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_kpis(items, small=False):
    cards = []
    for label, value, note in items:
        cards.append(
            '<div class="kpi">'
            f'<div class="kpi-label">{escape(str(label))}</div>'
            f'<div class="kpi-value">{escape(str(value))}</div>'
            f'<div class="kpi-note">{escape(str(note))}</div>'
            '</div>'
        )
    class_name = "kpi-grid small" if small else "kpi-grid"
    st.markdown(
        f'<div class="{class_name}">{"".join(cards)}</div>',
        unsafe_allow_html=True,
    )


def show_table(data: pd.DataFrame, columns: dict):
    """Render a compact theme-aware HTML table.

    columns format: {column_name: (display_label, formatter_or_None)}
    """
    if data.empty:
        st.info("No records available for this table.")
        return

    present = {key: spec for key, spec in columns.items() if key in data.columns}
    if not present:
        st.info("No displayable columns are available.")
        return

    headers = []
    for label, formatter in present.values():
        headers.append(
            f'<th class="{"num" if formatter else ""}">{escape(str(label))}</th>'
        )

    rows = []
    for record in data[list(present)].itertuples(index=False, name=None):
        cells = []
        for value, (_, formatter) in zip(record, present.values()):
            if formatter is not None:
                try:
                    rendered = formatter(value)
                except (TypeError, ValueError):
                    rendered = "—"
                css_class = "num"
            else:
                rendered = "—" if pd.isna(value) else str(value)
                css_class = ""
            cells.append(
                f'<td class="{css_class}">{escape(str(rendered))}</td>'
            )
        rows.append("<tr>" + "".join(cells) + "</tr>")

    st.markdown(
        '<div class="table-wrap"><table><thead><tr>'
        + "".join(headers)
        + "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>",
        unsafe_allow_html=True,
    )


def render_plot(fig, key, height=370, show_legend=None):
    fig.update_layout(
        template="plotly_dark" if appearance == "Dark" else "plotly_white",
        paper_bgcolor=C["panel"],
        plot_bgcolor=C["panel"],
        colorway=[C["blue"], C["accent"], C["gold"], C["red"], C["green"]],
        font=dict(family="Inter, Arial, sans-serif", size=13, color=C["text"]),
        title=dict(font=dict(family="Inter, Arial, sans-serif", size=19, color=C["text"])),
        height=height,
        margin=dict(l=18, r=18, t=68, b=22),
        legend=dict(
            title_text="",
            font=dict(color=C["muted"]),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=C["panel2"],
            bordercolor=C["border"],
            font=dict(color=C["text"]),
        ),
    )
    if show_legend is not None:
        fig.update_layout(showlegend=show_legend)
    fig.update_xaxes(
        gridcolor=C["grid"],
        zerolinecolor=C["border"],
        linecolor=C["border"],
        tickfont=dict(color=C["muted"]),
        title_font=dict(color=C["text"], size=13),
        automargin=True,
    )
    fig.update_yaxes(
        gridcolor=C["grid"],
        zerolinecolor=C["border"],
        linecolor=C["border"],
        tickfont=dict(color=C["muted"]),
        title_font=dict(color=C["text"], size=13),
        automargin=True,
    )
    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key,
        config={"displaylogo": False, "displayModeBar": False},
    )


# ---------------- Experiment statistics ----------------------

def wilson_interval(successes: int, sample_size: int, z: float = 1.96):
    if (
        not np.isfinite(successes)
        or not np.isfinite(sample_size)
        or not np.isfinite(z)
    ):
        return np.nan, np.nan

    if sample_size <= 0 or z <= 0:
        return np.nan, np.nan

    if int(successes) != successes or int(sample_size) != sample_size:
        return np.nan, np.nan

    if successes < 0 or successes > sample_size:
        return np.nan, np.nan

    p = successes / sample_size

    denominator = 1 + z * z / sample_size

    centre = (
        p + z * z / (2 * sample_size)
    ) / denominator

    half = (
        z
        * math.sqrt(
            (p * (1 - p) / sample_size)
            + (z * z / (4 * sample_size * sample_size))
        )
        / denominator
    )

    return max(0, centre - half), min(1, centre + half)


def two_prop_pvalue(x1, n1, x0, n0):
    values = [x1, n1, x0, n0]

    if not all(np.isfinite(v) for v in values):
        return np.nan

    if n1 <= 0 or n0 <= 0:
        return np.nan

    if any(float(v) != int(v) for v in values):
        return np.nan

    if x1 < 0 or x0 < 0 or x1 > n1 or x0 > n0:
        return np.nan

    pooled = (x1 + x0) / (n1 + n0)

    standard_error = math.sqrt(
        pooled * (1 - pooled) * (1 / n1 + 1 / n0)
    )

    if standard_error == 0:
        return 1.0

    z_score = abs(x1 / n1 - x0 / n0) / standard_error

    return math.erfc(z_score / math.sqrt(2))


def build_user_experiment(orders, assignment):
    if assignment is None:
        return None

    if not {"customer_id", "experiment_group"}.issubset(assignment.columns):
        return None

    assigned = assignment[["customer_id", "experiment_group"]].copy()

    assigned["customer_id"] = (
        assigned["customer_id"].astype("string").str.strip()
    )

    assigned["experiment_group"] = (
        assigned["experiment_group"].astype("string").str.strip().str.lower()
    )

    # Calculate night-time outcomes at customer level.
    night_metrics = (
        orders[orders["is_night"]]
        .groupby("customer_id")
        .agg(
            night_orders=("order_id", "nunique"),
            night_gmv=("gmv", lambda s: s.sum(min_count=1)),
            valid_night_gmv_orders=("gmv", "count"),
            night_margin=("contribution", lambda s: s.sum(min_count=1)),
            valid_night_margin_orders=("contribution", "count"),
        )
        .reset_index()
    )

    users = assigned.merge(
        night_metrics,
        on="customer_id",
        how="left",
        validate="one_to_one",
    )

    # No night orders means zero night orders.
    users["night_orders"] = users["night_orders"].fillna(0).astype(int)

    no_night_orders = users["night_orders"].eq(0)

    users.loc[no_night_orders, ["night_gmv", "night_margin"]] = 0

    users["night_converted"] = (
        users["night_orders"].gt(0).astype(int)
    )

    return users


# ------------------------ Load data --------------------------

try:
    df, assignment, numeric_invalid_counts = load_data()
except Exception as exc:
    st.error(f"Dashboard data could not be loaded: {exc}")
    st.info(
        "Check that data/cleaned_delivered_orders.csv.gz exists and contains "
        "order_id, customer_id, city, created_at_ist, gmv and contribution."
    )
    st.stop()

if df.empty:
    st.error("The cleaned dataset contains no valid delivered orders after date/launch filtering.")
    st.stop()

# ---------------------- Header / filters ---------------------

st.markdown(
    '<div class="hero">'
    '<h1>🦉 Zippto Night Owl</h1>'
    '<p>Night Operations Intelligence · Profitability · Customer Behaviour · Experimentation</p>'
    '</div>',
    unsafe_allow_html=True,
)
st.caption(
    " · IST reporting · "
    "Night = 00:00–03:59 IST · Launch date = 28 Sep 2026"
)

st.sidebar.markdown("---")
st.sidebar.markdown('<div class="side-title">Explore the data</div>', unsafe_allow_html=True)
st.sidebar.caption("Filters apply to operational views and order-level analysis.")


def filter_options(column):
    return sorted(df[column].dropna().astype(str).unique().tolist())


city_options = filter_options("city")
hour_options = filter_options("hour_band")
week_options = filter_options("week")
group_options = filter_options("experiment_group")

selected_cities = st.sidebar.multiselect("City", city_options, default=city_options)
selected_hours = st.sidebar.multiselect("Hour band", hour_options, default=hour_options)
selected_weeks = st.sidebar.multiselect("Week commencing", week_options, default=week_options)
selected_groups = st.sidebar.multiselect(
    "Experiment group", group_options, default=group_options
)

filtered = df[
    df["city"].astype(str).isin(selected_cities)
    & df["hour_band"].astype(str).isin(selected_hours)
    & df["week"].astype(str).isin(selected_weeks)
    & df["experiment_group"].astype(str).isin(selected_groups)
].copy()
st.caption(
    f"Active filters: {len(selected_cities)} cities · "
    f"{len(selected_hours)} hour bands · "
    f"{len(selected_weeks)} weeks · "
    f"{len(selected_groups)} experiment groups · "
    f"{len(filtered):,} matching orders"
)

st.sidebar.divider()
st.sidebar.caption(f"{len(df):,} valid delivered orders in the loaded cohort.")
st.sidebar.caption("Night: 00:00–03:59. Day: all remaining hours.")
unassigned_count = int(df["experiment_group"].eq("Unassigned").sum())
if unassigned_count:
    st.sidebar.caption(f"{unassigned_count:,} orders have no experiment assignment.")

st.markdown(
    '<div class="page-head">'
    '<div class="page-title">Night Owl Performance</div>'
    '<div class="page-sub">Demand, delivery experience, unit economics and experiment results</div>'
    '</div>',
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No orders match the selected filters. Widen one or more sidebar filters.")

# Full cohort metrics must remain independent of operational filters.
night_full = df[df["is_night"]]
night_customer_counts = night_full.groupby("customer_id")["order_id"].nunique()
official_repeat_rate = (
    100 * night_customer_counts.ge(2).mean()
    if len(night_customer_counts)
    else np.nan
)

# -------------------------- Tabs -----------------------------

tabs = st.tabs([
    "Executive Overview",
    "12 Business Questions",
    "Night vs Day",
    "Unit Economics",
    "Experiment Lab",
    "Demand Forecast",
    "Data Quality",
    "Ask the Data",
    "Order Explorer",
])

# ==================== 1. Executive Overview ==================

with tabs[0]:
    st.subheader("Executive Overview")
    if not filtered.empty:
        night = filtered[filtered["is_night"]]
        total_orders = filtered["order_id"].nunique()
        gross_gmv = filtered["gmv"].sum(min_count=1)
        net_gmv = (
            filtered["net_gmv"].sum(min_count=1)
            if "net_gmv" in filtered.columns else np.nan
        )
        night_customer_orders = night.groupby("customer_id")["order_id"].nunique()
        filtered_repeat = (
            100 * night_customer_orders.ge(2).mean()
            if len(night_customer_orders) else np.nan
        )
        on_time_rate = (
            filtered["on_time"].mean() * 100
            if "on_time" in filtered.columns else np.nan
        )

        night_order_count = night["order_id"].nunique()

        night_order_percentage = (
            100 * night_order_count / total_orders
            if total_orders else np.nan
        )

        render_kpis([
            ("Delivered orders · filtered", number(total_orders), "Cleaned delivered orders"),
            ("Gross GMV", money_compact(gross_gmv), f"Exact: {money(gross_gmv)}"),
            ("Net GMV", money_compact(net_gmv), f"Exact: {money(net_gmv)}"),
            ("Average order value", money(filtered["gmv"].mean()), "Gross GMV per delivered order"),
            ("Contribution / order", money(filtered["contribution"].mean()), "Supplied contribution field"),
            ("On-time delivery", pct(on_time_rate), "Missing values excluded"),
            (
                "Night orders",
                number(night_order_count),
                f"{pct(night_order_percentage)} of selected orders",
            ),
            ("Night repeat rate · filtered", pct(filtered_repeat), "Night customers with 2+ night orders"),
            ("Weeks with orders", number(filtered["week"].nunique()), "Current filter selection"),
        ])

        left, right = st.columns(2)
        with left:
            weekly = (
                filtered.groupby(["week", "hour_band"], observed=False)
                .agg(orders=("order_id", "nunique"))
                .reset_index()
            )
            fig = px.line(
                weekly, x="week", y="orders", color="hour_band",
                markers=True, title="Weekly delivered orders by hour band",
                color_discrete_map=BAND_COLORS,
            )
            fig.update_traces(line_width=2.5, marker_size=6)
            render_plot(fig, "overview_weekly", show_legend=True)
        with right:
            city_gmv = (
                filtered.groupby("city", as_index=False)
                .agg(net_gmv=("net_gmv", lambda s: s.sum(min_count=1)))
                if "net_gmv" in filtered.columns
                else filtered.groupby("city", as_index=False)
                .agg(gmv=("gmv", lambda s: s.sum(min_count=1)))
            )
            metric_col = "net_gmv" if "net_gmv" in city_gmv.columns else "gmv"
            fig = px.bar(
                city_gmv.sort_values(metric_col, ascending=False),
                x="city", y=metric_col, title=f"{metric_col.replace('_', ' ').title()} by city",
                color_discrete_sequence=[C["accent"]],
            )
            render_plot(fig, "overview_city_gmv")

        section("City and hour-band snapshot")
        city_hour = (
            filtered.groupby(["city", "hour_band"], observed=False)
            .agg(
                orders=("order_id", "nunique"),
                gross_gmv=("gmv", lambda s: s.sum(min_count=1)),
                contribution_per_order=("contribution", "mean"),
            )
            .reset_index()
        )
        if "net_gmv" in filtered.columns:
            net = (
                filtered.groupby(["city", "hour_band"], observed=False)
                .agg(net_gmv=("net_gmv", lambda s: s.sum(min_count=1)))
                .reset_index()
            )
            city_hour = city_hour.merge(net, on=["city", "hour_band"], how="left")
        cols = {
            "city": ("City", None),
            "hour_band": ("Hour band", None),
            "orders": ("Orders", number),
            "gross_gmv": ("Gross GMV", money),
            "net_gmv": ("Net GMV", money),
            "contribution_per_order": ("Contribution / order", money),
        }
        show_table(city_hour, cols)
    else:
        st.info("Select at least one city, hour band, week and experiment group to display metrics.")

    st.info(
        f"Official full-cohort night repeat rate: **{pct(official_repeat_rate)}**. "
        "This metric is calculated from the complete loaded cohort, independently of sidebar filters."
    )
    st.markdown(
        "**Management interpretation:** Compare incremental night demand with contribution "
        "margin, delivery reliability and repeat behaviour before recommending expansion."
    )

# =================== 2. Business Questions ==================

with tabs[1]:
    st.subheader("12 Business Questions · Validated Answers")
    answers = load_output("answers_12_questions.csv")
    if answers is None:
        st.warning(
            "Optional file not found: outputs/answers_12_questions.csv. "
            "Export the validated SQL/notebook answer table to this location."
        )
    else:
        show_table(
            answers,
            {
                col: (col.replace("_", " ").title(), None)
                for col in answers.columns
            }
)
        st.download_button(
            "Download 12-question answer table",
            answers.to_csv(index=False).encode("utf-8"),
            file_name="answers_12_questions.csv",
            mime="text/csv",
        )

# ======================== 3. Night vs Day ====================

with tabs[2]:
    st.subheader("Night vs Day Performance")
    if filtered.empty:
        st.info("No filtered data to compare.")
    else:
        comparison_source = filtered.assign(
            period=np.where(filtered["is_night"], "Night", "Day")
        )
        agg = {
            "orders": ("order_id", "nunique"),
            "aov": ("gmv", "mean"),
            "gross_gmv": ("gmv", lambda s: s.sum(min_count=1)),
            "contribution_per_order": ("contribution", "mean"),
        }

        if "net_gmv" in filtered.columns:
            agg["net_gmv"] = ("net_gmv", lambda s: s.sum(min_count=1))
        if "on_time" in filtered.columns:
            agg["on_time_pct"] = ("on_time", "mean")

        comparison = (
            comparison_source.groupby("period")
            .agg(**agg)
            .reindex(["Night", "Day"])
            .reset_index()
        )
        if "on_time_pct" in comparison.columns:
            comparison["on_time_pct"] *= 100

        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(
                comparison, x="period", y="orders", color="period",
                color_discrete_map=PERIOD_COLORS, title="Delivered orders: night vs day",
            )
            render_plot(fig, "dn_orders")
        with c2:
            fig = px.bar(
                comparison, x="period", y="aov", color="period",
                color_discrete_map=PERIOD_COLORS, title="Average order value",
            )
            render_plot(fig, "dn_aov")
        c3, c4 = st.columns(2)
        with c3:
            fig = px.bar(
                comparison, x="period", y="contribution_per_order", color="period",
                color_discrete_map=PERIOD_COLORS, title="Contribution per order",
            )
            fig.add_hline(y=0, line_color=C["muted"], line_width=1)
            render_plot(fig, "dn_contribution")
        with c4:
            if "on_time_pct" in comparison.columns:
                fig = px.bar(
                    comparison, x="period", y="on_time_pct", color="period",
                    color_discrete_map=PERIOD_COLORS, title="On-time delivery rate (%)",
                )
                fig.update_yaxes(range=[0, 110])
                render_plot(fig, "dn_ontime")
            else:
                st.info("The cleaned dataset does not contain an on_time column.")

        comparison_columns = {
            "period": ("Period", None),
            "orders": ("Delivered orders", number),
            "gross_gmv": ("Gross GMV", money),
            "net_gmv": ("Net GMV", money),
            "aov": ("AOV", money),
            "contribution_per_order": ("Contribution / order", money),
            "on_time_pct": ("On-time", pct),
        }
        show_table(comparison, comparison_columns)

        if "refund_gmv" in filtered.columns:
            refunds = (
                comparison_source.groupby("period")
                .agg(
                    gross_gmv=("gmv", lambda s: s.sum(min_count=1)),
                    refunded_gmv=("refund_gmv", lambda s: s.sum(min_count=1)),
                )
                .reindex(["Night", "Day"])
                .reset_index()
            )
            refunds["refund_rate_pct"] = (
                refunds["refunded_gmv"].abs()
                .div(refunds["gross_gmv"].replace(0, np.nan))
                * 100
            )
            section("Refund rate")
            show_table(refunds, {
                "period": ("Period", None),
                "gross_gmv": ("Gross GMV", money),
                "refunded_gmv": ("Refunded GMV", money),
                "refund_rate_pct": ("Refund rate", pct),
            })

# ======================= 4. Unit Economics ===================

with tabs[3]:
    st.subheader("Unit Economics & Profitability")
    if filtered.empty:
        st.info("No filtered data to analyse.")
    else:
        heat = filtered.pivot_table(
            index="city", columns="hour", values="contribution",
            aggfunc="mean", observed=False,
        ).reindex(columns=range(24))
        fig = px.imshow(
            heat,
            aspect="auto",
            color_continuous_scale=[
                [0.0, C["red"]], [0.5, C["gold"]], [1.0, C["green"]]
            ],
            color_continuous_midpoint=0,
            labels={"x": "Hour of day (IST)", "y": "City", "color": "₹ / order"},
            title="Contribution per order · city × hour",
        )
        render_plot(fig, "city_hour_heatmap", height=430)

        city_band = (
            filtered.groupby(["city", "hour_band"], observed=False)
            .agg(
                orders=("order_id", "nunique"),
                gross_gmv=("gmv", lambda s: s.sum(min_count=1)),
                contribution_total=("contribution", lambda s: s.sum(min_count=1)),
                contribution_per_order=("contribution", "mean"),
            )
            .reset_index()
        )
        fig = px.bar(
            city_band, x="city", y="contribution_per_order",
            color="hour_band", barmode="group",
            color_discrete_map=BAND_COLORS,
            title="Contribution per order by city and hour band",
        )
        fig.add_hline(y=0, line_color=C["muted"], line_width=1)
        render_plot(fig, "city_band_margin", show_legend=True)

        show_table(city_band, {
            "city": ("City", None),
            "hour_band": ("Hour band", None),
            "orders": ("Orders", number),
            "gross_gmv": ("Gross GMV", money),
            "contribution_total": ("Total contribution", money),
            "contribution_per_order": ("Contribution / order", money),
        })

        cost_columns = [
            col for col in [
                "gmv", "net_gmv", "discount", "delivery_fee", "rider_cost",
                "packaging_cost", "night_store_cost_alloc", "contribution",
            ]
            if col in filtered.columns
        ]
        if len(cost_columns) > 1:
            with st.expander("Inspect revenue and contribution inputs"):
                summary = filtered[cost_columns].describe().T
                summary.index.name = "field"
                summary = summary.reset_index()
                show_table(summary, {
                    "field": ("Field", None),
                    "count": ("Non-missing count", number),
                    "mean": ("Mean", decimal),
                    "std": ("Std. dev.", decimal),
                    "min": ("Min", decimal),
                    "25%": ("25%", decimal),
                    "50%": ("Median", decimal),
                    "75%": ("75%", decimal),
                    "max": ("Max", decimal),
                })

        st.markdown(
            '<div class="note">Contribution is displayed from the cleaned analysis dataset. '
            'The dashboard does not rebuild or change the project cost allocation. '
            'Review the notebook methodology before interpreting profitability.</div>',
            unsafe_allow_html=True,
        )

# ======================== 5. Experiment Lab ==================

with tabs[4]:
    st.subheader("Experiment Lab · Free Delivery vs Control")

    users = build_user_experiment(df, assignment)

    st.caption(
        "Experiment results use the complete assigned customer cohort "
        "and are independent of the operational sidebar filters."
    )


    if users is None:
        st.warning(
            "Experiment analysis requires data/experiment_assignment.csv with "
            "customer_id and experiment_group columns."
        )
    else:
        users["experiment_group"] = (
            users["experiment_group"].astype("string").str.strip().str.lower()
        )
        expected_groups = {"free_delivery", "control"}
        present_groups = set(users["experiment_group"].dropna().unique())

        if not expected_groups.issubset(present_groups):
            st.warning(
                "Expected experiment groups 'free_delivery' and 'control' were not both found. "
                f"Groups detected: {', '.join(sorted(present_groups)) or 'none'}."
            )
        else:
            summary_rows = []

            for group_name in ["free_delivery", "control"]:
                group_data = users[users["experiment_group"].eq(group_name)]
                n_users = len(group_data)

                converters = int(group_data["night_converted"].sum())

                low, high = wilson_interval(converters, n_users)

                night_order_total = group_data["night_orders"].sum()
                valid_margin_orders = int(
                    group_data["valid_night_margin_orders"].sum()
                )

                night_margin_per_user = (
                    group_data["night_margin"].sum(min_count=1) / n_users
                    if n_users > 0
                    and valid_margin_orders == int(night_order_total)
                    else np.nan
                )

                night_customer_data = group_data[
                    group_data["night_orders"].gt(0)
                ]

                valid_gmv_orders = group_data["valid_night_gmv_orders"].sum()

                summary_rows.append({
                    "group": group_name,
                    "assigned_users": n_users,
                    "night_converters": converters,

                    "night_conversion_pct": (
                        100 * converters / n_users if n_users else np.nan
                    ),

                    "conversion_ci_low_pct": 100 * low,
                    "conversion_ci_high_pct": 100 * high,

                    "night_orders": int(night_order_total),

                    "night_orders_per_assigned_user": (
                        night_order_total / n_users if n_users else np.nan
                    ),

                    "night_aov": (
                        group_data["night_gmv"].sum(min_count=1) / valid_gmv_orders
                        if valid_gmv_orders > 0 else np.nan
                    ),

                    "night_margin_per_assigned_user": night_margin_per_user,
                })

            experiment_summary = pd.DataFrame(summary_rows)
            show_table(experiment_summary, {
                "group": ("Group", None),
                "assigned_users": ("Assigned users", number),
                "night_converters": ("Night converters", number),
                "night_conversion_pct": ("Night conversion", pct),
                "conversion_ci_low_pct": ("CI lower", pct),
                "conversion_ci_high_pct": ("CI upper", pct),
                "night_orders": ("Night orders", number),
                "night_orders_per_assigned_user": ("Orders / assigned user", decimal),
                "night_aov": ("Night AOV", money),
                "night_margin_per_assigned_user": ("Night margin / assigned user", money),
            })

            indexed = experiment_summary.set_index("group")
            treatment = indexed.loc["free_delivery"]
            control = indexed.loc["control"]
            treatment_frequency = float(treatment["night_orders_per_assigned_user"])
            control_frequency = float(control["night_orders_per_assigned_user"])
            frequency_lift = (
                (treatment_frequency / control_frequency - 1) * 100
                if control_frequency else np.nan
            )
            p_value = two_prop_pvalue(
                int(treatment["night_converters"]),
                int(treatment["assigned_users"]),
                int(control["night_converters"]),
                int(control["assigned_users"]),
            )

            metric_cols = st.columns(3)
            metric_cols[0].metric(
                "Night orders / assigned user · treatment",
                f"{treatment_frequency:.4f}",
            )
            metric_cols[1].metric(
                "Night orders / assigned user · control",
                f"{control_frequency:.4f}",
            )
            metric_cols[2].metric("Frequency lift", pct(frequency_lift))

            st.caption(
                f"Treatment sample: {int(treatment['assigned_users']):,} users | "
                f"Control sample: {int(control['assigned_users']):,} users | "
                f"Two-sided normal-approximation test for night conversion: "
                f"p = {p_value:.4g}. "
                "Conversion confidence intervals use the Wilson method."
            )

            st.warning(
                "The conversion p-value tests conversion only. It does not establish "
                "statistical significance for order frequency, AOV or contribution. "
                "Use a user-level bootstrap or a suitable count-model test for those outcomes."
            )

            inference = load_output("experiment_inference.csv")
            if inference is not None:
                section("User-level experiment inference · treatment minus control")
                show_table(
                    inference,
                    {
                        col: (col.replace("_", " ").title(), None)
                        for col in inference.columns
                    }
                )

            night_orders = df[df["is_night"]].copy()
            weekly = (
                night_orders.groupby(["week", "experiment_group"])
                .agg(orders=("order_id", "nunique"))
                .reset_index()
            )
            assigned_counts = (
                users.groupby("experiment_group")["customer_id"]
                .nunique()
                .rename("assigned_users")
            )
            weekly["assigned_users"] = weekly["experiment_group"].map(assigned_counts)
            weekly["orders_per_assigned_user"] = (
                weekly["orders"] / weekly["assigned_users"].replace(0, np.nan)
            )
            fig = px.line(
                weekly[weekly["experiment_group"].isin(expected_groups)],
                x="week", y="orders_per_assigned_user",
                color="experiment_group", markers=True,
                title="Weekly night orders per assigned user",
            )
            render_plot(fig, "experiment_weekly", show_legend=True)
            st.caption(
                "Weekly night orders are divided by the full number of assigned users "
                "in each experiment group. This is a cohort-normalised order rate, "
                "not the percentage of weekly active customers. "
                "Treat this trend as descriptive unless a pre-specified novelty-effect test is run."
            )
            st.download_button(
                "Download user-level experiment metrics",
                users.to_csv(index=False).encode("utf-8"),
                file_name="experiment_user_metrics.csv",
                mime="text/csv",
            )

# ======================== 6. Demand Forecast ================

with tabs[5]:
    st.subheader("Night Demand Forecast")
    forecast = load_output("night_demand_forecast.csv")
    if forecast is None:
        st.info(
            "Optional forecast file not found. Add "
            "outputs/night_demand_forecast.csv from the forecasting notebook "
            "to display the forecast table and chart."
        )
    else:
        show_table(
            forecast,
            {
                col: (col.replace("_", " ").title(), None)
                for col in forecast.columns
            }
        )
        date_column = next(
            (col for col in forecast.columns
             if "date" in col.lower() or "week" in col.lower()),
            None,
        )
        forecast_column = next(
            (col for col in forecast.columns
             if any(token in col.lower() for token in ["forecast", "pred", "yhat"])),
            None,
        )
        if date_column and forecast_column:
            fig = px.line(
                forecast, x=date_column, y=forecast_column,
                markers=True, title="Night demand forecast",
            )
            lower_column = next(
                (col for col in forecast.columns
                 if col.lower() in {"lower", "lower_ci", "yhat_lower", "lower_bound"}),
                None,
            )
            upper_column = next(
                (col for col in forecast.columns
                 if col.lower() in {"upper", "upper_ci", "yhat_upper", "upper_bound"}),
                None,
            )
            if lower_column and upper_column:
                fig.add_scatter(
                    x=forecast[date_column], y=forecast[upper_column],
                    mode="lines", line=dict(width=0), showlegend=False,
                    hoverinfo="skip",
                )
                fig.add_scatter(
                    x=forecast[date_column], y=forecast[lower_column],
                    mode="lines", line=dict(width=0),
                    fill="tonexty", 
                    fillcolor=(
                        "rgba(87,154,203,0.18)"
                        if appearance == "Dark"
                        else "rgba(40,120,168,0.15)"
                    ),
                    name="Forecast interval",
                )
            render_plot(fig, "forecast_chart")
        else:
            st.info(
                "Forecast file loaded. To draw the chart, include a date/week column "
                "and a forecast/pred/yhat column."
            )
        st.caption(
            "This tab displays a forecast generated elsewhere (for example, in the analysis notebook). "
            "The Streamlit app does not train a forecasting model."
        )

# ======================== 7. Data Quality ===================

with tabs[6]:
    st.subheader("Data Quality & Trust")
    audit = load_output("data_quality_audit.csv")
    if audit is not None:
        show_table(
            audit,
            {
                col: (col.replace("_", " ").title(), None)
                for col in audit.columns
            }
        )
        st.download_button(
            "Download data-quality audit",
            audit.to_csv(index=False).encode("utf-8"),
            file_name="data_quality_audit.csv",
            mime="text/csv",
        )
    else:
        st.info(
            "Optional audit file not found. Add outputs/data_quality_audit.csv "
            "from the cleaning notebook to display the full audit."
        )

    section("Runtime validation checks")
    checks = [
        (
            "Order IDs are unique",
            not df["order_id"].duplicated().any()
        ),
        (
            "Order IDs are present",
            not df["order_id"].isna().any()
        ),
        (
            "Customer IDs are present",
            not df["customer_id"].isna().any()
        ),
        (
            "Timestamps are parsed as Asia/Kolkata",
            str(df["created_at_ist"].dt.tz) == "Asia/Kolkata"
        ),
        (
            "Rows are on/after the configured launch date",
            bool((df["created_at_ist"] >= LAUNCH_TS).all())
        ),
        (
            "GMV values are non-negative where present",
            bool((df["gmv"].dropna() >= 0).all())
        ),
    ]
    if "on_time" in df.columns:
        checks.append(("On-time values are present", not df["on_time"].isna().any()))

    for label, passed in checks:
        st.write(("✅ " if passed else "⚠️ ") + label)

    quality_rows = []
    for col in df.columns:
        quality_rows.append({
            "column": col,
            "missing_values": int(df[col].isna().sum()),
            "missing_pct": 100 * df[col].isna().mean(),
        })
    quality = pd.DataFrame(quality_rows).sort_values(
        ["missing_values", "column"], ascending=[False, True]
    )
    section("Missing-value profile")
    show_table(quality, {
        "column": ("Column", None),
        "missing_values": ("Missing values", number),
        "missing_pct": ("Missing (%)", pct),
    })
    section("Invalid numeric-value profile")
    numeric_quality = pd.DataFrame([
        {
            "column": column,
            "invalid_values": count,
        }
        for column, count in numeric_invalid_counts.items()
    ])

    if not numeric_quality.empty:
        show_table(numeric_quality, {
            "column": ("Column", None),
            "invalid_values": ("Invalid numeric values", number),
        })
    else:
        st.info("No numeric columns were available for this validation.")
    st.caption(
        "Runtime checks complement, but do not replace, the full raw-data cleaning audit "
        "and row-count reconciliation in the project notebook."
    )

# ======================== 8. Ask the Data ====================

with tabs[7]:
    st.subheader("Ask the Data")
    st.caption(
        "A rule-based assistant over the filtered cleaned dataset. "
        "It does not call an external AI model or invent answers."
    )
    question = st.text_input(
        "Ask a business question",
        placeholder="Which city has the lowest night contribution per order?",
        key="ask_data_question",
    )
    if st.button("Analyse", type="primary", key="ask_data_analyse"):
        query = question.strip().lower()
        if not query:
            st.info("Enter a question first.")
        elif filtered.empty:
            st.warning("No filtered data is available.")
        else:
            night_filtered = filtered[filtered["is_night"]]
            if any(word in query for word in ["lowest", "worst", "most negative"]) and "city" in query and "night" in query:
                if night_filtered.empty:
                    st.info("No night orders match the selected filters.")
                else:
                    result = night_filtered.groupby("city")["contribution"].mean().sort_values()
                    st.write(
                        f"Lowest night contribution per order: **{result.index[0]} "
                        f"({money(result.iloc[0])})**."
                    )
                    show_table(
                        result.rename("contribution_per_order").reset_index(),
                        {
                            "city": ("City", None),
                            "contribution_per_order": ("Night contribution / order", money),
                        },
                    )
            elif "night" in query and any(
                word in query for word in ["margin", "contribution", "profit"]
            ):
                if night_filtered.empty:
                    st.info("No night orders match the selected filters.")
                else:
                    st.write(
                        f"Filtered night contribution per order: "
                        f"**{money(night_filtered['contribution'].mean())}** "
                        f"across {night_filtered['order_id'].nunique():,} orders."
                    )

            elif "repeat" in query:
                st.write(
                    f"Official full-cohort night repeat rate: **{pct(official_repeat_rate)}**."
                )
            elif "aov" in query or "average order value" in query:
                st.write(
                    f"Filtered AOV: **{money(filtered['gmv'].mean())}** "
                    f"across {filtered['order_id'].nunique():,} orders."
                )
            elif "on-time" in query or "ontime" in query or "on time" in query:
                if "on_time" in filtered.columns:
                    st.write(
                        f"Filtered on-time delivery rate: "
                        f"**{pct(filtered['on_time'].mean() * 100)}**."
                    )
                else:
                    st.info("The cleaned dataset does not contain an on_time field.")
            elif "city" in query and "gmv" in query:
                value_col = "net_gmv" if "net_gmv" in filtered.columns else "gmv"
                result = (
                    filtered.groupby("city")[value_col]
                    .sum(min_count=1)
                    .sort_values(ascending=False)
                )
                show_table(
                    result.rename(value_col).reset_index(),
                    {"city": ("City", None), value_col: (value_col.replace("_", " ").title(), money)},
                )
            elif "orders" in query and "night" in query:
                st.write(
                    f"Filtered night delivered orders: **{night_filtered['order_id'].nunique():,}**."
                )
            else:
                st.info(
                    "Supported topics: night contribution, lowest-margin night city, "
                    "night repeat rate, AOV, on-time delivery, city-wise GMV and night order count."
                )

# ======================== 9. Order Explorer =================

with tabs[8]:
    st.subheader("Order Explorer")
    section("Search and inspect orders", "Search within the active sidebar filters. Download exports all matching search results.")
    if filtered.empty:
        st.info("No orders match the selected filters.")
    else:
        search_col, page_col, size_col = st.columns([4, 1, 1])
        with search_col:
            search_term = st.text_input(
                "Search order ID or customer ID",
                placeholder="Enter an order ID or customer ID",
                key="order_search",
            ).strip().lower()
        detail = filtered.copy()
        if search_term:
            order_match = detail["order_id"].astype(str).str.lower().str.contains(
                search_term, regex=False, na=False
            )
            customer_match = detail["customer_id"].astype(str).str.lower().str.contains(
                search_term, regex=False, na=False
            )
            detail = detail[order_match | customer_match]

        detail = detail.sort_values("created_at_ist", ascending=False)
        with size_col:
            page_size = st.selectbox(
                "Rows per page", [10, 25, 50, 100], index=1, key="explorer_page_size"
            )

        if detail.empty:
            st.info("No orders match this search. Check the ID or widen the filters.")
        else:
            total_pages = max(1, math.ceil(len(detail) / page_size))
            with page_col:
                page = st.number_input(
                    f"Page (of {total_pages})",
                    min_value=1,
                    max_value=total_pages,
                    value=1,
                    step=1,
                    key="explorer_page",
                )
                page = min(int(page), total_pages)
            start = (int(page) - 1) * page_size
            visible = detail.iloc[start:start + page_size].copy()

            explorer_columns = {
                "order_id": ("Order ID", None),
                "customer_id": ("Customer ID", None),
                "city": ("City", None),
                "created_at_ist": ("Created (IST)", None),
                "hour_band": ("Hour band", None),
                "experiment_group": ("Experiment group", None),
                "gmv": ("GMV", money),
                "net_gmv": ("Net GMV", money),
                "discount": ("Discount", money),
                "delivery_fee": ("Delivery fee", money),
                "rider_cost": ("Rider cost", money),
                "packaging_cost": ("Packaging cost", money),
                "night_store_cost_alloc": ("Night store cost", money),
                "contribution": ("Contribution", money),
                "promised_minutes": ("Promised minutes", decimal),
                "delivered_minutes": ("Delivered minutes", decimal),
                "on_time": ("On time", None),
            }
            explorer_columns = {
                name: spec for name, spec in explorer_columns.items()
                if name in visible.columns
            }

            visible["created_at_ist"] = visible["created_at_ist"].dt.strftime(
                "%d %b %Y, %H:%M"
            )
            if "on_time" in visible.columns:
                visible["on_time"] = visible["on_time"].map(
                    {True: "Yes", False: "No"}
                ).fillna("Missing")

            st.caption(
                f"Showing {start + 1:,}–{start + len(visible):,} "
                f"of {len(detail):,} matching orders."
            )
            show_table(visible, explorer_columns)

            export_columns = [
                col for col in explorer_columns.keys() if col in detail.columns
            ]
            st.download_button(
                "Download all matching orders (CSV)",
                detail[export_columns].to_csv(index=False).encode("utf-8"),
                file_name="zippto_matching_orders.csv",
                mime="text/csv",
            )

# --------------------------- Footer --------------------------

st.markdown(
    '<div class="footer">Zippto Night Owl · All monetary values are INR. '
    'Validate headline figures against the SQL answer table, cleaning audit and '
    'analysis notebook. Theme selection applies to the complete dashboard.</div>',
    unsafe_allow_html=True,
)
