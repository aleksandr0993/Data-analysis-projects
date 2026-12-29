# Data analysis portfolio

[![GitHub](https://img.shields.io/badge/GitHub-aleksandr0993-181717?logo=github)](https://github.com/aleksandr0993)

Bilingual portfolio of **exploratory data analysis** and **introductory ML** projects for a Data Scientist resume. Machine-learning projects (10 notebooks) live in a sibling repo: [**Data-Science-projects**](https://github.com/aleksandr0993/Data-Science-projects) ([refactoring PR](https://github.com/aleksandr0993/Data-Science-projects/pull/2)).

---

## Projects

| Project | Task | Stack | Key result |
|---------|------|-------|------------|
| [01 — Video game sales EDA](projects/01-video-game-sales-eda/) | Trends & campaign insights (2017 planning) | pandas, SciPy, Seaborn | Welch tests: XOne vs PC *p*≈0.42; Action vs Sports *p*≈2.2×10⁻¹³ |
| [02 — Mobile plan recommendation](projects/02-mobile-plan-recommendation/) | Smart / Ultra classification | scikit-learn | RF: test accuracy **≈0.818**, vs dummy **≈0.694** |
| *03–07* | *Reserved for 5 more Practicum projects* | — | See [docs/ADDING_A_PROJECT.md](docs/ADDING_A_PROJECT.md) |

## Data

| File | Source |
|------|--------|
| [`datasets/games.csv`](datasets/games.csv) | [Yandex Practicum S3](https://code.s3.yandex.net/datasets/games.csv) |
| [`datasets/users_behavior.csv`](datasets/users_behavior.csv) | [Yandex Practicum S3](https://code.s3.yandex.net/datasets/users_behavior.csv) |

Notebooks search for `datasets/` from the current working directory upward, then fall back to the S3 URLs. This works from the repo root and from a project folder.

These CSV files are educational datasets published for Yandex Practicum exercises and mirrored at `code.s3.yandex.net`. They are stored here so the notebooks can be reproduced. Redistribution terms follow the original publisher; this repository does not claim ownership of the raw data.

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# from the repository root
jupyter notebook projects/01-video-game-sales-eda/video-game-sales-eda.ipynb
jupyter notebook projects/02-mobile-plan-recommendation/mobile-plan-recommendation.ipynb
```

Execute from the repo root:

```bash
jupyter nbconvert --execute --to notebook --inplace projects/01-video-game-sales-eda/video-game-sales-eda.ipynb
jupyter nbconvert --execute --to notebook --inplace projects/02-mobile-plan-recommendation/mobile-plan-recommendation.ipynb
python -m pytest tests
```

In Google Colab, clone the repository or rely on the S3 fallback inside `resolve_data_path`.

## Portfolio roadmap (two repos)

1. Maintain this repo for **EDA / statistics / light ML** (slots `03`–`07` for upcoming Practicum work).
2. Merge [Data-Science-projects PR #2](https://github.com/aleksandr0993/Data-Science-projects/pull/2) for the **10 ML** notebooks.
3. Cross-link both repos from your resume; optional later merge into one `data-science-portfolio` monorepo (`analysis/` + `ml/`).
4. Avoid duplicating the mobile-tariff project — canonical copy is **02** here; link from the ML repo after merge.

**Contact:** [github.com/aleksandr0993](https://github.com/aleksandr0993)

---

# Портфолио по анализу данных

Двуязычная витрина проектов **EDA** и базового **ML** для резюме Data Scientist. Продвинутые ML-проекты (10 ноутбуков): репозиторий [**Data-Science-projects**](https://github.com/aleksandr0993/Data-Science-projects) ([PR с рефакторингом](https://github.com/aleksandr0993/Data-Science-projects/pull/2)).

## Проекты

| Проект | Задача | Стек | Результат |
|--------|--------|------|-----------|
| [01 — Анализ продаж игр](projects/01-video-game-sales-eda/) | Закономерности и кампания 2017 | pandas, SciPy, Seaborn | Гипотезы: XOne vs PC *p*≈0,42; Action vs Sports *p*≈2,2×10⁻¹³ |
| [02 — Рекомендация тарифов](projects/02-mobile-plan-recommendation/) | Классификация Smart / Ultra | scikit-learn | RF на test **≈0,818** accuracy, dummy **≈0,694** |
| *03–07* | *5 будущих проектов Практикума* | — | [docs/ADDING_A_PROJECT.md](docs/ADDING_A_PROJECT.md) |

## Данные и запуск

Ноутбуки ищут `datasets/` вверх от текущей папки, затем используют S3. CSV — учебные датасеты Практикума; они лежат в репозитории для воспроизводимости, права на исходные данные остаются у публикатора. Запуск и тесты — в разделе **How to run**.

## Дальнейшие шаги

1. Добавить 5 проектов в `projects/03`…`07` по шаблону.
2. Влить PR в Data-Science-projects и перекрёстно ссылаться из README.
3. Заполнить профиль GitHub (имя, bio, pin репозиториев).

**Контакт:** [github.com/aleksandr0993](https://github.com/aleksandr0993)