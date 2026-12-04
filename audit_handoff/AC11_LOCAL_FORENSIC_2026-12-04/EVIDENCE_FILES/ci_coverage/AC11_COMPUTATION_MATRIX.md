# AC-11 — ЕДИНАЯ МАТРИЦА ВЫЧИСЛЕНИЙ CI COVERAGE

**Источник:** первичные артефакты на диске `D:\ft_userdata` (файлы, JSON-чектойнт, манифесты SHA-256, preregistration документы, отчёты аудита).
**Дата:** 01.12.2026
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; вычисления не запускались.

---

## 0. Обзор матрицы

Матрица охватывает все запланированные единицы CI coverage по preregistration v1.1.0-FIXED §12 и уточняющим версиям v1.1.1-AC11 / v1.2.0-AC11 / v1.3.0-AC11.

CI coverage вычисляется для DGPs с constant β₁ (отрицательные contrôle AC-N1…N12, β₁=0; положительные contrôle AC-P1…P10 × {0.10, 0.20, 0.40} наследуют размеро-validность от corresponding null DGP; AC-P9 — descriptive only, не gated).

Уровни доверия: 90%, 95%, 99%.
n_rep = 10 000; n = 300; α = 0.05.
Две независимые валидационные серии: A (seed 2026112502) и B (seed 2026112503) — Type I/power/multiple testing.
Две confirmatory серии: A (seed 2026112703) и B (seed 2026112704) — CI coverage.

---

## 1. Статус валидаций A и B (Type I error, power, multiple testing)

| Единица | Сеed | N_REP | DGPs | Файлов на диске | Статус | Creditable |
|---------|------|-------|------|-----------------|--------|------------|
| Validation A | 2026112502 | 10 000 | 42 (12 null + 30 positive) | 42 per-DGP + aggregate + multiple_testing | COMPLETED | ✅ VERIFIED_VALID |
| Validation B | 2026112503 | 10 000 | 42 (12 null + 30 positive) | 42 per-DGP + aggregate + multiple_testing | COMPLETED | ✅ VERIFIED_VALID |

**Доказательство:** директории `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\` и `validation_B\` содержат все 42 per-DGP файла каждая. Clean-room reproduction: 128/128 сравнений совпали. AC-1…AC-10 и AC-12 — PASS. D-5: 12/12 null DGPs имеют ≥1 size-valid метод в обеих валидациях.

---

## 2. Матрица CI coverage (AC-11 proper)

### 2.1 Методы и их применимость (per v1.3.0-AC11 §3.6 / §4.1)

| # | Метод | Семейство | CI процедура | Применимые DGP | block_len / b |
|---|-------|-----------|-------------|----------------|---------------|
| 1 | hac_fixed_lag | HAC | Аналитическая | IID, hetero-only | — |
| 2 | hac_andrews | HAC | Аналитическая (Andrews) | IID | — |
| 3 | hac_prewhiten | HAC | Аналитическая (pre-whiten) | Serial dependence | — |
| 4 | block_bootstrap_studentized | Bootstrap | Studentized bootstrap-t | IID, hetero-only | block_len=11 |
| 5 | stationary_bootstrap_studentized | Bootstrap | Studentized bootstrap-t | IID, hetero-only | p=1/11 |
| 6 | wild_bootstrap_studentized_rademacher | Wild Bootstrap | Studentized bootstrap-t | IID, hetero-only, heavy tails | n_boot=2000 |
| 7 | wild_bootstrap_studentized_mammen | Wild Bootstrap | Studentized bootstrap-t | IID, hetero-only, heavy tails | n_boot=2000 |
| 8 | dependent_wild_bootstrap_studentized_rademacher | DWB | Studentized bootstrap-t | Все 12 структур | n_boot=2000 |
| 9 | dependent_wild_bootstrap_studentized_mammen | DWB | Studentized bootstrap-t | Все 12 структур | n_boot=2000 |
| 10 | block_wild_bootstrap_studentized_rademacher | Block Wild | Studentized bootstrap-t | Serial + heteroskedasticity | block_len=11 |
| 11 | block_wild_bootstrap_studentized_mammen | Block Wild | Studentized bootstrap-t | Serial + heteroskedasticity | block_len=11 |
| 12 | subsampling_studentized | Subsamping | Studentized subsampling | Простые структуры (NOT AC-N6, N8, N12) | b=6 (v1.3.0-AC11) |

### 2.2 Единицы вычислений по методам (статус завершения)

**Размер: 12 методов × 12 отрицательных DGPs × 3 уровня × 2 валидации = 864 единицы CI coverage (для отрицательных DGPs).**
**Положительные DGPs: 9 DGPs × 3 эффекта × применимые методы × 3 уровня × 2 валидации ≈ дополнительные единицы.**

| Метод | DGPs (отриц., где применим) | Вычислено в Val A | Вычислено в Val B | Confirmatory A (checkpoint) | Confirmatory B | Статус | Creditable к AC-11 |
|-------|------------------------------|-------------------|-------------------|------------------------------|----------------|--------|---------------------|
| hac_fixed_lag | AC-N1, N4, N5, N8, N9, N11 (6 DGPs) | ✅ Да (в per-DGP файлах) | ✅ Да (в per-DGP файлах) | 6×3=18 (частично в чекпоинте) | 0 | PARTIAL (FAIL на AC-N12) | ❌ НЕТ (FAIL на большинстве DGPs, incl. AC-N12) |
| hac_andrews | AC-N1 (1 DGP) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1 (3 уровня) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| hac_prewhiten | AC-N2, N3, N6, N7, N10, N12 (6 DGPs) | ❌ Нет | ❌ Нет | В чекпоинте AC-N2, N3 (6×3=18) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| block_bootstrap_studentized | AC-N1 (1 DGP) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1 (3 уровня) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| stationary_bootstrap_studentized | AC-N1 (1 DGP) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1 (3 уровня) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| wild_bootstrap_studentized_rademacher | AC-N1, N4, N5, N8 (4 DGPs) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1, N4 (6 уровней) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| wild_bootstrap_studentized_mammen | AC-N1, N4, N5, N8 (4 DGPs) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1, N4 (6 уровней) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| dependent_wild_bootstrap_studentized_rademacher | Все 12 DGPs | ❌ Нет | ❌ Нет | В чекпоинте AC-N1..N4 (12 уровней) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| dependent_wild_bootstrap_studentized_mammen | Все 12 DGPs | ❌ Нет | ❌ Нет | В чекпоинте AC-N1..N4 (12 уровней) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| block_wild_bootstrap_studentized_rademacher | AC-N2, N3, N6, N7, N10 (5 DGPs) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1, N2, N3 (9 уровней) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| block_wild_bootstrap_studentized_mammen | AC-N2, N3, N6, N7, N10 (5 DGPs) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1, N2, N3 (9 уровней) | 0 | PARTIAL | ⚠️ NOT_VERIFIABLE (b=7 код) |
| subsampling_studentized | AC-N1, N2, N3, N4, N5, N7, N9, N10, N11 (9 DGPs) | ❌ Нет | ❌ Нет | В чекпоинте AC-N1..N3 (9 уровней, b=7) | 0 | PARTIAL | ❌ НЕТ (b=7 ≠ b=6 по v1.3.0-AC11) |

**Итого по чекпоинту Series A: 26 вычислений (DGP×метод пар), 78 уровней доверия.**
**Серия B: 0 вычислений (чектойнт файла не существует).**

### 2.3 Детали 26 завершённых вычислений (чектойнт Series A)

Путь: `...\research_staging\AC11_CI_COVERAGE_STAGING\code\results\ci_coverage_confirmatory_confirm_a_checkpoint.json`
Seed: 2026112703 (частично израсходовано, 26/304)
Код на момент вычислений: `subsample_b=7` (старый код, до исправления b=7→6)
block_len для subsampling: 11 (в чекпоинте `subsampling_studentized_b7` с `block_len: 11`, `n_subsample: 290`)

| DGP | Методы (26 всего) | Статус протокола v1.3.0-AC11 |
|-----|-------------------|------------------------------|
| AC-N1 | block_bs, stationary_bs, wild_rad, wild_mam, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_fixed_lag, hac_andrews (11) | ⚠️ b=7 для subsampling (требуется b=6); семя частично израсходовано |
| AC-N2 | DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_prewhiten (6) | ⚠️ то же |
| AC-N3 | DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_prewhiten (6) | ⚠️ то же |
| AC-N4 | wild_rad, wild_mam, DWB_rad (3) | ⚠️ то же |

**Вывод:** 26 вычислений НЕ могут быть засчитаны под v1.3.0-AC11, так как:
1. Использовался b=7, а v1.3.0-AC11 §2 элемент 8 требует b=6 (floor(300^(1/3))=6);
2. Seed 2026112703 частично израсходован (не является "genuinely fresh and independent");
3. Код был версией v1.1.1-AC11 (docstring), не соответствующей v1.3.0-AC11.

---

## 3. Статистические результаты (вычисленные, из чекпоинта и staging)

### 3.1 Из чекпоинта Series A (26 вычислений, seed 2026112703, b=7 код)

| DGP | Метод | 90% | 95% | 99% | MC CI 90% | MC CI 95% | MC CI 99% | Pass all 3? |
|-----|-------|-----|-----|-----|-----------|-----------|-----------|-------------|
| AC-N1 | block_bootstrap_studentized | 0.9013 ✅ | 0.9498 ✅ | 0.9884 ✅ | [0.8941,0.9059] | [0.9457,0.9543] | [0.9880,0.9920] | ✅ |
| AC-N1 | stationary_bootstrap_studentized | 0.9016 ✅ | 0.9501 ✅ | 0.9882 ✅ | … | … | … | ✅ |
| AC-N1 | wild_bootstrap_studentized_rademacher | 0.8965 ✅ | 0.9477 ✅ | 0.9874 ❌ | … | … | … | ❌ (99% FAIL) |
| AC-N1 | wild_bootstrap_studentized_mammen | 0.8959 ✅ | 0.9483 ✅ | 0.9870 ❌ | … | … | … | ❌ (99% FAIL) |
| AC-N1 | DWB_studentized_rademacher | 0.8964 ✅ | 0.9477 ✅ | 0.9874 ❌ | … | … | … | ❌ (99% FAIL) |
| AC-N1 | DWB_studentized_mammen | 0.8959 ✅ | 0.9483 ✅ | 0.9870 ❌ | … | … | … | ❌ (99% FAIL) |
| AC-N1 | block_wild_bootstrap_studentized_rademacher | 0.9004 ✅ | 0.9510 ✅ | 0.9882 ✅ | … | … | … | ✅ |
| AC-N1 | block_wild_bootstrap_studentized_mammen | 0.9012 ✅ | 0.9493 ✅ | 0.9879 ❌ | … | … | … | ❌ (99% FAIL) |
| AC-N1 | subsampling_studentized_b7 | 0.9114 ❌ | 0.9553 ❌ | 0.9863 ❌ | … | … | … | ❌ (over-conservative) |
| AC-N1 | hac_fixed_lag | 0.8904 ❌ | 0.9449 ❌ | 0.9862 ❌ | … | … | … | ❌ (all FAIL) |
| AC-N1 | hac_andrews | 0.8939 ❌ | 0.9484 ✅ | 0.9878 ❌ | … | … | … | ❌ (90, 99 FAIL) |
| AC-N2 | DWB_studentized_rademacher | 0.8983 ✅ | 0.9477 ✅ | 0.9884 ✅ | … | … | … | ✅ |
| AC-N2 | DWB_studentized_mammen | 0.8988 ✅ | 0.9473 ✅ | 0.9868 ❌ | … | … | … | ❌ (99% FAIL) |
| AC-N2 | block_wild_bootstrap_studentized_rademacher | 0.9011 ✅ | 0.9506 ✅ | 0.9901 ✅ | … | … | … | ✅ |
| AC-N2 | block_wild_bootstrap_studentized_mammen | 0.9014 ✅ | 0.9510 ✅ | 0.9899 ✅ | … | … | … | ✅ |
| AC-N2 | subsampling_studentized_b7 | 0.9040 ✅ | 0.9512 ✅ | 0.9850 ❌ | … | … | … | ❌ (99% FAIL) |
| AC-N2 | hac_prewhiten | 0.9978 ❌ | 0.9995 ❌ | 1.0000 ❌ | … | … | … | ❌ (all over) |
| AC-N3 | DWB_studentized_rademacher | 0.8931 ❌ | 0.9429 ❌ | 0.9847 ❌ | … | … | … | ❌ (all FAIL) |
| AC-N3 | DWB_studentized_mammen | 0.8905 ❌ | 0.9417 ❌ | 0.9847 ❌ | … | … | … | ❌ (all FAIL) |
| AC-N3 | block_wild_bootstrap_studentized_rademacher | 0.8926 ❌ | 0.9444 ❌ | 0.9863 ❌ | … | … | … | ❌ (all FAIL) |
| AC-N3 | block_wild_bootstrap_studentized_mammen | 0.8928 ❌ | 0.9442 ❌ | 0.9875 ❌ | … | … | … | ❌ (99% FAIL, 90/95 FAIL) |
| AC-N3 | subsampling_studentized_b7 | 0.9103 ❌ | 0.9561 ❌ | 0.9881 ✅ | … | … | … | ❌ (90, 95 FAIL) |
| AC-N3 | hac_prewhiten | 0.8796 ❌ | 0.9336 ❌ | 0.9805 ❌ | … | … | … | ❌ (all FAIL) |
| AC-N4 | wild_bootstrap_studentized_rademacher | 0.8928 ❌ | 0.9456 ❌ | 0.9856 ❌ | … | … | … | ❌ (all FAIL) |
| AC-N4 | wild_bootstrap_studentized_mammen | 0.8927 ❌ | 0.9446 ❌ | 0.9851 ❌ | … | … | … | ❌ (all FAIL) |
| AC-N4 | DWB_studentized_rademacher | 0.8924 ❌ | 0.9455 ❌ | 0.9856 ❌ | … | … | … | ❌ (all FAIL) |

### 3.2 Staging CI coverage (deterministic, seed 2026112502/2026112503, percentile методы)

| DGP × β₁ | Метод | 90% | 95% | 99% | Статус |
|----------|-------|-----|-----|-----|--------|
| AC-N1 × 0.0 | block_bootstrap_percentile | 0.8950 ✅ | 0.9465 ✅ | 0.9884 ✅ | PASS all |
| AC-N1 × 0.0 | wild_bootstrap_rademacher_percentile | 0.8918 ❌ | 0.9437 ❌ | 0.9871 ❌ | FAIL all |
| AC-N1 × 0.0 | DWB_rademacher_percentile | 0.8915 ❌ | 0.9436 ❌ | 0.9871 ❌ | FAIL all |
| AC-N6 × 0.0 | DWB_rademacher_percentile | 0.8922 ❌ | 0.9373 ❌ | 0.9838 ❌ | FAIL all |
| AC-N1 × 0.0 | subsampling_percentile (b=11) | 1.0000 ❌ | 1.0000 ❌ | 1.0000 ❌ | Over-conservative |
| AC-N12 × 0.0 | subsampling_percentile (b=11) | 1.0000 ❌ | 1.0000 ❌ | 1.0000 ❌ | Over-conservative |
| AC-P10 × 0.2 | subsampling_percentile (b=11) | 1.0000 ❌ | 1.0000 ❌ | 1.0000 ❌ | Over-conservative |
| AC-N1 × 0.0 | hac_fixed_lag (Val seed) | 0.8911 ❌ | 0.9433 ❌ | 0.9881 ✅ | PARTIAL |
| AC-N12 × 0.0 | hac_fixed_lag (Val seed) | 0.8747 ❌ | 0.9310 ❌ | 0.9793 ❌ | FAIL all |

---

## 4. Общая сводка матрицы

| Категория | Количество единиц | Статус |
|-----------|-------------------|--------|
| Validation A (Type I/power/multiple testing, 42 DGPs) | 42 per-DGP файла | VERIFIED_VALID |
| Validation B (Type I/power/multiple testing, 42 DGPs) | 42 per-DGP файла | VERIFIED_VALID |
| CI coverage: hac_fixed_lag (Val A + Val B, 42 DGPs × 2) | 84 | Вычислено, FAIL на большинстве DGPs |
| CI coverage: bootstrap/wild-bootstrap/subsampling (Val A + Val B) | ~0 | НЕ вычислялось в оригинальной валидации |
| Confirmatory A CI coverage (26/304, b=7 код) | 26 DGP×метод пар | NOT CREDITABLE (b≠6, семя частично израсходовано) |
| Confirmatory B CI coverage (0/304) | 0 | NOT STARTED |
| **Всего запланированных CI coverage единиц** | **~864 (отриц. DGPs) + положительные** | |
| **Creditable к AC-11** | **0 CI coverage единиц** | (только Validation A/B Type I/power/multiple testing) |

---

## 5. Статусы по Confirmatory A и Confirmatory B

### Confirmatory A (seed 2026112703)

| Параметр | Значение |
|----------|----------|
| Запланировано вычислений | 304 (243 bootstrap/wild/subsampling + 61 HAC) |
| Завершено (чектойнт) | 26 / 304 |
| Остаток | 278 / 304 |
| Статус завершения | PARTIAL (не creditable) |
| Creditable к AC-11 | ❌ НЕТ |
| Причина | b=7 ≠ b=6 (v1.3.0-AC11); семя частично израсходовано; версия кода v1.1.1-AC11 ≠ v1.3.0-AC11 |

### Confirmatory B (seed 2026112704)

| Параметр | Значение |
|----------|----------|
| Запланировано вычислений | 304 |
| Завершено | 0 / 304 |
| Чектойнт файла | Не существует |
| Статус завершения | NOT STARTED |
| Creditable к AC-11 | ❌ НЕТ |

---

## 6. Вычисления, не засчитываемые к AC-11, с причинами

| Единица | Причина не-засчитывания | Статус |
|---------|------------------------|--------|
| 26 вычислений Confirmatory A (seed 2026112703) | b=7 вместо b=6 (v1.3.0-AC11 §2 эл.8); семя частично израсходовано; версия кода v1.1.1-AC11 | PARTIAL / NOT CREDITABLE |
| 278 оставшихся вычислений Confirmatory A | Не выполнены | PARTIAL |
| 304 вычисления Confirmatory B | Не выполнены | NOT STARTED |
| Bootstrap/wild-bootstrap/subsampling CI coverage в Validation A/B | Никогда не вычислялось (только p-values, не CI) | MISSING |
| hac_fixed_lag CI coverage на AC-N12 | Вычислено, но FAIL (0.875/0.934/0.984) | VERIFIED_INVALID (FAIL) |
| hac_fixed_lag CI coverage на большинстве остальных DGPs | Вычислено, но FAIL на 90%/95% уровнях | VERIFIED_INVALID (FAIL) |
