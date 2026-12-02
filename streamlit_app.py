import streamlit as st


# =========================================================
# APP CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="GreenH₂ Optimizer",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# DEFINE PAGES
# =========================================================

dashboard = st.Page(
    "pages/dashboard.py",
    title="Dashboard",
    icon=":material/dashboard:",
    default=True,
)

renewables = st.Page(
    "pages/renewables.py",
    title="1. Renewable Analysis",
    icon=":material/energy_savings_leaf:",
)

electrolyzer = st.Page(
    "pages/electrolyzer.py",
    title="2. Electrolyzer",
    icon=":material/electric_bolt:",
)

battery = st.Page(
    "pages/battery.py",
    title="3. Battery",
    icon=":material/battery_charging_full:",
)

final_design = st.Page(
    "pages/final_design.py",
    title="4. Final Design",
    icon=":material/analytics:",
)


# =========================================================
# NAVIGATION
# =========================================================

page = st.navigation(
    [
        dashboard,
        renewables,
        electrolyzer,
        battery,
        final_design,
    ],
    position="sidebar",
    expanded=True,
)


# =========================================================
# RUN SELECTED PAGE
# =========================================================

page.run()