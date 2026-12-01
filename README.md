# AC-11 Independent Methodological Review Evidence Bundle

**Bundle name:** `AC11_INDEPENDENT_REVIEW_EVIDENCE_20261201`  
**Created:** 2026-12-01  
**Purpose:** Export of primary evidence for independent methodological review of AC-11 (HYBRID 3.0) by an external methodologist (ChatGPT).  
**Scope:** Read-only export of existing materials. No computations, no experiments, no changes to source code, preregistration, gate, registry, ledger, or holdout.

---

## 1. Назначение пакета

Этот пакет содержит первичные документы, методологические материалы, исходный код статистических методов и существующие эмпирические результаты, необходимые независимому методологу для проверки:

- методологии AC-11;
- применимости CI-методов к положительным DGP (AC-P1…AC-P10);
- AC-P10 и соответствующего AC-N12;
- subsampling (b = floor(n^(1/3)) = 6 при n=300);
- DEFECT-023 / S-01 (множественное тестирование, ложное принятие, MC-полосы, эквивалентный маржин δ).

Пакет przygotован исключительно как доказательный экспорт. Никакие исходные материалы не изменялись. Никаких вычислений или экспериментов не запускалось.

---

## 2. Структура пакета

| Директория | Содержание |
|---|---|
| `01_governance_and_preregistration/` | Нормативные документы: preregistration v1.4.0-AC11, owner decisions log/memo, computation matrix, defect ledger, Path A stage1 remediated draft |
| `02_owner_decisions/` | Owner decision request (AC11_OWNER_DECISION_REQUEST.md) |
| `03_critic_reviews_and_remediation/` | История независимого review: critic review stage1, stage1 remediation report, cell-level matrix, matrix reconstruction report, critic handoff, final completion report, final path decision correction |
| `04_dgp_definitions_and_applicability/` | DGP-реестр и генератор (dgp_ac.py), отчёт о наследовании size-validity, preregistration RC4 draft (§10 эквивалентность/множественное тестирование) |
| `05_ci_method_implementations/` | Исходники статистических методов: stats_ac_ci.py (12 CI методов, coverage, MC bands, non-finite handling), stats_ac.py (HAC, prewhitened HAC, bootstrap nulls, Holm-Bonferroni), ac11_runner_common.py (confirmatory runner) |
| `06_multiple_testing_and_mc_bands/` | Multiple testing policy, open decision, unit/integration тесты на MC-полосы и контракт покрытия |
| `07_existing_validation_results/` | Существующие результаты Validation A и Validation B (агрегаты, per-DGP, манифесты, multiple testing, CI coverage чекпоинт) |
| `08_pw_hac_exploratory/` | Exploratory AC-N12/prewhitened HAC: run_prewhitened_hac_correct.py, all_12_dgps_n300.json, ACN12 statistical root cause report |
| `09_tests_and_reproducibility/` | Unit и integration тесты (gate, provenance, seed routing, defect fixes, diagnostic mode, experiment gate, HAC invalid CI, и др.) |

Корневые файлы пакета:
- `README.md` — этот файл (назначение, структура, первичные/отчётные файлы, exploratory/confirmatory, отсутствующие сведения).
- `SHA256_MANIFEST.csv` — манифест целостности (relative_path, original_source_path, file_size_bytes, sha256, document_type, evidence_role).
- `MISSING_EVIDENCE.md` — перечисление файлов, которые не удалось найти/включить, с причинами.

---

## 3. Первичные файлы vs отчёты

### Первичные файлы (источники, а не пересказы)

- `01_governance_and_preregistration/AC11_PREREGISTRATION_V1_4_0_AC11.md` — preregistration v1.4.0-AC11 (D3, D5, §16, §19, subsampling, методы, критерии применимости)
- `01_governance_and_preregistration/AC11_OWNER_DECISIONS_LOG.md` — журнал решений владельца
- `01_governance_and_preregistration/AC11_OWNER_DECISION_MEMO.md` — мемо решений владельца
- `01_governance_and_preregistration/AC11_COMPUTATION_MATRIX.md` — матрица вычислений
- `01_governance_and_preregistration/AC11_DEFECT_LEDGER.md` — реестр дефектов (в т.ч. DEFECT-023)
- `01_governance_and_preregistration/AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md` — Path A stage1 remediated draft
- `02_owner_decisions/AC11_OWNER_DECISION_REQUEST.md` — запрос на решение владельца
- `03_critic_reviews_and_remediation/AC11_STAGE1_CELL_LEVEL_MATRIX.csv` — cell-level матрица stage1
- `04_dgp_definitions_and_applicability/dgp_ac.py` — канонический генератор DGP и реестр (12 отрицательных AC-N + 10 положительных AC-P × 3 эффекта = 42 DGP×effect ячейки; определения размеров эффекта; null/alternative отображения)
- `05_ci_method_implementations/stats_ac_ci.py` — 12 CI-методов, функции покрытия, MC-полосы, обработка non-finite/invalid интервалов
- `05_ci_method_implementations/stats_ac.py` — HAC, prewhitened HAC, bootstrap null векторы, Holm-Bonferroni
- `05_ci_method_implementations/ac11_runner_common.py` — confirmatory runner
- `06_multiple_testing_and_mc_bands/AC11_MULTIPLE_TESTING_POLICY.md` — политика múltiples тестирования
- `06_multiple_testing_and_mc_bands/AC11_MULTIPLE_TESTING_OPEN_DECISION.md` — открытое решение по múltiple тестированию
- `07_existing_validation_results/*.json` — существующие результаты Validation A/B
- `08_pw_hac_exploratory/run_prewhitened_hac_correct.py` — скрипт расчёта MC-полос (prewhitened HAC)
- `08_pw_hac_exploratory/all_12_dgps_n300.json` — существующие результаты
- `09_tests_and_reproducibility/*.py` — unit/integration тесты

### Отчёты (производные документы, где выводы пересказаны)

- `03_critic_reviews_and_remediation/AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md`
- `03_critic_reviews_and_remediation/AC11_STAGE1_REMEDIATION_REPORT.md`
- `03_critic_reviews_and_remediation/AC11_MATRIX_RECONSTRUCTION_REPORT.md`
- `03_critic_reviews_and_remediation/AC11_INDEPENDENT_CRITIC_HANDOFF.md`
- `03_critic_reviews_and_remediation/AC11_FINAL_COMPLETION_REPORT.md`
- `03_critic_reviews_and_remediation/AC11_FINAL_PATH_DECISION_CORRECTION.md`
- `04_dgp_definitions_and_applicability/AC11_FINAL_INTEGRITY_REPORT.md`
- `04_dgp_definitions_and_applicability/AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md`
- `08_pw_hac_exploratory/ACN12_STATISTICAL_ROOT_CAUSE_AND_CANDIDATES.md`

---

## 4. Основные вопросы независимой проверки

1. **Применимость методов к положительным DGP:** какие из 12 CI-методов size-valid на каждом из 10 положительных DGP (AC-P1…AC-P10) при n=300 и 3 размерах эффекта {0.10, 0.20, 0.40}?
2. **AC-P10 и AC-N12:** AC-P10 структурно идентичен AC-N12 (только β₁ изменён). Какова применимость методов к AC-P10? Является ли это решением D3 (Reading B)?
3. **Subsampling:** b = floor(300^(1/3)) = 6. Может ли subsampling-семья пройти при n=300? Документирован как блокер (D5).
4. **DEFECT-023 / S-01:** контролируется ли ложное принятие (false acceptance)? Является ли сравнение с MC-полосой equivalence test или только descriptive diagnostic? Выбран ли δ? Применяется ли Holm-Bonferroni к family CI-coverage?
5. **Наследование size-validity:** наследуют ли положительные contrôle (AC-P1…P8, AC-P10) size-validity от соответствующих null DGP через эквивариантность студентизированного pivot-интервала к сдвигу β₁? (AC-P9 — только описательно.)

---

## 5. Статус результатов: exploratory vs confirmatory

- **Confirmatory (существующие):** Validation A и Validation B (42 DGP×effect каждая, n=300, N_REP=10 000, семена 2026112502 / 2026112503, код v1.1.0-FIXED / RC1). CI coverage вычислялся только для `hac_fixed_lag` (FAIL на большинстве DGPs). Bootstrap / wild-bootstrap / subsampling — **NOT TESTED** (0/42 DGPs в оригинале).
- **Exploratory:** AC-N12/prewhitened HAC материалы в `08_pw_hac_exploratory/` (run_prewhitened_hac_correct.py, all_12_dgps_n300.json, ACN12 root cause). Явно помечены exploratory.
- **Не включать в подтверждение:** ни одно из exploratory-результатов не является независимым подтверждением.

Подробности по каждому набору (происхождение, seed, N_REP, версия кода, статус exploratory/confirmatory, SHA-256) — в `SHA256_MANIFEST.csv` и первичных файлах.

---

## 6. Какие сведения отсутствуют

См. `MISSING_EVIDENCE.md`. Кратко:

- Некоторые файлы из перечня задания существуют только как содержание, встроенное в первичные файлы (реестр 42 DGP — в dgp_ac.py; правила наследования size-validity — в AC11_FINAL_INTEGRITY_REPORT.md и preregistration §6; методологические спецификации применимости — в preregistration §5, §17).
- Отдельные файлы, не найденные как самостоятельные документы, перечислены в `MISSING_EVIDENCE.md` с указанием, где искали и какие утверждения остаются непроверенными.
- Отсутствующие файлы не превращены в предполагаемые выводы.

---

## 7. Целостность

Все файлы копированы без изменения содержимого. SHA-256 каждого исходника сравнивается с SHA-256 его копии — все совпадают (см. `SHA256_MANIFEST.csv`). Пакет просканирован на секреты/учётные данные — реальных credentials, API-ключей, токенов или паролей не обнаружено (совпадения с паттернами — только mentions модуля `secrets` Python и общих слов).

---

## 8. Ограничения

- Это экспорт доказательств, а не изменение исследовательского проекта.
- Исходные материалы не изменены.
- Никаких вычислений, экспериментов, Monte Carlo, bootstrap, CI-расчётов, Validation A/B не запускалось.
- Пакет загружается в отдельную ветку приватного репозитория GitHub `Mark1l888/GITHUB` (visibility: private). Нет слияния с main/master, нет force push, нет изменения видимости.
