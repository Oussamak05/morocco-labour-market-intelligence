
"""
Unit tests for the Morocco Labour Market Intelligence data loader.

Run with:
    python -m pytest -v
"""

import pandas as pd
import pytest

from dashboard.utils import data_loader


# --------------------------------------------------
# 1. VALID DATASET
# --------------------------------------------------

def test_validate_dataset_accepts_valid_dataframe():
    """A valid dataset should pass structural validation."""

    df = pd.DataFrame({
        "Milieu": ["National"],
        "Région": ["Casablanca-Settat"],
        "Sexe": ["Féminin"],
        "Année": [2025],
        "Taux_chomage": [15.2],
    })

    result = data_loader.validate_dataset(
        df,
        "regional_unemployment"
    )

    assert result.equals(df)


# --------------------------------------------------
# 2. INVALID SCHEMA
# --------------------------------------------------

def test_validate_dataset_rejects_missing_columns():
    """A dataset with missing required columns must be rejected."""

    df = pd.DataFrame({
        "Milieu": ["National"],
        "Région": ["Casablanca-Settat"],
    })

    with pytest.raises(ValueError, match="invalid schema"):
        data_loader.validate_dataset(
            df,
            "regional_unemployment"
        )


# --------------------------------------------------
# 3. EMPTY DATASET
# --------------------------------------------------

def test_validate_dataset_rejects_empty_dataframe():
    """An empty dataset must not be accepted."""

    df = pd.DataFrame(columns=[
        "Milieu",
        "Région",
        "Sexe",
        "Année",
        "Taux_chomage",
    ])

    with pytest.raises(ValueError, match="empty"):
        data_loader.validate_dataset(
            df,
            "regional_unemployment"
        )


# --------------------------------------------------
# 4. MISSING VALUES
# --------------------------------------------------

def test_validate_dataset_preserves_missing_values():
    """
    Legitimate missing observations must not be
    automatically deleted by structural validation.
    """

    df = pd.DataFrame({
        "Milieu": ["National", "Rural"],
        "Région": ["Casablanca-Settat", "Fès-Meknès"],
        "Sexe": ["Féminin", "Masculin"],
        "Année": [2025, 2025],
        "Taux_chomage": [15.2, None],
    })

    result = data_loader.validate_dataset(
        df,
        "regional_unemployment"
    )

    assert len(result) == 2
    assert result["Taux_chomage"].isna().sum() == 1


# --------------------------------------------------
# 5. UNKNOWN DATASET
# --------------------------------------------------

def test_get_dataset_path_rejects_unknown_dataset():
    """Unknown dataset identifiers must raise ValueError."""

    with pytest.raises(ValueError, match="Unknown dataset"):
        data_loader.get_dataset_path("unknown_dataset")


# --------------------------------------------------
# 6. MISSING CSV FILE
# --------------------------------------------------

def test_load_dataset_rejects_missing_file(
    tmp_path,
    monkeypatch
):
    """A missing CSV file must raise FileNotFoundError."""

    # Redirect the data directory to a temporary folder.
    monkeypatch.setattr(
        data_loader,
        "DATA_DIR",
        tmp_path
    )

    with pytest.raises(FileNotFoundError, match="not found"):
        data_loader.load_dataset("regional_unemployment")


# --------------------------------------------------
# 7. SUCCESSFUL CSV LOADING
# --------------------------------------------------

def test_load_dataset_reads_and_validates_csv(
    tmp_path,
    monkeypatch
):
    """A valid CSV should be loaded and validated successfully."""

    df = pd.DataFrame({
        "Milieu": ["National"],
        "Région": ["Casablanca-Settat"],
        "Sexe": ["Féminin"],
        "Année": [2025],
        "Taux_chomage": [15.2],
    })

    # Create a temporary processed-data directory.
    monkeypatch.setattr(
        data_loader,
        "DATA_DIR",
        tmp_path
    )

    # Create the expected CSV file.
    csv_path = (
        tmp_path /
        "i_i3287_long.csv"
    )

    df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Load the dataset through our actual loader.
    result = data_loader.load_dataset(
        "regional_unemployment"
    )

    assert result.shape == (1, 5)
    assert result["Taux_chomage"].iloc[0] == pytest.approx(15.2)
