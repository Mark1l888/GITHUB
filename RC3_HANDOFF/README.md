# HYBRID AC-11 — Audit Repository Snapshot

Локальный снимок для независимого аудита ChatGPT (FINAL GO / NO-GO REVIEW HANDOFF, RC3).

## Назначение

Этот репозиторий содержит полный комплект файлов RC3 для независимого аудита HYBRID AC-11. Собран в соответствии с согласованным перечнем AC-11 FINAL GO / NO-GO REVIEW HANDOFF.

## Источник

Исходные файлы взяты из `D:\ft_userdata\AC11_REVIEW_HANDOFF` (хранит полный перечень handoff, SHA-256 уже сверены).
Папка `D:\ft_userdata` оставлена полностью неизменной.

## Структура

| Категория | Путь | Описание |
|-----------|------|----------|
| 01_PREREGISTRATION | `01_PREREGISTRATION\` | Preregistration документы RC3 (v1.4.0, v1.4.1-RC1, v1.4.1-RC3-DRAFT), SHA-256, Release Lock, DIFF-отчёты, политики multiple testing, owner decisions |
| 02_SOURCE_CODE | `02_SOURCE_CODE\` | Исходный код RC3: runner, dgp, stats, hypothesis_registry, make_manifest, gate/experiment_gate, gate/gate_token |
| 03_STATISTICAL_METHODS | `03_STATISTICAL_METHODS\` | Статистические методы: dgp_ac.py, stats_ac.py, stats_ac_ci.py |
| 04_GOVERNANCE | `04_GOVERNANCE\` | experiment_gate.py, gate_token.py, hypothesis_registry.py, дефект-LEDGER, критический ремедиационный отчёт, политики multiple testing |
| 05_SEEDS_AND_MANIFESTS | `05_SEEDS_AND_MANIFESTS\` | Семена, SHA256-манифесты, preflight/readiness/test отчёты, timestamp proof, make_manifest.py |
| 06_TESTS | `06_TESTS\` | Тесты RC3 (16 файлов), run_all_tests.py |
| 07_AUDIT_HISTORY | `07_AUDIT_HISTORY\` | Аудит-отчёты, финальный integrity-отчёт, RC3 ремедиация |
| 09_INDEX_AND_HASHES | `09_INDEX_AND_HASHES\` | Индекс с SHA-256, состояние передачи, список отсутствующих файлов |

## Полнота комплекта

- Всего файлов: **70** (67 по индексу handoff + 3 служебных: индекс, transfer state, missing files)
- Общий объём: **1 222 763 байта**
- SHA-256 каждого файла совпадает с `09_INDEX_AND_HASHES\AC11_REVIEW_HANDOFF_INDEX.md` (100% совпадений)
- Все файлы кодировки UTF-8

## Отсутствующие доказательства

См. `09_INDEX_AND_HASHES\MISSING_FILES.md`. Ключевыеgap:
- Нет `requirements.txt` / `pyproject.toml` / lock-файлов на уровне проекта (зависимости только в `research_venv`, не скопированы)
- Нет `conftest.py`, `pytest.ini`, `setup.cfg`, `tox.ini`
- Нет critic signoff (`critic_signoff = APPROVED`)
- Нет `can_run_confirmatory = ALLOW`
- Preregistration остаётся в статусе DRAFT (не заморожен)
- Research Status = PAUSED остаётся в силе
- Confirmatory A и B не выполнялись, чекпоинты не существуют
- Нет внешнего TSA/OpenTimestamps для v1.4.1-RC3
- Нет `AC11_RELEASE_NOTES.md` для RC3
- Нет лога stdout/stderr последнего запуска тестов

## Ограничения (жёстко)

- Исходный `D:\ft_userdata` не изменён.
- Не затронуты: `autonomous_stop.txt`, Research Status, Experiment Gate, Governance, семена.
- Не включены: секреты, API keys, `.env`, виртуальные окружения, кэши, рыночные датасеты.
- `.git` не удалён, настройки приватности не менялись, репозиторий не публиковался.

## Проверка на секреты

Проведено сканирование содержимого на секреты/ключи (см. раздел ниже). Секреты не обнаружены.
