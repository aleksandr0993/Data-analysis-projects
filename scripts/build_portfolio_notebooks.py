#!/usr/bin/env python3
"""Build cleaned portfolio notebooks from legacy Practicum submissions."""
from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEGACY_GAMES = ROOT / "review_homework_id_110267-2.ipynb"
LEGACY_TARIFF = ROOT / "7f850db4-f7ae-40b2-a9b6-a4c91e440c49.ipynb"
OUT_GAMES = ROOT / "projects/01-video-game-sales-eda/video-game-sales-eda.ipynb"
OUT_TARIFF = ROOT / "projects/02-mobile-plan-recommendation/mobile-plan-recommendation.ipynb"

DATA_LOADER = '''from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "datasets" if "__file__" in globals() else Path("../../datasets")
# When running as notebook, resolve from cwd or repo root
try:
    DATA_DIR
except NameError:
    pass

def resolve_data_path(filename: str) -> str:
    candidates = [
        Path("datasets") / filename,
        Path("../../datasets") / filename,
        Path("../../../datasets") / filename,
    ]
    for p in candidates:
        if p.exists():
            return str(p.resolve())
    return f"https://code.s3.yandex.net/datasets/{filename}"
'''

GAMES_LOADER_CELL = '''from pathlib import Path

def resolve_data_path(filename: str) -> str:
    for p in (Path("datasets") / filename, Path("../../datasets") / filename):
        if p.exists():
            return str(p.resolve())
    return f"https://code.s3.yandex.net/datasets/{filename}"
'''

EN_SUMMARY_GAMES = """## English summary

**Task:** Exploratory analysis of video game sales (1980–2016) for an online store planning a 2017 campaign.

**Data:** ~16.7k games; regional sales, critic/user scores, ESRB rating.

**Methods:** Data cleaning, trend and platform lifecycle analysis, regional portraits, Pearson correlation, Welch two-sample t-tests (α = 0.05).

**Key results:** (updated after notebook execution — see conclusion section.)

---
"""


def is_review_cell(src: str) -> bool:
    if "alert alert-" in src and "Комментарии студента" not in src:
        return True
    if "Комментарии ревьюера" in src or "ревью 2" in src.lower():
        return True
    if src.strip().startswith("Привет, меня зовут") and "проверю твой проект" in src:
        return True
    return False


def clean_games_notebook() -> None:
    nb = json.loads(LEGACY_GAMES.read_text(encoding="utf-8"))
    new_cells = []
    for c in nb["cells"]:
        src = "".join(c.get("source", []))
        if not src.strip() and c["cell_type"] == "markdown":
            continue
        if not src.strip() and c["cell_type"] == "code":
            continue
        if is_review_cell(src):
            continue
        if "Комментарии студента" in src:
            continue
        new_cells.append(deepcopy(c))

    # Prepend English summary after TOC cell 0
    summary_cell = {
        "cell_type": "markdown",
        "metadata": {},
        "source": EN_SUMMARY_GAMES.splitlines(keepends=True),
    }
    new_cells.insert(1, summary_cell)

    # Patch imports cell (was cell 6)
    for c in new_cells:
        src = "".join(c.get("source", []))
        if c["cell_type"] == "code" and "import pandas as pd" in src and "ttest_ind" in src:
            c["source"] = [
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "import seaborn as sns\n",
                "from scipy.stats import ttest_ind\n",
                GAMES_LOADER_CELL + "\n",
                "\n",
                "pd.set_option('display.max_columns', None)\n",
                "pd.options.display.float_format = '{:,.2f}'.format\n",
                "fontd = {\n",
                "    'family': 'serif',\n",
                "    'color': 'darkred',\n",
                "    'weight': 'normal',\n",
                "    'size': 25,\n",
                "}\n",
            ]
            c["outputs"] = []
            c["execution_count"] = None
            break

    replacements = [
        ("pd.read_csv('/datasets/games.csv')", "pd.read_csv(resolve_data_path('games.csv'))"),
        ("games['year_of_release'] = games['year_of_release'].fillna(2027)\n", ""),
        ("games['critic_score'] = games['critic_score'].fillna(-1)\n", ""),
        ("games['user_score'] = games['user_score'].fillna(-1)\n", ""),
        ("games = games.query('year_of_release >= 2013  & year_of_release <= 2015')", "games_act = games.query('year_of_release >= 2013 & year_of_release <= 2015').copy()"),
        ("games = games.query('critic_score>-1 & user_score>-1')", "games_scored = games_act.query('critic_score.notna() & user_score.notna()').copy()"),
        ("!pip install mplcursors\nimport mplcursors\n", ""),
        ("year_of_release != 2027", "year_of_release.notna()"),
        ("game_genres = games['genre'].unique()\ngame_genres = game_genres[:-1]", "game_genres = games_scored['genre'].unique()"),
        ("pc_ratings = games[(games['genre'] == 'Sports')", "sports_ratings = games_scored[(games_scored['genre'] == 'Sports')"),
        ("ttest_ind(action_ratings, pc_ratings, equal_var=False)", "ttest_ind(action_ratings, sports_ratings, equal_var=False)"),
        ("ttest_ind(xbox_one_ratings, pc_ratings)", "ttest_ind(xbox_one_ratings, pc_ratings, equal_var=False)"),
        ("Число выпущенных игр", "Продажи, млн копий"),
        (".applymap(", ".map("),
    ]

    # Use games_act / games_scored in downstream where games was filtered
    for c in new_cells:
        src = "".join(c.get("source", []))
        if c["cell_type"] != "code":
            continue
        if "!pip" in src:
            continue
        for old, new in replacements:
            src = src.replace(old, new)
        if "games_ps4 = games[" in src and "games_act" not in src:
            src = src.replace("games[(games['platform']", "games_act[(games_act['platform']")
            src = src.replace("games['", "games_act['")
        if "create_bar(" in src or "create_lines(" in src or "create_boxplot(" in src:
            src = src.replace("games.query", "games_act.query").replace("games.groupby", "games_act.groupby")
        if "top_in_regions_plot" in src and "games[" in src:
            src = src.replace("games['ESRB_description']", "games_act['ESRB_description']")
            src = src.replace("games[games['rating']", "games_act[games_act['rating']")
        if "for genre in game_genres" in src and "games[games['genre']" in src:
            src = src.replace("games[games['genre']", "games_scored[games_scored['genre']")
        if "games['user_score'] * 10" in src:
            src = src.replace("games['user_score']", "games_scored['user_score']")
            src = src.replace("games['critic_score']", "games_scored['critic_score']")
        if "xbox_one_ratings = games[" in src:
            src = src.replace("games[(games['platform']", "games_scored[(games_scored['platform']")
        if "action_ratings = games[" in src:
            src = src.replace("games[(games['genre']", "games_scored[(games_scored['genre']")
        if "critic_genre = games.pivot" in src:
            src = src.replace("games.pivot", "games_scored.pivot")
        if "from matplotlib.axes._axes import _log" in src:
            src = re.sub(r"from matplotlib\.axes\._axes import.*\n.*\n", "", src)
        c["source"] = [line + ("\n" if not line.endswith("\n") else "") for line in src.splitlines()]
        if c["source"] and not c["source"][-1].endswith("\n"):
            c["source"][-1] += "\n"
        c["outputs"] = []
        c["execution_count"] = None

    nb["cells"] = new_cells
    nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    OUT_GAMES.parent.mkdir(parents=True, exist_ok=True)
    OUT_GAMES.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {OUT_GAMES} ({len(new_cells)} cells)")


def make_tariff_notebook() -> None:
    """Create a clean tariff classification notebook from scratch."""
    cells = []

    def md(text: str):
        cells.append({"cell_type": "markdown", "metadata": {}, "source": [text + "\n"]})

    def code(text: str):
        cells.append(
            {
                "cell_type": "code",
                "metadata": {},
                "execution_count": None,
                "outputs": [],
                "source": [line + "\n" for line in text.split("\n")],
            }
        )

    md(
        """## English summary

**Task:** Classify mobile subscribers into **Smart** (0) or **Ultra** (1) plans from monthly usage features.

**Data:** 3,214 rows; calls, minutes, messages, `mb_used`.

**Methods:** Stratified 60/20/20 split; compare Decision Tree, k-NN, Logistic Regression, Random Forest with validation tuning; Dummy baseline; F1 and confusion matrix on test.

**Key results:** (filled after execution.)
"""
    )
    md("# Рекомендация тарифов\n\nКлассификация тарифа «Смарт» / «Ультра» по поведению абонента.")
    md("## 1. Загрузка и изучение данных")
    code(
        """import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, classification_report
from sklearn.dummy import DummyClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

RANDOM_STATE = 12345

def resolve_data_path(filename: str) -> str:
    for p in (Path('datasets') / filename, Path('../../datasets') / filename):
        if p.exists():
            return str(p.resolve())
    return f'https://code.s3.yandex.net/datasets/{filename}'

df = pd.read_csv(resolve_data_path('users_behavior.csv'))
print('shape:', df.shape)
df.head()"""
    )
    code("df.info()\ndf.describe()")
    code(
        """target_dist = df['is_ultra'].value_counts(normalize=True)
print(target_dist)
target_dist.plot(kind='bar', title='Доля тарифов');"""
    )
    md("### Вывод\nПропусков нет; целевой признак `is_ultra` несбалансирован — используем стратификацию и метрики кроме accuracy.")
    md("## 2. Разбиение на выборки (60 / 20 / 20)")
    code(
        """features = df.drop(columns=['is_ultra'])
target = df['is_ultra']

X_train, X_temp, y_train, y_temp = train_test_split(
    features, target, test_size=0.4, random_state=RANDOM_STATE, stratify=target
)
X_valid, X_test, y_valid, y_test = train_test_split(
    X_temp, y_temp, test_size=0.5, random_state=RANDOM_STATE, stratify=y_temp
)
print(X_train.shape, X_valid.shape, X_test.shape)"""
    )
    md("## 3. Модели и подбор гиперпараметров на validation")
    code(
        """results = []

def evaluate_model(name, model, needs_scale=False):
    if needs_scale:
        pipe = Pipeline([('scaler', StandardScaler()), ('clf', model)])
    else:
        pipe = Pipeline([('clf', model)])
    pipe.fit(X_train, y_train)
    valid_acc = pipe.score(X_valid, y_valid)
    return pipe, valid_acc

# Decision Tree — grid
best_dtc, best_dtc_acc, best_dtc_params = None, 0, None
for max_depth in range(3, 16):
    for min_samples_split in range(2, 12, 2):
        for max_features in range(1, 5):
            m = DecisionTreeClassifier(
                random_state=RANDOM_STATE, max_depth=max_depth,
                min_samples_split=min_samples_split, max_features=max_features,
            )
            pipe, acc = evaluate_model('DTC', m, needs_scale=False)
            if acc > best_dtc_acc:
                best_dtc_acc, best_dtc, best_dtc_params = acc, pipe, (max_depth, min_samples_split, max_features)
print('DTC valid acc:', best_dtc_acc, best_dtc_params)

# k-NN — grid with scaling
best_knn, best_knn_acc, best_knn_params = None, 0, None
for n_neighbors in range(3, 21, 2):
    for weights in ('uniform', 'distance'):
        m = KNeighborsClassifier(n_neighbors=n_neighbors, weights=weights)
        pipe, acc = evaluate_model('KNN', m, needs_scale=True)
        if acc > best_knn_acc:
            best_knn_acc, best_knn, best_knn_params = acc, pipe, (n_neighbors, weights)
print('KNN valid acc:', best_knn_acc, best_knn_params)

# Logistic Regression — small grid with scaling
best_lr, best_lr_acc, best_lr_params = None, 0, None
for C in [0.01, 0.1, 1, 10]:
    for penalty in ('l2',):
        m = LogisticRegression(C=C, penalty=penalty, max_iter=1000, random_state=RANDOM_STATE)
        pipe, acc = evaluate_model('LR', m, needs_scale=True)
        if acc > best_lr_acc:
            best_lr_acc, best_lr, best_lr_params = acc, pipe, (C, penalty)
print('LR valid acc:', best_lr_acc, best_lr_params)

# Random Forest
best_rf, best_rf_acc, best_rf_params = None, 0, None
for n_estimators in range(50, 201, 25):
    for min_samples_split in range(2, 12, 2):
        m = RandomForestClassifier(
            n_estimators=n_estimators, min_samples_split=min_samples_split,
            random_state=RANDOM_STATE, n_jobs=-1,
        )
        pipe, acc = evaluate_model('RF', m, needs_scale=False)
        if acc > best_rf_acc:
            best_rf_acc, best_rf, best_rf_params = acc, pipe, (n_estimators, min_samples_split)
print('RF valid acc:', best_rf_acc, best_rf_params)

leaderboard = [
    ('DTC', best_dtc, best_dtc_acc),
    ('KNN', best_knn, best_knn_acc),
    ('LR', best_lr, best_lr_acc),
    ('RF', best_rf, best_rf_acc),
]
leaderboard.sort(key=lambda x: x[2], reverse=True)
for name, _, acc in leaderboard:
    print(f'{name}: {acc:.4f}')
best_name, best_model, best_valid_acc = leaderboard[0][0], leaderboard[0][1], leaderboard[0][2]
print('Chosen on validation:', best_name, best_valid_acc)"""
    )
    md("## 4. Оценка на тестовой выборке")
    code(
        """test_acc = best_model.score(X_test, y_test)
y_pred = best_model.predict(X_test)
test_f1 = f1_score(y_test, y_pred)
print('Test accuracy:', test_acc)
print('Test F1:', test_f1)
print(classification_report(y_test, y_pred, target_names=['Smart', 'Ultra']))
print('Confusion matrix:\\n', confusion_matrix(y_test, y_pred))"""
    )
    md("## 5. Проверка на адекватность (baseline)")
    code(
        """dummy = DummyClassifier(strategy='most_frequent', random_state=RANDOM_STATE)
dummy.fit(X_train, y_train)
print('Dummy valid acc:', dummy.score(X_valid, y_valid))
print('Dummy test acc:', dummy.score(X_test, y_test))"""
    )
    md("### Общий вывод\nИтоговые цифры — по результатам ячеек выше: модель выбирается по validation, тест оценивается один раз.")

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10.0"},
        },
        "cells": cells,
    }
    OUT_TARIFF.parent.mkdir(parents=True, exist_ok=True)
    OUT_TARIFF.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {OUT_TARIFF}")


if __name__ == "__main__":
    clean_games_notebook()
    make_tariff_notebook()