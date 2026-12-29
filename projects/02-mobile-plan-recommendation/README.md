# Mobile plan recommendation

## English

Binary classification: recommend **Smart** vs **Ultra** mobile plan from usage (calls, minutes, SMS, data). Compared four sklearn models with stratified split; selected **Random Forest** on validation (**~0.813** accuracy); **~0.818** on test; Dummy **~0.694**.

| | |
|---|---|
| **Notebook** | [`mobile-plan-recommendation.ipynb`](mobile-plan-recommendation.ipynb) |
| **Data** | [`../../datasets/users_behavior.csv`](../../datasets/users_behavior.csv) |
| **Stack** | pandas, scikit-learn (Pipeline + StandardScaler) |

## Русский

Классификация тарифов «Смарт» / «Ультра» по поведению абонента. Сравнение моделей, подбор на validation, оценка на test, baseline DummyClassifier.

| | |
|---|---|
| **Ноутбук** | [`mobile-plan-recommendation.ipynb`](mobile-plan-recommendation.ipynb) |
| **Данные** | [`../../datasets/users_behavior.csv`](../../datasets/users_behavior.csv) |