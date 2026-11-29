
import streamlit as st
import pandas as pd
import plotly.express as px

from dashboard.utils.data_loader import (
    load_employment_unemployment_comparison
)


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Comparaison Emploi et Chômage",
    page_icon="📊",
    layout="wide"
)

st.title("Comparaison entre emploi et chômage")
st.markdown(
    "Analyse conjointe des taux d'emploi et de chômage "
    "dans les territoires marocains entre 2017 et 2025."
)


# --------------------------------------------------
# 2. CHARGEMENT ET VALIDATION
# --------------------------------------------------

try:
    df = load_employment_unemployment_comparison()

except Exception as error:
    st.error(f"Erreur lors du chargement des données : {error}")
    st.stop()

required_columns = [
    "Provinces/Préfectures",
    "Annee",
    "Taux_emploi",
    "Taux_chomage"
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
    df["Taux_emploi"], errors="coerce"
)
df["Taux_chomage"] = pd.to_numeric(
    df["Taux_chomage"], errors="coerce"
)

df = df.dropna(
    subset=[
        "Provinces/Préfectures",
        "Annee",
        "Taux_emploi",
        "Taux_chomage"
    ]
)

df["Annee"] = df["Annee"].astype(int)

if df.empty:
    st.error("Aucune observation complète disponible.")
    st.stop()


# --------------------------------------------------
# 3. PERIMETRE DE L'ANALYSE
# --------------------------------------------------

st.markdown("### Périmètre de l'analyse")

territory_count = df["Provinces/Préfectures"].nunique()
year_count = df["Annee"].nunique()
observation_count = len(df)

info_col1, info_col2, info_col3 = st.columns(3)

info_col1.metric("Territoires", territory_count)
info_col2.metric("Années", year_count)
info_col3.metric("Observations", observation_count)

st.caption(
    "L'analyse repose sur les territoires disposant de données "
    "complètes pour les deux indicateurs sur la période étudiée."
)


# --------------------------------------------------
# 4. EVOLUTION ANNUELLE DES INDICATEURS
# --------------------------------------------------

st.markdown("---")
st.markdown("### Évolution annuelle moyenne")

annual_df = (
    df.groupby("Annee", as_index=False)
    .agg(
        Taux_emploi=("Taux_emploi", "mean"),
        Taux_chomage=("Taux_chomage", "mean")
    )
    .sort_values("Annee")
)

annual_long = annual_df.melt(
    id_vars="Annee",
    value_vars=["Taux_emploi", "Taux_chomage"],
    var_name="Indicateur",
    value_name="Taux"
)

indicator_labels = {
    "Taux_emploi": "Taux d'emploi",
    "Taux_chomage": "Taux de chômage"
}

annual_long["Indicateur"] = annual_long["Indicateur"].map(
    indicator_labels
)

fig_trend = px.line(
    annual_long,
    x="Annee",
    y="Taux",
    color="Indicateur",
    markers=True,
    labels={
        "Annee": "Année",
        "Taux": "Moyenne territoriale (%)",
        "Indicateur": "Indicateur"
    }
)

fig_trend.update_layout(
    xaxis_title="Année",
    yaxis_title="Moyenne territoriale (%)",
    legend_title="Indicateur"
)

st.plotly_chart(fig_trend, use_container_width=True)


# --------------------------------------------------
# 5. COMPARAISON POUR UNE ANNEE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Comparaison entre territoires")

available_years = sorted(df["Annee"].unique(), reverse=True)

selected_year = st.selectbox(
    "Sélectionner une année",
    options=available_years
)

year_df = df[df["Annee"] == selected_year].copy()

employment_mean = year_df["Taux_emploi"].mean()
unemployment_mean = year_df["Taux_chomage"].mean()

year_col1, year_col2 = st.columns(2)

year_col1.metric(
    f"Moyenne du taux d'emploi — {selected_year}",
    f"{employment_mean:.2f}%"
)

year_col2.metric(
    f"Moyenne du taux de chômage — {selected_year}",
    f"{unemployment_mean:.2f}%"
)

fig_scatter = px.scatter(
    year_df,
    x="Taux_emploi",
    y="Taux_chomage",
    hover_name="Provinces/Préfectures",
    labels={
        "Taux_emploi": "Taux d'emploi (%)",
        "Taux_chomage": "Taux de chômage (%)"
    },
    title=f"Emploi et chômage par territoire — {selected_year}"
)

fig_scatter.update_layout(
    xaxis_title="Taux d'emploi (%)",
    yaxis_title="Taux de chômage (%)"
)

st.plotly_chart(fig_scatter, use_container_width=True)


# --------------------------------------------------
# 6. CORRELATION STATISTIQUE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Corrélation entre les deux indicateurs")

pearson_corr = year_df[
    ["Taux_emploi", "Taux_chomage"]
].corr(method="pearson").iloc[0, 1]

spearman_corr = year_df[
    ["Taux_emploi", "Taux_chomage"]
].corr(method="spearman").iloc[0, 1]

corr_col1, corr_col2 = st.columns(2)

corr_col1.metric(
    "Corrélation de Pearson",
    f"{pearson_corr:.3f}"
)

corr_col2.metric(
    "Corrélation de Spearman",
    f"{spearman_corr:.3f}"
)

st.markdown(
    """
    **Interprétation :**

    - Pearson mesure l'intensité de la relation linéaire entre les deux variables.
    - Spearman mesure la force de leur association monotone à partir des rangs.
    - Une valeur négative indique qu'un taux plus élevé est généralement
      associé à un taux plus faible dans cet échantillon.

    Une corrélation ne démontre pas une relation causale.
    """
)


# --------------------------------------------------
# 7. EVOLUTION D'UN TERRITOIRE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Évolution des indicateurs par territoire")

territories = sorted(
    df["Provinces/Préfectures"].unique()
)

selected_territory = st.selectbox(
    "Sélectionner un territoire",
    options=territories
)

history_df = df[
    df["Provinces/Préfectures"] == selected_territory
].sort_values("Annee")

history_long = history_df.melt(
    id_vars="Annee",
    value_vars=["Taux_emploi", "Taux_chomage"],
    var_name="Indicateur",
    value_name="Taux"
)

history_long["Indicateur"] = history_long["Indicateur"].map(
    indicator_labels
)

fig_history = px.line(
    history_long,
    x="Annee",
    y="Taux",
    color="Indicateur",
    markers=True,
    labels={
        "Annee": "Année",
        "Taux": "Taux (%)",
        "Indicateur": "Indicateur"
    },
    title=f"Évolution à {selected_territory}"
)

fig_history.update_layout(
    xaxis_title="Année",
    yaxis_title="Taux (%)"
)

st.plotly_chart(fig_history, use_container_width=True)


# --------------------------------------------------
# 8. ANALYSE DES EVOLUTIONS ANNUELLES
# --------------------------------------------------

st.markdown("---")
st.markdown("### Direction des évolutions annuelles")

changes_df = df.sort_values(
    ["Provinces/Préfectures", "Annee"]
).copy()

changes_df["Variation_emploi"] = (
    changes_df.groupby("Provinces/Préfectures")["Taux_emploi"]
    .diff()
)

changes_df["Variation_chomage"] = (
    changes_df.groupby("Provinces/Préfectures")["Taux_chomage"]
    .diff()
)

changes_df = changes_df.dropna(
    subset=["Variation_emploi", "Variation_chomage"]
).copy()

opposite = (
    changes_df["Variation_emploi"]
    * changes_df["Variation_chomage"]
) < 0

same_direction = (
    changes_df["Variation_emploi"]
    * changes_df["Variation_chomage"]
) > 0

stable = (
    changes_df["Variation_emploi"]
    * changes_df["Variation_chomage"]
) == 0

direction_counts = pd.DataFrame({
    "Type d'évolution": [
        "Évolutions opposées",
        "Évolutions dans le même sens",
        "Au moins un indicateur stable"
    ],
    "Nombre": [
        int(opposite.sum()),
        int(same_direction.sum()),
        int(stable.sum())
    ]
})

total_transitions = len(changes_df)

if total_transitions > 0:
    direction_counts["Pourcentage"] = (
        direction_counts["Nombre"] / total_transitions * 100
    )

    direction_col1, direction_col2, direction_col3 = st.columns(3)

    direction_col1.metric(
        "Évolutions opposées",
        f"{opposite.sum()}",
        f"{opposite.mean() * 100:.1f}%"
    )

    direction_col2.metric(
        "Même sens",
        f"{same_direction.sum()}",
        f"{same_direction.mean() * 100:.1f}%"
    )

    direction_col3.metric(
        "Au moins une stabilité",
        f"{stable.sum()}",
        f"{stable.mean() * 100:.1f}%"
    )

    fig_direction = px.bar(
        direction_counts,
        x="Type d'évolution",
        y="Nombre",
        text="Nombre",
        labels={
            "Type d'évolution": "Catégorie",
            "Nombre": "Nombre de transitions"
        }
    )

    fig_direction.update_layout(
        xaxis_title="Type d'évolution",
        yaxis_title="Nombre de transitions"
    )

    st.plotly_chart(
        fig_direction,
        use_container_width=True
    )

    st.caption(
        "Une transition correspond à un changement entre deux années "
        "consécutives pour un même territoire."
    )
else:
    st.info("Pas assez de données pour analyser les évolutions annuelles.")


# --------------------------------------------------
# 9. TABLEAU DETAILLE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Données comparatives détaillées")

display_df = df[
    [
        "Provinces/Préfectures",
        "Annee",
        "Taux_emploi",
        "Taux_chomage"
    ]
].sort_values(
    ["Annee", "Provinces/Préfectures"]
)

display_df = display_df.rename(
    columns={
        "Provinces/Préfectures": "Province / Préfecture",
        "Annee": "Année",
        "Taux_emploi": "Taux d'emploi (%)",
        "Taux_chomage": "Taux de chômage (%)"
    }
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# 10. INFORMATIONS METHODOLOGIQUES
# --------------------------------------------------

st.markdown("---")
st.markdown("### À propos de l'analyse")

st.markdown(
    """
    **Source :** Haut-Commissariat au Plan (HCP),
    Enquête nationale sur l'emploi.

    **Périmètre :** territoires disposant de données complètes
    pour les deux indicateurs sur la période étudiée.

    **Moyennes annuelles :** moyennes arithmétiques non pondérées
    des taux observés dans les territoires retenus.

    **Variations annuelles :** différences entre deux observations
    annuelles consécutives d'un même territoire. Elles sont exprimées
    en points de pourcentage.

    **Corrélation :** mesure descriptive de l'association statistique
    entre les taux d'emploi et de chômage.

    ---

    Les résultats ne constituent pas des taux nationaux officiels
    pondérés et ne permettent pas d'établir une relation de causalité.
    """
)

st.caption(
    "Morocco Labour Market Intelligence | "
    "Projet académique EMSI | Source : HCP"
)
