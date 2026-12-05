
# ==================================================
# MOROCCO LABOUR MARKET INTELLIGENCE
# Main dashboard — Overview
# ==================================================

from dashboard.utils.data_loader import (
    load_regional_unemployment,
    load_age_unemployment,
)
import streamlit as st
import plotly.express as px
import pandas as pd
from pathlib import Path
import sys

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
# 2. VISUAL IDENTITY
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

        .main-title {
            font-size: 2.2rem;
            font-weight: 700;
            color: #F1F5F9;
            margin-bottom: 0.2rem;
        }

        .subtitle {
            color: #94A3B8;
            font-size: 1rem;
            margin-bottom: 1.5rem;
        }

        .section-title {
            color: #E2E8F0;
            font-size: 1.35rem;
            font-weight: 600;
            margin-top: 1rem;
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

        .info-note {
            background-color: #172536;
            border-left: 4px solid #22D3EE;
            padding: 12px;
            border-radius: 5px;
            color: #CBD5E1;
            margin-top: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# 3. SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("## Morocco LMI")
st.sidebar.markdown("**🇲🇦 Maroc — Labour Market Intelligence**")
st.sidebar.caption("Intelligence du marché du travail")

st.sidebar.markdown("---")
st.sidebar.markdown("### Navigation")
st.sidebar.markdown("Sélectionnez une analyse dans le menu.")

st.sidebar.markdown("---")
st.sidebar.caption("Source principale : Haut-Commissariat au Plan (HCP)")
st.sidebar.caption("Projet académique — EMSI")


# --------------------------------------------------
# 4. DATA LOADING
# --------------------------------------------------

@st.cache_data(show_spinner=False)
def get_overview_data():
    regional_df = load_regional_unemployment()
    age_df = load_age_unemployment()

    return regional_df, age_df


try:
    with st.spinner("Chargement des données HCP..."):
        regional_df, age_df = get_overview_data()

except (FileNotFoundError, ValueError, OSError) as error:
    st.error("Impossible de charger les données nécessaires.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# 5. DATA PREPARATION
# --------------------------------------------------

# Work on copies to avoid modifying cached DataFrames.
regional_df = regional_df.copy()
age_df = age_df.copy()

# Convert numerical columns safely.
regional_df["Année"] = pd.to_numeric(
    regional_df["Année"], errors="coerce"
)

regional_df["Taux_chomage"] = pd.to_numeric(
    regional_df["Taux_chomage"], errors="coerce"
)

age_df["Année"] = pd.to_numeric(
    age_df["Année"], errors="coerce"
)

age_df["Taux_chomage"] = pd.to_numeric(
    age_df["Taux_chomage"], errors="coerce"
)

# Normalize text categories.
for column in ["Milieu", "Région", "Sexe"]:
    regional_df[column] = regional_df[column].astype("string").str.strip()

for column in ["Milieu", "Tranches d'âge"]:
    age_df[column] = age_df[column].astype("string").str.strip()


# --------------------------------------------------
# 6. NATIONAL UNEMPLOYMENT SERIES
# --------------------------------------------------

# Actual HCP categories:
# Milieu = National
# Région = Ensemble
# Sexe = Total

national_df = regional_df[
    (regional_df["Milieu"] == "National")
    & (regional_df["Région"] == "Ensemble")
    & (regional_df["Sexe"] == "Total")
].dropna(subset=["Année", "Taux_chomage"]).copy()

national_df = national_df.sort_values("Année")

if national_df.empty:
    st.error(
        "Aucune série nationale exploitable n'a été trouvée. "
        "Vérifiez les catégories du fichier régional."
    )
    st.stop()

available_years = sorted(
    national_df["Année"].dropna().unique()
)

latest_year = int(available_years[-1])

latest_national = national_df[
    national_df["Année"] == latest_year
]

national_rate = (
    float(latest_national["Taux_chomage"].iloc[0])
    if not latest_national.empty
    else None
)


# --------------------------------------------------
# 7. NATIONAL UNEMPLOYMENT BY SEX
# --------------------------------------------------

gender_df = regional_df[
    (regional_df["Milieu"] == "National")
    & (regional_df["Région"] == "Ensemble")
    & (regional_df["Année"] == latest_year)
    & (regional_df["Sexe"].isin(["Féminin", "Masculin"]))
].dropna(subset=["Taux_chomage"]).copy()

female_values = gender_df.loc[
    gender_df["Sexe"] == "Féminin",
    "Taux_chomage",
]

male_values = gender_df.loc[
    gender_df["Sexe"] == "Masculin",
    "Taux_chomage",
]

female_rate = (
    float(female_values.iloc[0])
    if not female_values.empty
    else None
)

male_rate = (
    float(male_values.iloc[0])
    if not male_values.empty
    else None
)


# --------------------------------------------------
# 8. YOUTH UNEMPLOYMENT
# --------------------------------------------------

# Detect the 15–24 age group without assuming
# one exact formatting convention.

age_labels = age_df["Tranches d'âge"].dropna().unique()

youth_label = None

for label in age_labels:
    normalized_label = (
        str(label)
        .lower()
        .replace(" ", "")
        .replace("–", "-")
        .replace("—", "-")
        .replace("−", "-")
    )

    if normalized_label in ["15-24", "15à24", "15a24"]:
        youth_label = label
        break

youth_rate = None

if youth_label is not None:

    youth_df = age_df[
        (age_df["Tranches d'âge"] == youth_label)
        & (age_df["Milieu"] == "National")
        & (age_df["Année"] == latest_year)
    ].dropna(subset=["Taux_chomage"])

    if not youth_df.empty:
        youth_rate = float(
            youth_df["Taux_chomage"].mean()
        )


# --------------------------------------------------
# 9. PAGE HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">'
    'Morocco Labour Market Intelligence'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    'Analyse interactive du chômage et de l’emploi au Maroc '
    'à partir des données officielles du HCP'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="section-title">'
    'Vue d’ensemble du marché du travail'
    '</div>',
    unsafe_allow_html=True,
)


# --------------------------------------------------
# 10. KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.markdown("### Indicateurs clés")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label=f"Taux de chômage national ({latest_year})",
        value=(
            f"{national_rate:.1f} %"
            if national_rate is not None
            else "N/D"
        ),
    )

with col2:
    st.metric(
        label=f"Chômage féminin ({latest_year})",
        value=(
            f"{female_rate:.1f} %"
            if female_rate is not None
            else "N/D"
        ),
    )

with col3:
    st.metric(
        label=f"Chômage masculin ({latest_year})",
        value=(
            f"{male_rate:.1f} %"
            if male_rate is not None
            else "N/D"
        ),
    )

with col4:
    st.metric(
        label=f"Chômage des 15–24 ans — moyenne {latest_year}",
        value=(
            f"{youth_rate:.1f} %"
            if youth_rate is not None
            else "N/D"
        ),
        help=(
            "Moyenne arithmétique des observations trimestrielles "
            "disponibles pour les 15–24 ans durant l'année."
        ),
    )

if youth_rate is None:
    st.warning(
        "Le taux de chômage des 15–24 ans n'a pas pu être calculé. "
        "Vérifiez les libellés des tranches d'âge et du milieu "
        "dans le fichier i_i4249_long.csv."
    )


# --------------------------------------------------
# 11. NATIONAL UNEMPLOYMENT TREND
# --------------------------------------------------

st.markdown("---")
st.markdown("### Évolution du chômage national")

fig_trend = px.line(
    national_df,
    x="Année",
    y="Taux_chomage",
    markers=True,
    labels={
        "Année": "Année",
        "Taux_chomage": "Taux de chômage (%)",
    },
    title="Évolution annuelle du taux de chômage national",
)

fig_trend.update_traces(
    line=dict(width=3, color="#22D3EE"),
    marker=dict(size=8),
)

fig_trend.update_layout(
    template="plotly_dark",
    height=400,
    margin=dict(l=20, r=20, t=60, b=20),
    yaxis_title="Taux de chômage (%)",
    xaxis_title="Année",
    hovermode="x unified",
)

st.plotly_chart(
    fig_trend,
    use_container_width=True,
)


# --------------------------------------------------
# 12. GENDER COMPARISON
# --------------------------------------------------

st.markdown("### Disparités selon le sexe")

if not gender_df.empty:

    fig_gender = px.bar(
        gender_df,
        x="Sexe",
        y="Taux_chomage",
        color="Sexe",
        text_auto=".1f",
        labels={
            "Sexe": "Sexe",
            "Taux_chomage": "Taux de chômage (%)",
        },
        title=f"Chômage selon le sexe — {latest_year}",
    )

    fig_gender.update_layout(
        template="plotly_dark",
        height=350,
        showlegend=False,
        margin=dict(l=20, r=20, t=60, b=20),
    )

    st.plotly_chart(
        fig_gender,
        use_container_width=True,
    )

else:
    st.info(
        "Les données nationales par sexe ne sont pas disponibles."
    )


# --------------------------------------------------
# 13. METHODOLOGICAL INFORMATION
# --------------------------------------------------

st.markdown("---")
st.markdown("### À propos des indicateurs")

st.markdown(
    """
    <div class="info-note">
        <p>
            <strong>Source :</strong>
            Haut-Commissariat au Plan (HCP),
            Enquête nationale sur l'emploi.
        </p>
        <hr>
        <p>
            <strong>Chômage national :</strong>
            indicateur annuel issu du jeu de données régional.
        </p>
        <p>
            <strong>Chômage féminin et masculin :</strong>
            taux annuels nationaux ventilés selon le sexe.
        </p>
        <p>
            <strong>Chômage des jeunes :</strong>
            moyenne arithmétique des observations trimestrielles
            disponibles pour les 15–24 ans durant l'année sélectionnée.
        </p>
        <hr>
        <p>
            Les moyennes trimestrielles et les taux annuels publiés
            par le HCP sont des indicateurs distincts. Les résultats
            présentés ici doivent être interprétés selon leur fréquence
            et leur définition.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption(
    "Morocco Labour Market Intelligence | "
    "Projet académique EMSI | Source : HCP"
)
