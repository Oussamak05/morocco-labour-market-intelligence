
# ==================================================
# MOROCCO LABOUR MARKET INTELLIGENCE
# Page 03 — Provincial Unemployment Analysis
# ==================================================

from dashboard.utils.data_loader import load_provincial_unemployment
import streamlit as st
import plotly.express as px
import pandas as pd
from pathlib import Path
import sys

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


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
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# 3. PAGE HEADER
# --------------------------------------------------

st.title("Analyse provinciale du chômage")

st.markdown(
    """
    Explorez les disparités territoriales du chômage au Maroc.
    Cette page permet de comparer les provinces et préfectures,
    d'identifier les territoires les plus touchés et de suivre
    leur évolution entre 2017 et 2025.
    """
)


# --------------------------------------------------
# 4. DATA LOADING
# --------------------------------------------------

@st.cache_data(show_spinner=False)
def get_provincial_data():
    return load_provincial_unemployment()


try:
    with st.spinner("Chargement des données provinciales HCP..."):
        df = get_provincial_data().copy()

except (FileNotFoundError, ValueError, OSError) as error:
    st.error("Impossible de charger les données provinciales.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# 5. DATA PREPARATION
# --------------------------------------------------

df["Annee"] = pd.to_numeric(df["Annee"], errors="coerce")

df["Taux_chomage"] = pd.to_numeric(
    df["Taux_chomage"],
    errors="coerce"
)

df["Milieu"] = df["Milieu"].astype("string").str.strip()

df["Provinces/Préfectures"] = (
    df["Provinces/Préfectures"]
    .astype("string")
    .str.strip()
)

# Remove rows without essential territorial information.
df = df.dropna(
    subset=["Annee", "Milieu", "Provinces/Préfectures"]
).copy()

df["Annee"] = df["Annee"].astype(int)

# Keep only valid unemployment rates.
# Missing values are preserved in the source dataset,
# but excluded from calculations and visualizations.
df_valid = df.dropna(subset=["Taux_chomage"]).copy()

if df_valid.empty:
    st.error("Aucune observation valide n'est disponible.")
    st.stop()


# --------------------------------------------------
# 6. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.markdown("## Filtres provinciaux")

available_years = sorted(df_valid["Annee"].unique())

selected_year = st.sidebar.selectbox(
    "Année d'observation",
    options=available_years,
    index=len(available_years) - 1,
)

available_milieus = sorted(
    df_valid["Milieu"].dropna().unique().tolist()
)

selected_milieu = st.sidebar.selectbox(
    "Milieu de résidence",
    options=available_milieus,
    index=(
        available_milieus.index("National")
        if "National" in available_milieus
        else 0
    ),
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "Source : Haut-Commissariat au Plan (HCP)"
)


# --------------------------------------------------
# 7. FILTER DATA
# --------------------------------------------------

filtered_df = df_valid[
    (df_valid["Annee"] == selected_year)
    & (df_valid["Milieu"] == selected_milieu)
].copy()

if filtered_df.empty:
    st.warning(
        "Aucune donnée disponible pour les filtres sélectionnés."
    )
    st.stop()

# Sort territories by unemployment rate.
filtered_df = filtered_df.sort_values(
    "Taux_chomage",
    ascending=False
)

number_of_territories = filtered_df[
    "Provinces/Préfectures"
].nunique()

mean_rate = filtered_df["Taux_chomage"].mean()
median_rate = filtered_df["Taux_chomage"].median()
max_rate = filtered_df["Taux_chomage"].max()
min_rate = filtered_df["Taux_chomage"].min()

max_territory = filtered_df.loc[
    filtered_df["Taux_chomage"].idxmax(),
    "Provinces/Préfectures"
]

min_territory = filtered_df.loc[
    filtered_df["Taux_chomage"].idxmin(),
    "Provinces/Préfectures"
]


# --------------------------------------------------
# 8. KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.markdown("### Indicateurs territoriaux")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Moyenne territoriale",
        f"{mean_rate:.1f} %"
    )

with col2:
    st.metric(
        "Médiane territoriale",
        f"{median_rate:.1f} %"
    )

with col3:
    st.metric(
        "Taux maximal",
        f"{max_rate:.1f} %"
    )

with col4:
    st.metric(
        "Territoires disponibles",
        number_of_territories
    )

st.caption(
    f"Année : {selected_year} | Milieu : {selected_milieu}"
)


# --------------------------------------------------
# 9. TOP 10 TERRITORIES
# --------------------------------------------------

st.markdown("---")
st.markdown("### Les 10 territoires les plus touchés")

top_10 = filtered_df.head(10).sort_values(
    "Taux_chomage",
    ascending=True
)

fig_top10 = px.bar(
    top_10,
    x="Taux_chomage",
    y="Provinces/Préfectures",
    orientation="h",
    text_auto=".1f",
    color="Taux_chomage",
    color_continuous_scale="Blues",
    labels={
        "Taux_chomage": "Taux de chômage (%)",
        "Provinces/Préfectures": "Province / Préfecture",
    },
    title=f"Top 10 — {selected_milieu}, {selected_year}",
)

fig_top10.update_layout(
    template="plotly_dark",
    height=500,
    margin=dict(l=20, r=20, t=60, b=20),
    coloraxis_showscale=False,
    xaxis_title="Taux de chômage (%)",
    yaxis_title="",
)

st.plotly_chart(
    fig_top10,
    use_container_width=True,
)


# --------------------------------------------------
# 10. TERRITORIAL DISTRIBUTION
# --------------------------------------------------

st.markdown("---")
st.markdown("### Distribution des taux de chômage")

fig_distribution = px.histogram(
    filtered_df,
    x="Taux_chomage",
    nbins=15,
    labels={
        "Taux_chomage": "Taux de chômage (%)",
        "count": "Nombre de territoires",
    },
    title=(
        f"Répartition des taux de chômage "
        f"— {selected_year}"
    ),
)

fig_distribution.update_layout(
    template="plotly_dark",
    height=350,
    margin=dict(l=20, r=20, t=60, b=20),
    xaxis_title="Taux de chômage (%)",
    yaxis_title="Nombre de territoires",
)

st.plotly_chart(
    fig_distribution,
    use_container_width=True,
)


# --------------------------------------------------
# 11. HISTORICAL EVOLUTION
# --------------------------------------------------

st.markdown("---")
st.markdown("### Évolution historique par territoire")

available_territories = sorted(
    df_valid.loc[
        df_valid["Milieu"] == selected_milieu,
        "Provinces/Préfectures"
    ].dropna().unique().tolist()
)

selected_territory = st.selectbox(
    "Sélectionner une province ou préfecture",
    options=available_territories,
)

historical_df = df_valid[
    (df_valid["Provinces/Préfectures"] == selected_territory)
    & (df_valid["Milieu"] == selected_milieu)
].sort_values("Annee")

fig_history = px.line(
    historical_df,
    x="Annee",
    y="Taux_chomage",
    markers=True,
    labels={
        "Annee": "Année",
        "Taux_chomage": "Taux de chômage (%)",
    },
    title=(
        f"Évolution du chômage — {selected_territory}"
    ),
)

fig_history.update_traces(
    line=dict(width=3, color="#22D3EE"),
    marker=dict(size=8),
)

fig_history.update_layout(
    template="plotly_dark",
    height=400,
    margin=dict(l=20, r=20, t=60, b=20),
    hovermode="x unified",
)

st.plotly_chart(
    fig_history,
    use_container_width=True,
)


# --------------------------------------------------
# 12. TERRITORIAL DATA TABLE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Classement détaillé des territoires")

display_df = filtered_df[
    [
        "Provinces/Préfectures",
        "Milieu",
        "Annee",
        "Taux_chomage",
    ]
].rename(
    columns={
        "Provinces/Préfectures": "Province / Préfecture",
        "Milieu": "Milieu",
        "Annee": "Année",
        "Taux_chomage": "Taux de chômage (%)",
    }
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
)


# --------------------------------------------------
# 13. METHODOLOGICAL INFORMATION
# --------------------------------------------------

st.markdown("---")
st.markdown("### À propos des indicateurs")

st.markdown(
    """
    **Source :** Haut-Commissariat au Plan (HCP),
    Enquête nationale sur l'emploi.

    ---

    **Champ géographique :** provinces et préfectures
    couvertes par le jeu de données.

    **Moyenne territoriale :** moyenne arithmétique des taux
    disponibles pour les territoires du filtre sélectionné.
    Chaque territoire reçoit le même poids.

    **Données manquantes :** les observations sans taux de
    chômage sont exclues des calculs et des graphiques.

    ---

    La moyenne territoriale ne doit pas être interprétée
    comme un taux national officiel pondéré par la population active.
    Les résultats décrivent des disparités territoriales et
    ne permettent pas, à eux seuls, d'établir des relations causales.
    """
)

st.caption(
    "Morocco Labour Market Intelligence | "
    "Projet académique EMSI | Source : HCP"
)
