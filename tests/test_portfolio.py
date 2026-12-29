"""Static checks for the portfolio notebooks and datasets."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = [
    ROOT / "projects/01-video-game-sales-eda/video-game-sales-eda.ipynb",
    ROOT / "projects/02-mobile-plan-recommendation/mobile-plan-recommendation.ipynb",
]


def _notebook_text(path: Path) -> str:
    nb = json.loads(path.read_text(encoding="utf-8"))
    return "\n".join("".join(cell.get("source", [])) for cell in nb["cells"])


def test_datasets_have_expected_columns():
    games = pd.read_csv(ROOT / "datasets/games.csv")
    users = pd.read_csv(ROOT / "datasets/users_behavior.csv")
    assert {"Name", "Platform", "Year_of_Release", "Genre", "NA_sales"} <= set(games.columns)
    assert list(users.columns) == ["calls", "minutes", "messages", "mb_used", "is_ultra"]
    assert len(users) == 3214


def test_notebooks_have_no_reviewer_markup():
    for path in NOTEBOOKS:
        text = _notebook_text(path)
        assert "alert alert-" not in text
        assert "Комментарии ревьюера" not in text
        assert "read_csv('/datasets/" not in text
        assert 'read_csv("/datasets/' not in text
        assert "resolve_data_path" in text


def test_games_notebook_review_fixes():
    text = _notebook_text(NOTEBOOKS[0])
    assert "fillna(-1)" not in text
    assert "как -1" not in text
    assert "games_act['critic_score']" not in text
    assert "by_platform=False" in text
    assert "games_scored[games_scored['genre'] == genre]" in text
    assert "genre_stat = games_act.pivot_table" in text


def test_tariff_notebook_has_no_unused_imports():
    text = _notebook_text(NOTEBOOKS[1])
    assert "import numpy as np" not in text
    assert "accuracy_score" not in text
    assert "stratify=target" in text
