from __future__ import annotations

import streamlit as st

from components.css import inject_css
from components.sidebar import render_sidebar
from utils.loader import load_config


st.set_page_config(page_title="Credit Risk Engine", page_icon="◆", layout="wide")

inject_css()
config = load_config()
render_sidebar(config, default_page="Home")

st.switch_page("app.py")
