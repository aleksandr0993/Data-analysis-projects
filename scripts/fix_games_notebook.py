#!/usr/bin/env python3
import json
from pathlib import Path

PATH = Path("projects/01-video-game-sales-eda/video-game-sales-eda.ipynb")
nb = json.loads(PATH.read_text(encoding="utf-8"))


def src_join(c):
    return "".join(c.get("source", []))


def set_src(c, text: str):
    c["source"] = [line + "\n" for line in text.split("\n")]
    c["outputs"] = []
    c["execution_count"] = None


new_cells = []
for c in nb["cells"]:
    s = src_join(c)
    if "!pip install mplcursors" in s:
        continue
    new_cells.append(c)

nb["cells"] = new_cells

for c in nb["cells"]:
    s = src_join(c)
    if c["cell_type"] == "code":
        s = s.replace("games['user_score'] = games['user_score'].fillna(-1)\n", "")
        s = s.replace("(games['user_score'] > 0)", "(games_scored['user_score'] > 0)")
        s = s.replace("games[(games['platform']", "games_act[(games_act['platform']")
        if "def create_bar" in s:
            s = s.replace(
                "to_plot = games.query('year_of_release.notna()')",
                "to_plot = games.dropna(subset=['year_of_release'])",
            )
            s = s.replace("games.query('year_of_release.notna()')", "games.dropna(subset=['year_of_release'])")
        if "def create_lines" in s:
            s = """def create_lines(platforms=None, query=None):
    df = games.copy()
    if query:
        df = df.query(query)
    if platforms:
        df = df[df['platform'].isin(platforms)]
    grouped = (
        df.groupby(['year_of_release', 'platform'])['sales_total']
        .sum()
        .reset_index()
    )
    plt.figure(figsize=(20, 8))
    for platform in sorted(grouped['platform'].unique()):
        part = grouped[grouped['platform'] == platform]
        plt.plot(part['year_of_release'], part['sales_total'], marker='o', label=platform)
    plt.title('Динамика продаж по платформам')
    plt.xlabel('Год релиза')
    plt.ylabel('Продажи, млн копий')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()
"""
        if "def create_boxplot" in s:
            s = """def create_boxplot(title=None, query_condition=None, ylims=None):
  import pandas as pd
  data = games_act.copy()
  if query_condition:
      data = data.query(query_condition)
  plt.figure(figsize=(12, 6))
  data.boxplot(column='sales_total', by='platform', rot=45)
  plt.suptitle('')
  if title:
      plt.title(title)
  plt.ylabel('Продажи, млн копий')
  if ylims:
      plt.ylim(*ylims)
  plt.tight_layout()
  plt.show()
"""
        if "mplcursors" in s:
            continue
        set_src(c, s)
    elif c["cell_type"] == "markdown":
        if "Заплним пропуски близкой датой" in s:
            continue
        if s.strip().startswith("# 0. Описание проекта"):
            set_src(
                c,
                """# 0. Описание проекта

Интернет-магазин «Стримчик»: по данным продаж и оценок до 2016 года нужно найти закономерности успешных игр и подготовить рекомендации для маркетинговой кампании 2017 года.""",
            )
        if "## 7. Общий вывод" in s and "Самое большое влияние" in s:
            set_src(
                c,
                """# 7. Общий вывод

- Для периода **2013–2015** лидируют **PS4, XOne** (рост продаж); часть старых платформ снижает оборот.
- Жанры **Action**, **Sports**, **Shooter** дают наибольшую выручку в выбранном окне; в регионах NA/EU доминируют схожие жанры, в JP — другой микс платформ и рейтингов.
- **Оценки критиков** сильнее связаны с продажами, чем оценки пользователей (корреляции по топ-платформам).
- Для кампании 2017: ставка на **PS4 / XOne**, жанры **Action / Sports / Shooter**, отдельные креативы для **Японии**.
- По гипотезам (Welch t-test, α=0.05): средние user score **XOne vs PC** статистически не различаются; **Action vs Sports** — различаются.""",
            )
        if "Мы не можем отклонить нулевую гипотезу" in s:
            set_src(
                c,
                """При p-value > 0.05 **не отвергаем нулевую гипотезу**: нет статистически значимых различий средних user score XOne и PC в выбранном срезе.""",
            )
        if "Распределения оценок пользователей и критиков практически симметричны" in s:
            set_src(
                c,
                """Распределения оценок **правосторонне смещены** (больше игр со средними и высокими оценками, чем с очень низкими); хвосты по высоким оценкам ограничены шкалой.""",
            )

# Fix year column handling cell
for c in nb["cells"]:
    s = src_join(c)
    if "games['year_of_release'] = games['year_of_release'].astype('int')" in s:
        set_src(
            c,
            """games['year_of_release'] = pd.to_numeric(games['year_of_release'], errors='coerce')
games['year_of_release'].value_counts(dropna=False).head()""",
        )

# After split assignment cell, add games_act if missing duplicate
for c in nb["cells"]:
    if "games_act = games.query('year_of_release >= 2013" in src_join(c):
        break
else:
    pass

PATH.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("Patched", PATH)