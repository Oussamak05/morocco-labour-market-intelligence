
from dashboard.utils.data_loader import load_regional_unemployment
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

# Make the project root accessible.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Chômage régional | Morocco LMI",
    page_icon="📍",
    layout="wide",
)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

@st.cache_data(show_spinner=False)
def get_regional_data():
    return load_regional_unemployment()


try:
    df = get_regional_data()

except (FileNotFoundError, ValueError, OSError) as error:
    st.error("Impossible de charger les données régionales.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# 3. DATA PREPARATION
# --------------------------------------------------

df["Année"] = pd.to_numeric(df["Année"], errors="coerce")

df["Taux_chomage"] = pd.to_numeric(
    df["Taux_chomage"], errors="coerce"
)

df["Milieu"] = df["Milieu"].astype(str).str.strip()
df["Région"] = df["Région"].astype(str).str.strip()
df["Sexe"] = df["Sexe"].astype(str).str.strip()

df = df.dropna(subset=["Année"])

regions = sorted(
    region
    for region in df["Région"].dropna().unique()
    if region != "Ensemble"
)

milieux = sorted(df["Milieu"].dropna().unique())
sexes = sorted(df["Sexe"].dropna().unique())

years = sorted(df["Année"].dropna().astype(int).unique())

if not regions or not years:
    st.error("Les données régionales ne contiennent pas de valeurs exploitables.")
    st.stop()


# --------------------------------------------------
# 4. PAGE HEADER
# --------------------------------------------------

st.title("📍 Analyse régionale du chômage")

st.markdown(
    """
    Cette page permet d'explorer les disparités du chômage entre
    les régions du Maroc, selon le milieu de résidence et le sexe.
    """
)


# --------------------------------------------------
# 5. FILTERS
# --------------------------------------------------

st.markdown("### Filtres d'analyse")

col1, col2, col3 = st.columns(3)

with col1:
    selected_year = st.selectbox(
        "Année",
        options=years,
        index=len(years) - 1,
    )

with col2:
    selected_milieu = st.selectbox(
        "Milieu de résidence",
        options=milieux,
        index=milieux.index("National") if "National" in milieux else 0,
    )

with col3:
    selected_sex = st.selectbox(
        "Sexe",
        options=sexes,
        index=sexes.index("Ensemble") if "Ensemble" in sexes else 0,
    )


# --------------------------------------------------
# 6. FILTERED DATA
# --------------------------------------------------

filtered_df = df[
    (df["Année"] == selected_year)
    & (df["Milieu"] == selected_milieu)
    & (df["Sexe"] == selected_sex)
    & (df["Région"] != "Ensemble")
].dropna(subset=["Taux_chomage"])

filtered_df = filtered_df.sort_values(
    "Taux_chomage",
    ascending=False,
)


# --------------------------------------------------
# 7. REGIONAL KPIs
# --------------------------------------------------

st.markdown("---")
st.markdown("### Synthèse territoriale")

if filtered_df.empty:
    st.warning("Aucune observation disponible pour cette sélection.")
    st.stop()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Nombre de régions disponibles",
        int(filtered_df["Région"].nunique()),
    )

with col2:
    st.metric(
        "Taux régional moyen non pondéré",
        f"{filtered_df['Taux_chomage'].mean():.2f} %",
    )

with col3:
    st.metric(
        "Écart entre les taux extrêmes",
        f"{filtered_df['Taux_chomage'].max() - filtered_df['Taux_chomage'].min():.2f} pp",
    )


# --------------------------------------------------
# 8. REGIONAL COMPARISON
# --------------------------------------------------

st.markdown("---")
st.markdown("### Comparaison des régions")

fig_bar = px.bar(
    filtered_df,
    x="Région",
    y="Taux_chomage",
    color="Taux_chomage",
    text_auto=".1f",
    color_continuous_scale="Teal",
    labels={
        "Région": "Région",
        "Taux_chomage": "Taux de chômage (%)",
    },
    title=(
        f"Taux de chômage par région — {selected_year} "
        f"({selected_milieu}, {selected_sex})"
    ),
)

fig_bar.update_layout(
    template="plotly_dark",
    height=500,
    xaxis_tickangle=-40,
    coloraxis_showscale=False,
    margin=dict(l=20, r=20, t=60, b=100),
)

st.plotly_chart(fig_bar, use_container_width=True)


# --------------------------------------------------
# 9. REGIONAL HISTORICAL TREND
# --------------------------------------------------

st.markdown("---")
st.markdown("### Évolution historique d'une région")

selected_region = st.selectbox(
    "Sélectionner une région",
    options=regions,
)

trend_df = df[
    (df["Région"] == selected_region)
    & (df["Milieu"] == selected_milieu)
    & (df["Sexe"] == selected_sex)
].dropna(subset=["Année", "Taux_chomage"])

trend_df = trend_df.sort_values("Année")

if not trend_df.empty:
    fig_trend = px.line(
        trend_df,
        x="Année",
        y="Taux_chomage",
        markers=True,
        labels={
            "Année": "Année",
            "Taux_chomage": "Taux de chômage (%)",
        },
        title=f"Évolution du chômage — {selected_region}",
    )

    fig_trend.update_traces(
        line=dict(color="#22D3EE", width=3),
        marker=dict(size=7),
    )

    fig_trend.update_layout(
        template="plotly_dark",
        height=380,
        margin=dict(l=20, r=20, t=60, b=20),
    )

    st.plotly_chart(fig_trend, use_container_width=True)

else:
    st.info("Aucune série historique disponible pour cette sélection.")


# --------------------------------------------------
# 10. DATA TABLE
# --------------------------------------------------

with st.expander("Consulter les données utilisées"):
    display_df = filtered_df[
        ["Région", "Année", "Milieu", "Sexe", "Taux_chomage"]
    ].copy()

    display_df = display_df.rename(
        columns={
            "Région": "Région",
            "Année": "Année",
            "Milieu": "Milieu",
            "Sexe": "Sexe",
            "Taux_chomage": "Taux de chômage (%)",
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )


# --------------------------------------------------
# 11. METHODOLOGICAL NOTE
# --------------------------------------------------

st.info(
    """
    **Note méthodologique :** la moyenne régionale affichée est une
    moyenne arithmétique non pondérée des régions disposant d'une
    observation. Elle ne représente pas le taux national officiel.
    Les écarts sont exprimés en points de pourcentage (pp).
    """
)

st.caption(
    "Source : Haut-Commissariat au Plan (HCP) — Enquête nationale sur l'emploi.")
