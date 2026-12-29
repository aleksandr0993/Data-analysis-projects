# Adding a project / Добавление проекта

## English

1. Create a folder under `projects/` with the next number prefix, e.g. `projects/03-your-project-slug/`.
2. Add `your-project-slug.ipynb` and a short bilingual `README.md` (task, stack, key metric, data source).
3. Put data in `datasets/` or document an external URL + local path fallback (see existing notebooks).
4. Add an **English summary** cell at the top of the notebook and keep the main narrative in Russian if you prefer.
5. Remove course reviewer comments, checklists, and `!pip install` cells; pin dependencies in the root `requirements.txt`.
6. Run the notebook top-to-bottom and commit executed outputs for GitHub rendering.
7. Update the root [`README.md`](../README.md) project table.

### Folder template

```
projects/03-your-project-slug/
  README.md
  your-project-slug.ipynb
```

## Русский

1. Создайте папку в `projects/` с порядковым номером, например `projects/03-your-project-slug/`.
2. Положите ноутбук и краткий двуязычный `README.md` (задача, стек, метрика, источник данных).
3. Данные — в `datasets/` или ссылка + локальный путь (как в существующих ноутбуках).
4. В начале ноутбука — блок **English summary**; основной текст можно оставить на русском.
5. Удалите комментарии ревьюера, чек-листы и `!pip`; зависимости — в корневом `requirements.txt`.
6. Прогоните ноутбук целиком и закоммитьте outputs.
7. Обновите таблицу проектов в корневом [`README.md`](../README.md).