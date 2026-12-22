# Contributing

Thanks for helping with Task Board! Bug reports, ideas, translations and code are all welcome.

## Add a language

The card, its editor and the quick entry texts live in plain JSON files, so a new language needs no code.

1. Open [`custom_components/task_board/frontend/translations/en.json`](custom_components/task_board/frontend/translations/en.json)
   and save a copy as `<language>.json` in the same folder, for example `fr.json` or `pt-br.json`
   (the lower case language code Home Assistant uses).
2. Translate the **values**. Keep the keys and placeholders like `{title}`, `{n}` or `{date}` as they are.
   Keys you leave out fall back to English.
3. Optional, for the quick entry (`Trash tomorrow 18:00`): add `quick_weekdays` (a list of 7 words, **Sunday first**)
   and `quick_relative` (for example `{"demain": 1, "après-demain": 2}`). German and English words always work.
4. Test it: set `language: fr` in the card. The language list in the card editor accepts any language code.

Notifications and the integration's own settings are translated separately:

- `custom_components/task_board/translations/<language>.json` (Home Assistant's settings dialogs and entity names)
- `custom_components/task_board/i18n.py` (notification texts, currently German and English)

## Report a bug

Please use the [issue form](../../issues/new/choose). The Home Assistant version, the Task Board version
and the logs (**Settings → System → Logs**, search for `task_board`) help a lot.

## Code

- The integration is plain Python in `custom_components/task_board/`, the card is one dependency-free JavaScript file.
- Keep the changes small and focused, and mention them in `CHANGELOG.md`.
- **Every release raises the version in all of these places together**, otherwise open dashboards do not notice the update:
  - `version` in `custom_components/task_board/manifest.json`
  - `FRONTEND_VERSION` in `custom_components/task_board/const.py`
  - `FALLBACK_VERSION` in `custom_components/task_board/frontend/task-board-card.js`

  Add a section for the new version at the top of `CHANGELOG.md`. The test `test_versions_match` fails if the three versions differ.
- The GitHub workflow `Validate` (hassfest, HACS, Ruff and the tests) must pass.
- Run the checks locally (Python 3.13):

  ```bash
  pip install -r requirements_test.txt
  ruff check .
  python -m pytest
  ```

  Tests live in `tests/`. Changes to repeating tasks, rotation or reminders should come with a test.
