
# ==================================================
# MOROCCO LABOUR MARKET INTELLIGENCE
# Main application — Navigation
# ==================================================

from pathlib import Path
import sys
import streamlit as st

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Morocco Labour Market Intelligence",
    page_icon="🇲🇦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# 2. GLOBAL VISUAL IDENTITY
# --------------------------------------------------

st.markdown(
    """
    <style>
        .stApp {
            background-color: #0E1117;
        }

        [data-testid="stSidebar"] {
            background-color: #151B26;
        }

        div[data-testid="stMetric"] {
            background-color: #182231;
            border: 1px solid #263449;
            padding: 16px;
            border-radius: 10px;
        }

        div[data-testid="stMetricLabel"] {
            color: #94A3B8;
        }

        div[data-testid="stMetricValue"] {
            color: #F8FAFC;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# 3. SIDEBAR BRANDING
# --------------------------------------------------

st.sidebar.markdown("## 🇲🇦 Morocco LMI")
st.sidebar.caption("Labour Market Intelligence")
st.sidebar.markdown("---")

# --------------------------------------------------
# 4. MULTIPAGE NAVIGATION
# --------------------------------------------------

pages = {
    "Tableau de bord": [
        st.Page(
            "pages/01_overview.py",
            title="Vue d'ensemble",
            icon=":material/dashboard:",
            default=True,
        ),
    ],

    "Analyses territoriales": [
        st.Page(
            "pages/02_regional_unemployment.py",
            title="Chômage régional",
            icon=":material/public:",
        ),
        st.Page(
            "pages/03_provincial_unemployment.py",
            title="Chômage provincial",
            icon=":material/location_on:",
        ),
        st.Page(
            "pages/04_provincial_employment.py",
            title="Emploi provincial",
            icon=":material/work:",
        ),
    ],

    "Analyses complémentaires": [
        st.Page(
            "pages/05_employment_unemployment_comparison.py",
            title="Emploi vs chômage",
            icon=":material/compare_arrows:",
        ),
        st.Page(
            "pages/06_age_unemployment.py",
            title="Âge et milieu de résidence",
            icon=":material/groups:",
        ),
    ],
}

# Display navigation in the sidebar.
selected_page = st.navigation(
    pages,
    position="sidebar",
)

# --------------------------------------------------
# 5. SIDEBAR FOOTER
# --------------------------------------------------

st.sidebar.markdown("---")
st.sidebar.caption("Source : Haut-Commissariat au Plan (HCP)")
st.sidebar.caption("Projet académique — EMSI")

# Execute the selected page.
selected_page.run()
