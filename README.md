# Morocco Labour Market Intelligence

### Analyse et exploration du marché du travail au Maroc

**Morocco Labour Market Intelligence** est un projet d'analyse de données consacré à l'étude du marché du travail marocain à partir des statistiques officielles du Haut-Commissariat au Plan (HCP).

L'objectif est de transformer des données statistiques en indicateurs compréhensibles et en visualisations interactives afin de faciliter l'exploration du chômage et de l'emploi selon différentes dimensions territoriales et démographiques.

---

## Objectifs du projet

- Étudier l'évolution du taux de chômage au Maroc.
- Comparer les disparités entre les régions et les provinces/préfectures.
- Analyser les différences selon le sexe, l'âge et le milieu de résidence.
- Explorer conjointement les indicateurs d'emploi et de chômage.
- Développer un tableau de bord interactif destiné à l'exploration et à l'aide à la compréhension des données.

## Sources des données

Les données utilisées proviennent du **Haut-Commissariat au Plan (HCP)**, notamment des statistiques issues de l'Enquête Nationale sur l'Emploi.

Les jeux de données couvrent plusieurs dimensions :

| Dimension        | Description                                           |
| ---------------- | ----------------------------------------------------- |
| Régionale        | Chômage par région, sexe et milieu                    |
| Provinciale      | Chômage par province/préfecture                       |
| Emploi           | Taux d'emploi par territoire                          |
| Âge et résidence | Chômage selon les tranches d'âge et le milieu         |
| Comparaison      | Exploration conjointe des taux d'emploi et de chômage |

Les périodes couvertes varient selon les jeux de données.

## Fonctionnalités du dashboard

Le dashboard est développé avec **Streamlit** et propose six espaces d'analyse :

1. **Vue d'ensemble** : indicateurs clés et évolution du chômage national.
2. **Chômage régional** : comparaison des régions et analyse des disparités selon le sexe et le milieu.
3. **Chômage provincial** : classement et exploration des provinces/préfectures.
4. **Emploi provincial** : comparaison territoriale du taux d'emploi.
5. **Emploi et chômage** : analyse comparative, corrélations et évolutions conjointes.
6. **Âge et milieu de résidence** : exploration du chômage selon les tranches d'âge et le milieu urbain/rural.

Les pages proposent des filtres interactifs et des visualisations adaptées aux données analysées.

## Architecture du projet

```text
morocco-labour-market-intelligence/
│
├── dashboard/
│   ├── app.py
│   ├── assets/
│   ├── components/
│   ├── pages/
│   │   ├── 01_overview.py
│   │   ├── 02_regional_unemployment.py
│   │   ├── 03_provincial_unemployment.py
│   │   ├── 04_provincial_employment.py
│   │   ├── 05_employment_unemployment_comparison.py
│   │   └── 06_age_unemployment.py
│   └── utils/
│       └── data_loader.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
├── reports/
├── src/
├── tests/
│   └── test_data_loader.py
│
├── .gitignore
└── README.md
```

## Technologies utilisées

- **Python** : langage principal.
- **Pandas** : manipulation et préparation des données.
- **NumPy** : calculs numériques.
- **Plotly** : visualisations interactives.
- **Streamlit** : développement du dashboard.
- **Pytest** : tests automatisés.

## Installation et lancement

### 1. Cloner le dépôt

```bash
git clone https://github.com/Oussamak05/morocco-labour-market-intelligence.git
cd morocco-labour-market-intelligence
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

Activation sous Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Installer les dépendances

```bash
python -m pip install streamlit pandas numpy plotly pytest
```

### 4. Lancer le dashboard

Depuis la racine du projet :

```bash
python -m streamlit run dashboard/app.py
```

## Tests et validation

Les tests automatisés peuvent être exécutés avec :

```bash
python -m pytest -v
```

La compilation des fichiers Python peut être vérifiée avec :

```bash
python -m compileall dashboard tests
```

## Méthodologie et limites

- Les données sont préparées avant leur utilisation dans le dashboard.
- Les valeurs manquantes sont conservées lorsqu'elles ne peuvent pas être validées ou remplacées de manière justifiée.
- Les indicateurs comparatifs calculés à partir de moyennes territoriales non pondérées ne doivent pas être interprétés comme des taux nationaux officiels du HCP.
- Les corrélations présentées décrivent des associations statistiques et ne démontrent pas de relations causales.
- Les périodes et les couvertures géographiques varient selon les jeux de données.

## Équipe

Projet académique réalisé dans le cadre du Projet de Fin d'Année (PFA) à l'EMSI Casablanca.

## Statut du projet

Le dashboard interactif et ses six espaces d'analyse sont implémentés. Les tests automatisés de la couche de chargement des données ont été exécutés avec succès.

Les améliorations et validations complémentaires sont suivies au fur et à mesure de l'avancement du projet.
