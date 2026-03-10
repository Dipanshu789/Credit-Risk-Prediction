from __future__ import annotations


THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=IBM+Plex+Mono:wght@300;400;500;600&family=Space+Mono:wght@400;700&display=swap');

:root {
  --bg: #0A0A0F;
  --surface: #111118;
  --border: #1E1E2E;
  --primary: #00FF9F;
  --warning: #FFB627;
  --danger: #FF3B5C;
  --text: #E8E8F0;
  --muted: #4A4A6A;
  --accent-line: #2A2A4A;
}

html, body, [data-testid="stAppViewContainer"] {
  background: var(--bg);
  color: var(--text);
  font-family: 'IBM Plex Mono', monospace;
}

[data-testid="stAppViewContainer"] {
  background-image:
    radial-gradient(rgba(232,232,240,0.02) 1px, transparent 1px),
    linear-gradient(180deg, rgba(42,42,74,0.05) 0%, rgba(10,10,15,0.0) 30%);
  background-size: 18px 18px, 100% 100%;
  background-position: 0 0, 0 0;
}

h1, h2, h3, h4 {
  font-family: 'DM Serif Display', serif;
  letter-spacing: 0.5px;
}

p, li, span, label, div {
  font-family: 'IBM Plex Mono', monospace;
}

label, .label-mono {
  font-family: 'Space Mono', monospace;
  text-transform: uppercase;
  letter-spacing: 1px;
  font-size: 0.72rem;
  color: var(--muted);
}

.section-header {
  font-family: 'Space Mono', monospace;
  font-size: 0.85rem;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--text);
  padding: 6px 12px;
  border-left: 1px solid var(--accent-line);
  border-right: 1px solid var(--accent-line);
  position: relative;
  margin-bottom: 12px;
}

.section-header::after {
  content: "";
  position: absolute;
  right: 0;
  top: 50%;
  width: 40px;
  height: 1px;
  background: linear-gradient(90deg, var(--accent-line), transparent);
}

.hero-title {
  font-size: 3.2rem;
  margin-bottom: 0.2rem;
}

.hero-title .cursor {
  display: inline-block;
  margin-left: 6px;
  animation: blink 1.2s steps(2, start) infinite;
}

.hero-subtitle {
  color: var(--muted);
  font-size: 0.95rem;
  letter-spacing: 2px;
  text-transform: uppercase;
}

.thin-rule {
  width: 100%;
  border-top: 1px solid var(--accent-line);
  margin: 18px 0;
  position: relative;
}

.thin-rule::after {
  content: "◆";
  position: absolute;
  left: 50%;
  top: -9px;
  transform: translateX(-50%);
  color: var(--accent-line);
  background: var(--bg);
  padding: 0 6px;
}

.card-outline {
  border: 1px solid var(--border);
  padding: 16px 18px;
  border-radius: 0;
  background: transparent;
}

.card-surface {
  border: 1px solid var(--border);
  background: var(--surface);
  padding: 18px;
}

.metric-card {
  border: 1px solid var(--border);
  padding: 16px;
  text-align: center;
  transition: border-color 0.2s ease;
}

.metric-card:hover {
  border-color: var(--primary);
}

.data-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px 14px;
  font-family: 'Space Mono', monospace;
  font-size: 0.85rem;
}

.data-grid .label {
  color: var(--muted);
}

.data-grid .value {
  text-align: right;
  color: var(--text);
}

button[data-testid="baseButton-primary"] {
  width: 100%;
  border: 1px solid var(--primary) !important;
  background: transparent !important;
  color: var(--primary) !important;
  font-weight: 600;
  letter-spacing: 1px;
}

button[data-testid="baseButton-primary"]:hover {
  background: var(--primary) !important;
  color: #0A0A0F !important;
}

.sidebar-card {
  border: 1px solid var(--border);
  padding: 12px;
  background: var(--surface);
  margin-bottom: 12px;
}

.sidebar-title {
  font-family: 'Space Mono', monospace;
  letter-spacing: 2px;
  font-size: 0.85rem;
  color: var(--text);
}

.blink-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--primary);
  margin-right: 8px;
  animation: blink 1.1s steps(2, start) infinite;
}

.badge-low { color: var(--primary); }
.badge-mid { color: var(--warning); }
.badge-high { color: var(--danger); }

.risk-box {
  border: 1px solid var(--border);
  padding: 16px;
  margin-top: 14px;
  animation: fadeIn 0.5s ease-out;
}

.risk-box .title {
  font-size: 1.1rem;
  letter-spacing: 1px;
}

.conf-bar {
  width: 100%;
  height: 4px;
  background: rgba(232,232,240,0.08);
  margin-top: 8px;
}

.conf-bar .fill {
  height: 100%;
  background: var(--primary);
}

.corner-art {
  position: relative;
  padding: 20px;
}

.corner-art::before,
.corner-art::after {
  content: "";
  position: absolute;
  width: 18px;
  height: 18px;
  border: 1px solid var(--accent-line);
}

.corner-art::before {
  top: 0;
  left: 0;
  border-right: none;
  border-bottom: none;
}

.corner-art::after {
  bottom: 0;
  right: 0;
  border-left: none;
  border-top: none;
}

.diagonal-accent {
  position: relative;
  padding-left: 18px;
}

.diagonal-accent::before {
  content: "";
  position: absolute;
  left: 0;
  top: 50%;
  width: 12px;
  height: 12px;
  border-top: 1px solid var(--accent-line);
  border-left: 1px solid var(--accent-line);
  transform: translateY(-50%) rotate(-45deg);
}

.scanline {
  position: relative;
  overflow: hidden;
}

.scanline::after {
  content: "";
  position: absolute;
  top: -40%;
  left: 0;
  width: 100%;
  height: 40%;
  background: linear-gradient(180deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.08) 50%, rgba(255,255,255,0) 100%);
  animation: scan 3s ease-in-out infinite;
}

div[data-testid="stPlotlyChart"] {
  position: relative;
  overflow: hidden;
}

div[data-testid="stPlotlyChart"]::after {
  content: "";
  position: absolute;
  top: -40%;
  left: 0;
  width: 100%;
  height: 40%;
  background: linear-gradient(180deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.06) 50%, rgba(255,255,255,0) 100%);
  animation: scan 3.5s ease-in-out infinite;
  pointer-events: none;
}

@keyframes scan {
  0% { top: -40%; }
  100% { top: 120%; }
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Streamlit element tweaks */
[data-testid="stSidebar"] {
  background: #0D0D14;
  border-right: 1px solid var(--border);
}

[data-testid="stSidebarNav"] {
  display: none;
}

div[data-testid="stMetric"] {
  border: 1px solid var(--border);
  padding: 12px;
  background: var(--surface);
}

div.stButton > button {
  border-radius: 0px;
}

div[data-testid="stFileUploader"] section {
  border: 1px dashed var(--accent-line);
  background: transparent;
}

div[data-testid="stExpander"] {
  border: 1px solid var(--border);
}

div[data-testid="stExpander"] summary {
  font-family: 'Space Mono', monospace;
  text-transform: uppercase;
  letter-spacing: 2px;
  color: var(--text);
}

</style>
"""


def inject_css() -> None:
    import streamlit as st

    st.markdown(THEME_CSS, unsafe_allow_html=True)
