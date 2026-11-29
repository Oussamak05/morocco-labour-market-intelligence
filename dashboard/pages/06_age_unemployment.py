
import streamlit as st
import pandas as pd
import plotly.express as px

from dashboard.utils.data_loader import load_age_unemployment


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Chômage par âge",
    page_icon="👥",
    layout="wide"
)

st.title("Analyse du chômage par âge et milieu de résidence")

st.markdown(
    """
    Explorez l'évolution du chômage selon les tranches d'âge
    et le milieu de résidence au Maroc.
    """
)


# --------------------------------------------------
# 2. CHARGEMENT ET PREPARATION DES DONNEES
# --------------------------------------------------

try:
    df = load_age_unemployment()

except Exception as error:
    st.error(f"Erreur lors du chargement des données : {error}")
    st.stop()

required_columns = [
    "Tranches d'âge",
    "Milieu",
    "Trimestre",
    "Taux_chomage",
    "Année",
    "Numero_trimestre",
    "Periode"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Colonnes manquantes : {missing_columns}")
    st.stop()

df = df.copy()

df["Année"] = pd.to_numeric(df["Année"], errors="coerce")
df["Numero_trimestre"] = pd.to_numeric(
    df["Numero_trimestre"],
    errors="coerce"
)
df["Taux_chomage"] = pd.to_numeric(
    df["Taux_chomage"],
    errors="coerce"
)

df = df.dropna(
    subset=["Année", "Numero_trimestre"]
)

df["Année"] = df["Année"].astype(int)
df["Numero_trimestre"] = df["Numero_trimestre"].astype(int)
df["Periode"] = df["Periode"].astype(str)

df_valid = df.dropna(subset=["Taux_chomage"]).copy()

if df_valid.empty:
    st.error("Aucune observation valide disponible.")
    st.stop()


# --------------------------------------------------
# 3. FILTRES
# --------------------------------------------------

st.markdown("---")
st.markdown("### Filtres d'analyse")

age_groups = sorted(
    df_valid["Tranches d'âge"].dropna().unique()
)

milieus = sorted(
    df_valid["Milieu"].dropna().unique()
)

years = sorted(
    df_valid["Année"].unique(),
    reverse=True
)

filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:
    selected_age = st.selectbox(
        "Tranche d'âge",
        options=age_groups
    )

with filter_col2:
    default_milieu = (
        "National" if "National" in milieus
        else milieus[0]
    )

    selected_milieu = st.selectbox(
        "Milieu de résidence",
        options=milieus,
        index=milieus.index(default_milieu)
    )

with filter_col3:
    selected_year = st.selectbox(
        "Année",
        options=years
    )


# --------------------------------------------------
# 4. INDICATEURS CLES
# --------------------------------------------------

selected_df = df_valid[
    (df_valid["Tranches d'âge"] == selected_age)
    & (df_valid["Milieu"] == selected_milieu)
    & (df_valid["Année"] == selected_year)
].sort_values("Numero_trimestre")

if selected_df.empty:
    st.warning("Aucune donnée disponible pour ces filtres.")
    st.stop()

annual_mean = selected_df["Taux_chomage"].mean()
maximum_rate = selected_df["Taux_chomage"].max()
minimum_rate = selected_df["Taux_chomage"].min()

latest_row = selected_df.iloc[-1]
latest_rate = latest_row["Taux_chomage"]
latest_quarter = latest_row["Trimestre"]

quarter_count = selected_df["Taux_chomage"].count()

st.markdown("---")
st.markdown("### Indicateurs clés")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Moyenne annuelle",
    f"{annual_mean:.2f}%"
)

col2.metric(
    "Dernier trimestre disponible",
    f"{latest_rate:.2f}%",
    help=f"Observation du {latest_quarter}"
)

col3.metric(
    "Maximum trimestriel",
    f"{maximum_rate:.2f}%"
)

col4.metric(
    "Trimestres disponibles",
    quarter_count
)

st.caption(
    f"Tranche d'âge : {selected_age} | "
    f"Milieu : {selected_milieu} | "
    f"Année : {selected_year}"
)


# --------------------------------------------------
# 5. COMPARAISON DES TRANCHES D'AGE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Comparaison des tranches d'âge")

comparison_df = (
    df_valid[
        (df_valid["Année"] == selected_year)
        & (df_valid["Milieu"] == selected_milieu)
    ]
    .groupby("Tranches d'âge", as_index=False)
    .agg(
        Taux_moyen=("Taux_chomage", "mean")
    )
    .sort_values("Taux_moyen", ascending=False)
)

fig_age = px.bar(
    comparison_df,
    x="Tranches d'âge",
    y="Taux_moyen",
    text="Taux_moyen",
    labels={
        "Tranches d'âge": "Tranche d'âge",
        "Taux_moyen": "Taux moyen de chômage (%)"
    },
    title=f"Chômage par tranche d'âge — {selected_year}"
)

fig_age.update_traces(
    texttemplate="%{text:.1f}%"
)

fig_age.update_layout(
    xaxis_title="Tranche d'âge",
    yaxis_title="Taux moyen de chômage (%)"
)

st.plotly_chart(
    fig_age,
    use_container_width=True
)


# --------------------------------------------------
# 6. COMPARAISON URBAIN / RURAL
# --------------------------------------------------

st.markdown("---")
st.markdown("### Comparaison selon le milieu de résidence")

residence_df = (
    df_valid[
        (df_valid["Année"] == selected_year)
        & (df_valid["Tranches d'âge"] == selected_age)
    ]
    .groupby("Milieu", as_index=False)
    .agg(
        Taux_moyen=("Taux_chomage", "mean")
    )
)

fig_residence = px.bar(
    residence_df,
    x="Milieu",
    y="Taux_moyen",
    text="Taux_moyen",
    labels={
        "Milieu": "Milieu de résidence",
        "Taux_moyen": "Taux moyen de chômage (%)"
    },
    title=f"Chômage selon le milieu — {selected_age}, {selected_year}"
)

fig_residence.update_traces(
    texttemplate="%{text:.1f}%"
)

fig_residence.update_layout(
    xaxis_title="Milieu",
    yaxis_title="Taux moyen de chômage (%)"
)

st.plotly_chart(
    fig_residence,
    use_container_width=True
)


# --------------------------------------------------
# 7. EVOLUTION TRIMESTRIELLE HISTORIQUE
# --------------------------------------------------

st.markdown("---")
st.markdown("### Évolution trimestrielle historique")

history_df = df_valid[
    (df_valid["Tranches d'âge"] == selected_age)
    & (df_valid["Milieu"] == selected_milieu)
].sort_values(
    ["Année", "Numero_trimestre"]
)

period_order = history_df["Periode"].drop_duplicates().tolist()

fig_history = px.line(
    history_df,
    x="Periode",
    y="Taux_chomage",
    markers=True,
    category_orders={"Periode": period_order},
    labels={
        "Periode": "Période",
        "Taux_chomage": "Taux de chômage (%)"
    },
    title=f"Évolution du chômage — {selected_age}, {selected_milieu}"
)

fig_history.update_layout(
    xaxis_title="Trimestre",
    yaxis_title="Taux de chômage (%)"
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

display_df = selected_df[
    [
        "Tranches d'âge",
        "Milieu",
        "Année",
        "Trimestre",
        "Taux_chomage"
    ]
].copy()

display_df = display_df.rename(
    columns={
        "Tranches d'âge": "Tranche d'âge",
        "Milieu": "Milieu",
        "Année": "Année",
        "Trimestre": "Trimestre",
        "Taux_chomage": "Taux de chômage (%)"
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

    **Périodicité :** données trimestrielles.

    **Moyenne annuelle :** moyenne arithmétique des taux
    trimestriels disponibles pour la tranche d'âge et le milieu
    sélectionnés.

    **Données manquantes :** les observations sans taux de chômage
    sont exclues des calculs et des graphiques.

    ---

    Le taux de chômage concerne la population active et ne représente
    pas la proportion de toutes les personnes d'une tranche d'âge
    qui sont sans emploi. Les personnes inactives ne sont pas incluses
    dans son dénominateur.
    """
)

st.caption(
    "Morocco Labour Market Intelligence | "
    "Projet académique EMSI | Source : HCP"
)
