
import streamlit as st
import pandas as pd
import plotly.express as px

from dashboard.utils.data_loader import load_provincial_employment


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Analyse de l'emploi provincial",
    page_icon="📈",
    layout="wide"
)

st.title("Analyse provinciale du taux d'emploi")
st.markdown(
    "Explorez les disparités territoriales du taux d'emploi "
    "au Maroc selon l'année et le milieu de résidence."
)


# --------------------------------------------------
# 2. CHARGEMENT ET PREPARATION DES DONNEES
# --------------------------------------------------

try:
    df = load_provincial_employment()

except Exception as error:
    st.error(f"Erreur lors du chargement des données : {error}")
    st.stop()

required_columns = [
    "Milieu",
    "Provinces/Préfectures",
    "Annee",
    "Taux_emploi"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Colonnes manquantes : {missing_columns}")
    st.stop()

df = df.copy()

df["Annee"] = pd.to_numeric(df["Annee"], errors="coerce")
df["Taux_emploi"] = pd.to_numeric(
    df["Taux_emploi"],
    errors="coerce"
)

df = df.dropna(subset=["Annee"])
df["Annee"] = df["Annee"].astype(int)

# Les taux manquants sont conservés dans le dataset source,
# mais exclus des calculs et des graphiques.
df_valid = df.dropna(subset=["Taux_emploi"]).copy()


# --------------------------------------------------
# 3. FILTRES
# --------------------------------------------------

st.markdown("### Filtres d'analyse")

filter_col1, filter_col2 = st.columns(2)

available_years = sorted(df["Annee"].unique(), reverse=True)
available_milieus = sorted(df["Milieu"].dropna().unique())

with filter_col1:
    selected_year = st.selectbox(
        "Année",
        options=available_years
    )

with filter_col2:
    default_milieu = (
        "National" if "National" in available_milieus
        else available_milieus[0]
    )

    selected_milieu = st.selectbox(
        "Milieu",
        options=available_milieus,
        index=available_milieus.index(default_milieu)
    )


filtered_df = df_valid[
    (df_valid["Annee"] == selected_year)
    & (df_valid["Milieu"] == selected_milieu)
].copy()

if filtered_df.empty:
    st.warning("Aucune donnée disponible pour ces filtres.")
    st.stop()


# --------------------------------------------------
# 4. INDICATEURS CLES
# --------------------------------------------------

st.markdown("---")
st.markdown("### Indicateurs clés")

mean_rate = filtered_df["Taux_emploi"].mean()
median_rate = filtered_df["Taux_emploi"].median()
max_rate = filtered_df["Taux_emploi"].max()
min_rate = filtered_df["Taux_emploi"].min()
territory_count = filtered_df["Provinces/Préfectures"].nunique()

best_territory = filtered_df.loc[
    filtered_df["Taux_emploi"].idxmax(),
    "Provinces/Préfectures"
]

lowest_territory = filtered_df.loc[
    filtered_df["Taux_emploi"].idxmin(),
    "Provinces/Préfectures"
]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Moyenne territoriale", f"{mean_rate:.2f}%")
col2.metric("Médiane", f"{median_rate:.2f}%")
col3.metric("Taux le plus élevé", f"{max_rate:.2f}%")
col4.metric("Territoires analysés", territory_count)

st.caption(
    f"Taux maximal : {best_territory} | "
    f"Taux minimal : {lowest_territory}"
)


# --------------------------------------------------
# 5. CLASSEMENT DES TERRITOIRES
# --------------------------------------------------

st.markdown("---")
st.markdown("### Classement des territoires")

top_df = filtered_df.nlargest(
    10, "Taux_emploi"
).sort_values("Taux_emploi", ascending=True)

bottom_df = filtered_df.nsmallest(
    10, "Taux_emploi"
).sort_values("Taux_emploi", ascending=False)

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("**Top 10 — Taux d'emploi les plus élevés**")

    fig_top = px.bar(
        top_df,
        x="Taux_emploi",
        y="Provinces/Préfectures",
        orientation="h",
        labels={
            "Taux_emploi": "Taux d'emploi (%)",
            "Provinces/Préfectures": "Territoire"
        },
        text="Taux_emploi"
    )

    fig_top.update_traces(texttemplate="%{text:.1f}%")
    fig_top.update_layout(
        yaxis_title="",
        xaxis_title="Taux d'emploi (%)",
        height=450
    )

    st.plotly_chart(fig_top, use_container_width=True)

with chart_col2:
    st.markdown("**Top 10 — Taux d'emploi les plus faibles**")

    fig_bottom = px.bar(
        bottom_df,
        x="Taux_emploi",
        y="Provinces/Préfectures",
        orientation="h",
        labels={
            "Taux_emploi": "Taux d'emploi (%)",
            "Provinces/Préfectures": "Territoire"
        },
        text="Taux_emploi"
    )

    fig_bottom.update_traces(texttemplate="%{text:.1f}%")
    fig_bottom.update_layout(
        yaxis_title="",
        xaxis_title="Taux d'emploi (%)",
        height=450
    )

    st.plotly_chart(fig_bottom, use_container_width=True)


# --------------------------------------------------
# 6. DISTRIBUTION DES TAUX D'EMPLOI
# --------------------------------------------------

st.markdown("---")
st.markdown("### Distribution des taux d'emploi")

fig_distribution = px.histogram(
    filtered_df,
    x="Taux_emploi",
    nbins=15,
    labels={
        "Taux_emploi": "Taux d'emploi (%)",
        "count": "Nombre de territoires"
    }
)

fig_distribution.update_layout(
    xaxis_title="Taux d'emploi (%)",
    yaxis_title="Nombre de territoires"
)

st.plotly_chart(
    fig_distribution,
    use_container_width=True
)


# --------------------------------------------------
# 7. EVOLUTION HISTORIQUE D'UN TERRITOIRE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Évolution historique par territoire")

territories = sorted(
    df_valid["Provinces/Préfectures"].dropna().unique()
)

selected_territory = st.selectbox(
    "Sélectionner une province ou préfecture",
    options=territories
)

history_df = df_valid[
    (df_valid["Provinces/Préfectures"] == selected_territory)
    & (df_valid["Milieu"] == selected_milieu)
].sort_values("Annee")

if history_df.empty:
    st.info("Aucune donnée historique disponible pour ce territoire.")
else:
    fig_history = px.line(
        history_df,
        x="Annee",
        y="Taux_emploi",
        markers=True,
        labels={
            "Annee": "Année",
            "Taux_emploi": "Taux d'emploi (%)"
        },
        title=f"Évolution du taux d'emploi — {selected_territory}"
    )

    fig_history.update_layout(
        xaxis_title="Année",
        yaxis_title="Taux d'emploi (%)"
    )

    st.plotly_chart(
        fig_history,
        use_container_width=True
    )


# --------------------------------------------------
# 8. TABLEAU DES DONNEES
# --------------------------------------------------

st.markdown("---")
st.markdown("### Données détaillées")

display_df = filtered_df[
    [
        "Provinces/Préfectures",
        "Annee",
        "Milieu",
        "Taux_emploi"
    ]
].sort_values("Taux_emploi", ascending=False)

display_df = display_df.rename(
    columns={
        "Provinces/Préfectures": "Province / Préfecture",
        "Annee": "Année",
        "Milieu": "Milieu",
        "Taux_emploi": "Taux d'emploi (%)"
    }
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# 9. INFORMATIONS METHODOLOGIQUES
# --------------------------------------------------

st.markdown("---")
st.markdown("### À propos des indicateurs")

st.markdown(
    """
    **Source :** Haut-Commissariat au Plan (HCP),
    Enquête nationale sur l'emploi.

    **Champ géographique :** provinces et préfectures
    couvertes par le jeu de données.

    **Moyenne territoriale :** moyenne arithmétique des taux
    disponibles pour les territoires du filtre sélectionné.
    Chaque territoire reçoit le même poids.

    **Données manquantes :** les observations sans taux d'emploi
    sont exclues des calculs et des graphiques.

    ---

    La moyenne territoriale ne doit pas être interprétée comme
    un taux national officiel pondéré par la population active.
    Les résultats décrivent des disparités territoriales et
    ne permettent pas, à eux seuls, d'établir des relations causales.
    """
)

st.caption(
    "Morocco Labour Market Intelligence | "
    "Projet académique EMSI | Source : HCP"
)
