# HYBRID 3.0 — ФИНАЛЬНЫЙ НЕЗАВИСИМЫЙ КРИТИК HANDOFF: AC-11

**Назначение документа:** Передача независимому критику конкретной, идентифицированной версии preregistration с арифметически доказанной матрицей вычислений AC-11.

**Статус документа:** FINAL — создан для передачи критику. Дальнейшие документы и аудиты не создаются.

**Дата создания:** 01.12.2026  
**Режим проекта:** EXPLORATORY_ONLY; Research Status = PAUSED; `can_run_confirmatory = NOT ALLOW`; stop-файлы = STOP  
**Read-only:** Да. Существующие документы и проект не изменялись.

---

## 0. Исполнительное резюме

| Вопрос | Статус | Краткий вывод |
|--------|--------|---------------|
| SHA-256 preregistration совпадает с ожидаемым | **NOT VERIFIED** | Фактический hash `C5E2F722...` не совпадает с ожидаемым `D59428C0...` |
| Точные значения A, B, C раскрыты | **NOT VERIFIED** | В вычислительной матрице недостаёт детального перечня положительных DGPs × методов; арифметика матрицы содержит внутренние противоречия |
| Все 608 исходных ячеек присутствуют | **NOT VERIFIED** | Нельзя подтвердить из-за несоответствия сумм категорий |
| Двойной счёт отсутствует | **NOT VERIFIED** | Не может быть подтверждён без детальной матрицы |
| AC-N12 и AC-P10 не пересекаются | **VERIFIED** | Разные DGPs; D3 применяется к каждому отдельно |
| Subsampling cells рассчитаны корректно | **NOT VERIFIED** | Preregistration указывает 8 блокеров/серию; computation matrix — 9 (включая AC-N10) |
| Все исключения имеют нормативное основание | **PARTIALLY VERIFIED** | AC-N12/AC-P10 через D3 (подтверждено); subsampling через D5 (подтверждено); включение AC-N10 в subsampling — не уточнено |
| Сумма взаимоисключающих категорий = 608 | **NOT VERIFIED** | 130 + 2(A+B+C) = 608 дает A+B+C=239, но A+B+C+D=238 — противоречие на 1 ячейку/серию |
| 26 исторических некредитуемых вычислений не уменьшают объём | **VERIFIED** | Все 608 cells вычисляются заново |

**Готовность к передаче критику:** Документpreregistration идентифицирован (SHA-256 вычислен), но точные численные значения A, B, C не могут быть установлены из доступных первичных документов. Критику необходимо уточнить детальную матрицу положительных DGPs перед началом ревью.

---

## 1. Разрешение арифметики матрицы

### 1.1 Формулы из предыдущего отчёта

| Формула | Значение из отчёта |
|---------|-------------------|
| Mandatory: `M_total = 2×(54+A)` | 54 mandatory ячеек/серию для отрицательных DGPs; A = mandatory положительные ячейки/серию |
| AC-N12 exclusions (D3) | 6 (обе серии, по 3 на серию) |
| AC-P10 exclusions (D3) | `2×C` (C = ячеек AC-P10/серию) |
| Subsampling blockers | `16+2×B` (16 = 8 отрицательных/серию × 2 серии; B = положительных блокеров/серию) |
| Total | 608 |

Контрольная сумма из preregistration draft (Приложение A, таблица A.3):

```
M_total + 6 + 2×C + 2×(8+B) = 608
2×(54+A) + 6 + 2×C + 16 + 2×B = 608
130 + 2(A+B+C) = 608
A + B + C = 239
```

Но из таблицы A.2: `A + B + C + D = 238` (положительные DGPs/серию, где D = AC-P9 описательно).

**Противоречие:** A+B+C = 239 и A+B+C+D = 238 не могут быть одновременно истинны при D ≥ 0. Разница составляет 1 ячейку на серию (2 ячейки всего).

### 1.2 Детальная классификация отрицательных DGPs (AC-N1…N12, β₁=0)

| # | Метод | Семейство | Применимые отриц. DGPs | Ячеек/серию | D3 исключ. (N12) | Subsamping блокер | Mandatory/серию | Уровней | Нормативное основание |
|---|-------|-----------|----------------------|-------------|------------------|-------------------|-----------------|---------|----------------------|
| 1 | hac_fixed_lag | HAC | N1,N4,N5,N8,N9,N11 | 6 | Нет | Нет | **6 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 2 | hac_andrews | HAC | N1 | 1 | Нет | Нет | **1 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 3 | hac_prewhiten | HAC | N2,N3,N6,N7,N10,N12 | 6 | **1 (N12)** | Нет | **5 mandatory** | 3 | §16 el.1; D3 |
| 4 | block_bootstrap_studentized | Bootstrap | N1 | 1 | Нет | Нет | **1 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 5 | stationary_bootstrap_studentized | Bootstrap | N1 | 1 | Нет | Нет | **1 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 6 | wild_bootstrap_studentized_rademacher | Wild-bootstrap | N1,N4,N5,N8 | 4 | Нет | Нет | **4 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 7 | wild_bootstrap_studentized_mammen | Wild-bootstrap | N1,N4,N5,N8 | 4 | Нет | Нет | **4 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 8 | dependent_wild_bootstrap_studentized_rademacher | DWB | N1…N11 | 11 | **1 (N12)** | Нет | **11 mandatory** | 3 | §16 el.1; D3 |
| 9 | dependent_wild_bootstrap_studentized_mammen | DWB | N1…N11 | 11 | **1 (N12)** | Нет | **11 mandatory** | 3 | §16 el.1; D3 |
| 10 | block_wild_bootstrap_studentized_rademacher | Block Wild | N2,N3,N6,N7,N10 | 5 | Нет | Нет | **5 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 11 | block_wild_bootstrap_studentized_mammen | Block Wild | N2,N3,N6,N7,N10 | 5 | Нет | Нет | **5 mandatory** | 3 | §16 el.1; matriz §2.1 |
| 12 | subsampling_studentized | Subsamping | N1,N2,N3,N4,N5,N7,N9,N11 | 8 | N12 не применим | **Да** | **8 blockers** | 3 | §5.2; §16 el.8; D5 |

**Итого отриц. DGPs/серию:** 54 mandatory + 3 D3 + 8 subsamping = 65 (preregistration заявляет 66)

**Расхождение №1:** Computation matrix (§2.1, строка 12) указывает subsampling применимым к 9 отрицательным DGPs: `AC-N1, N2, N3, N4, N5, N7, N9, N10, N11`. Preregistration draft перечисляет только 8 (исключая N10). Если принять 9 блокеров/серию: 54 + 3 + 9 = 66 — совпадает с заявленным итогом. Точное число (8 или 9) **NOT VERIFIED**.

### 1.3 Детальная классификация положительных DGPs (AC-P1…P10 × {0.10, 0.20, 0.40})

| Категория | Ячеек/серию | Уровней/серию | Нормативное основание | Статус точного числа |
|-----------|-------------|---------------|----------------------|---------------------|
| Mandatory (HAC + bootstrap + wild-bootstrap, size-valid, excl P9 descr., excl P10 D3) | **A** | A × 3 | §16 el.1; matriz §2.2 | **NOT VERIFIED** |
| D3 исключение — AC-P10 (все методы × 3 эффекта) | **C** | C × 3 | D3 (Entry D3; maps к AC-N12) | **NOT VERIFIED** |
| Subsamping блокер (положительные DGPs) | **B** | B × 3 | §5.2; §16 el.8; D5 | **NOT VERIFIED** |
| AC-P9 описательно (не gated) | **D** | D × 3 | §16 el.1 (except AC-P9); matriz §2.2 | **NOT VERIFIED** |
| **Итого positif. DGPs** | **238** | **714** | 304 − 66 = 238 | Соответствует |

**Разъяснение из preregistration:** Положительные DGPs наследуют size-validность от corresponding null DGP per matriz §2.2. Точный перечень применимых методов для каждого положительного DGP×эффекта определяется из матрицы `AC11_COMPUTATION_MATRIX.md` (§2.2) и **должен быть зафиксирован** в финальной версии computation matrix перед confirmatory execution. Сумма A + B + C + D = 238 ячеек/серию.

**Попытка независимого расчёта A, B, C из применимости методов (NOT VERIFIED):**

Используя наследование от соответствующих отрицательных DGPs:

| Положительный DGP | Наследует от | Методы (приблизительно) | Mandatory (без subsampling) | Subsamping блокер |
|-------------------|-------------|------------------------|------------------------------|-------------------|
| P1 | N1 | hac_fixed_lag, hac_andrews, block_bs, stationary_bs, wild_rad, wild_mam, DWB_rad, DWB_mam, subsampling | 8 × 3 = 24 | 1 × 3 = 3 |
| P2 | N2 | hac_prewhiten, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling | 5 × 3 = 15 | 1 × 3 = 3 |
| P3 | N3 | как P2 | 5 × 3 = 15 | 1 × 3 = 3 |
| P4 | N4 | hac_fixed_lag, wild_rad, wild_mam, DWB_rad, DWB_mam, subsampling | 5 × 3 = 15 | 1 × 3 = 3 |
| P5 | N5 | как P4 | 5 × 3 = 15 | 1 × 3 = 3 |
| P6 | N6 | hac_prewhiten, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam | 5 × 3 = 15 | 0 |
| P7 | N7 | как P6 | 5 × 3 = 15 | 0 |
| P8 | N8 | как P4 | 5 × 3 = 15 | 1 × 3 = 3 |
| P9 | N9 | hac_fixed_lag, DWB_rad, DWB_mam, subsampling | D (описательно) | D (включено) |
| P10 | N10 | hac_prewhiten, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling | C (D3 исключ.) | C (включено) |

**Приблизительная сумма:** A ≈ 129, B ≈ 18, C ≈ 18, D ≈ 12 → A+B+C+D ≈ 177 ≠ 238. **Недостаёт 61 ячейки/серию.** Этот расчёт не может быть подтверждён первичными документами — computation matrix не детализирует применимость методов к положительным DGPs.

### 1.4 Итоговая сводка матрицы (обе серии)

| Категория | Ячеек (обе серии) | Уровней (обе серии) | Основание |
|-----------|-------------------|---------------------|-----------|
| Обязательные confirmatory computations | M_total = 2×(54+A) | M_total × 3 | Применимая preregistration (§16 el.1) |
| Исключения AC-N12 (D3) | 6 | 18 | Owner Decision D3 (Entry D3) |
| Исключения AC-P10 (D3) | 2×C | 2×C×3 | Owner Decision D3 |
| Subsamping blockers | 2×(8+B) или 2×(9+B) | × 3 | D5; completion criteria §16 el.8 |
| AC-P9 описательно | 2×D | 2×D×3 | §16 el.1 except AC-P9 |
| Исторические некредитуемые результаты | 26 | 78 | Не уменьшают новый confirmatory объём |
| **Итого матрицы** | **608** | **1824** | Контрольная сумма: 304 × 2 серии |

### 1.5 Проверки арифметики

| Проверка | Результат | Детали |
|----------|-----------|--------|
| 1. Все 608 исходных ячеек присутствуют | **NOT VERIFIED** | Сумма категорий не сходится: при A+B+C+D=238 и 54+3+8=65 negatives/серию получается 65+238=303 ≠ 304 на серию. Отсутствует 1 ячейка/серию. |
| 2. Нет двойного счёта | **NOT VERIFIED** | Не может быть подтверждён без детальной перечня ячеек. |
| 3. AC-N12 и AC-P10 не пересекаются | **VERIFIED** | Разные DGPs (AC-N12: β₁=0, AC-P10: β₁∈{0.10,0.20,0.40}); D3 применяется к каждому отдельно; нет общих ячеек. |
| 4. Subsampling cells рассчитаны корректно | **NOT VERIFIED** | Preregistration: 8 блокеров/серию (N1,N2,N3,N4,N5,N7,N9,N11). Computation matrix §2.1: 9 применимых DGPs (включая N10). Точное число не определено. |
| 5. Все исключения имеют точное нормативное основание | **PARTIALLY VERIFIED** | AC-N12/AC-P10 через D3 — подтверждено (Owner Decisions Log Entry D3, v1.4.0-AC11 §4, Owner Decision Memo D3'). Subsamping через D5 — подтверждено. Включение/исключение AC-N10 из subsampling — не уточнено. |
| 6. Сумма взаимоисключающих категорий = 608 | **NOT VERIFIED** | Формула дает A+B+C=239, но A+B+C+D=238 — противоречие на 1 ячейку/серию (2 всего). При исправлении subsampling на 9/серию: A+B+C=238, согласуется с D=0, но preregistration явно выделяет D (AC-P9) как отдельную категорию. |

### 1.6 Вывод по арифметике

**Точные численные значения A, B, C: NOT VERIFIED.**

Причины:
1. Computation matrix (`AC11_COMPUTATION_MATRIX.md`) не детализирует применимость методов к положительным DGPs (только к отрицательным, §2.1).
2. Preregistration draft содержит внутреннее противоречие: A+B+C=239 (из контрольной суммы) vs A+B+C+D=238 (из таблицы A.2).
3. Subsamping блокеры отрицательных DGPs: 8 (preregistration) vs 9 (computation matrix, включая AC-N10).
4. Критику необходимо запросить уточнённую computation matrix с детальным перечнем положительных DGPs × методов × эффектов перед началом ревью.

---

## 2. Review artifact — preregistration draft

### 2.1 Идентификационные данные

| Поле | Значение |
|------|----------|
| Полный путь к файлу | `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md` |
| Размер файла | 60 353 байта |
| Полный SHA-256 (фактический) | `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` |
| Статус документа | **DRAFT / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED** |
| Версия | VERSION PENDING (кандидат v1.4.1-AC11; финальный номер присваивается владельцем) |
| Идентификатор документа | AC11_PATH_A_PREREGISTRATION_DRAFT_v1 |

### 2.2 Проверка ранее сообщённого hash

| Hash | Источник | Совпадает с фактическим? |
|------|----------|-------------------------|
| `D59428C032D725D1A12D6EF91E4B50F86603D5A8B4AD2DBFBF6B1AEE0431FC6D` | Задача (ранее сообщённый) | **НЕТ** — не совпадает |

**Вывод:** Ранее сообщённый hash `D59428C032D725D1A12D6EF91E4B50F86603D5A8B4AD2DBFBF6B1AEE0431FC6D` **не идентифицирует** файл `AC11_PATH_A_PREREGISTRATION_DRAFT.md` в его текущем состоянии. Фактический SHA-256: `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`.

Критику должен быть передан **фактический** hash `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`, который однозначно идентифицирует документ, который получит критик.

### 2.3 Важные примечания

- Preregination **не изменена** и не объявляется окончательно frozen.
- Статус DRAFT / NOT APPROVED подтверждён в §0 документа ("Статус: DRAFT / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED").
- SHA-256 этой preregistration должна быть зафиксирована до любого confirmatory расчёта (§14 preregistration), но на момент создания handoff это ещё не сделано.

---

## 3. Подготовка независимой проверки в два этапа

### 3.1 Stage 1 — Methodological Review

Критик проверяет следующие элементы:

1. **Исходная цель AC-11** — завершение исходной AC-11 (CI coverage confirmatory validation) без изменения исходных критериев задним числом (Path A).
2. **Применение owner decision D3** — Reading B: AC-N12 и AC-P10 задокументированы как статистические блокеры; CI coverage не вычисляется; COMPLETED не означает безусловный PASS.
3. **Полнота и арифметика матрицы** — 608 cells (304 Series A + 304 Series B); классификация каждой ячейки; контрольная сумма.
4. **AC-N12 и AC-P10 exclusions** — все методы SIZE_INVALID или METHOD_INAPPLICABLE; покрытие не вычисляется.
5. **Subsampling classification** — документированный блокер D5; не входит в обязательный перечень §16 element 1.
6. **Статистические критерии** — MC CI полосы при n_rep=10 000; Type I error gate [0.0457, 0.0543]; coverage estimand covered/total.
7. **Execution/statistical/administrative completion** — разделение трёх статусов завершения (§16 новой preregistration).
8. **PW-HAC development evidence** — existencia артефактов (all_12_dgps_n300.json, run_prewhitened_hac_correct.py), но НЕ confirmatory acceptance; не входит в 12-методный confirmatory набор.
9. **Seed-generation protocol** — confirm_A=555774268 (NEW, fresh), confirm_B=2026112704 (RESERVED, UNUSED); 2026112703 CONSUMED; процедура получения fresh семян через OS cryptographic randomness.

**Этап может проводиться, пока Research Status остаётся PAUSED.** Ограничения исполнения (can_run_confirmatory = NOT ALLOW) не блокируют документальную методологическую оценку.

### 3.2 Stage 2 — Technical Release Review

После методологического заключения critic проверяет:

1. **Runner/Gate** — fail-closed ALLOW path; DEFECT-019 исправлен; положительный ALLOW path demonstrable только в test fixture.
2. **RC1/RC2/RC4 alignment** — три разные версии кода претендуют на canonicity; несовпадение версий кода, preregistration, Gate memo, source manifest, SHA-256.
3. **Source manifest** — `code\SHA256_MANIFEST.json` (hash `28913cf6…`); 8 executable modules покрыты; top-level `AC11_SOURCE_MANIFEST_SHA256.json` должен быть консистентен.
4. **Integration tests** — `test_gate_enforcement.py` (17/17 PASS), `test_experiment_gate.py` (7/7 PASS), `test_seed_routing.py`, `test_provenance.py`, `test_hac_invalid_ci.py`.
5. **Positive ALLOW path** — код исправен, но governance флаги блокируют проход; не demonstrable сейчас.
6. **Reproducibility** — serial vs parallel эквивалентность (rtol=1e-12, atol=1e-15); clean-room независимое воспроизведение.
7. **External timestamp** — отсутствует (только локальный `AC11_TIMESTAMP_PROOF.md`); требуется перед confirmatory execution, а не перед Stage 1.
8. **Release bundle integrity** — согласованный release bundle НЕ существует; несовпадения M1–M7 не устранены.

**Stage 1 не выдаётся за техническое одобрение всей системы.**

---

## 4. Классификация готовности

| Критерий | Статус | Комментарий |
|----------|--------|-------------|
| READY FOR METHODOLOGICAL REVIEW | **НЕТ (PARTIALLY)** | Документpreregistration составлен, но арифметика матрицы содержит неразрешённые противоречия; точные A, B, C не установлены; SHA-256 не совпадает с ожидаемым. Критику требуется уточнённая computation matrix. |
| READY FOR TECHNICAL RELEASE REVIEW | **НЕТ** | Требуется предварительное завершение Stage 1; release bundle не согласован; код/preregistration не выровнены (RC1/RC2/RC4). |
| READY FOR EXECUTION | **НЕТ (BLOCKED)** | Research Status = PAUSED; `can_run_confirmatory = NOT ALLOW`; critic signoff = PENDING / NOT APPROVED; external timestamp отсутствует; SHA-256 preregistration не фиксировано; fresh семена не сгенерированы. |

**Не требуется critic signoff до начала Stage 1.**

**Не требуется external timestamp до начала review** (он необходим только до confirmatory execution).

Research Status PAUSED и `can_run_confirmatory = NOT ALLOW` блокируют execution, но не должны автоматически запрещать документальную методологическую оценку.

**Проект не объявляется READY для следующего этапа**, так как обязательные доказательства этого этапа отсутствуют (точная матрица, critic signoff, external timestamp, выравнивание версий).

---

## 5. Содержание handoff-документа

### 5.1 Точный SHA-256 рассматриваемой preregistration

Файл: `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md`  
SHA-256: `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`  
Размер: 60 353 байта  
Статус: DRAFT / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED

### 5.2 Owner decision D3 и его scope

**Первичный документ:** `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`, Entry D3 (также дубликат в `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`)  
**Мемо владельца:** `AC11_OWNER_DECISION_MEMO.md` (Decision D3', 2026-11-29, Reading B unchanged)  
**SHA-256 Owner Decisions Log:** `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595`  
**SHA-256 Owner Decision Memo:** `2453965797064611A81B2414485AE40990E2A30C8A24E39D9A2A1E500A3588A8`  
**SHA-256 v1.4.0-AC11 (содержит §4 с D3):** `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`

**Точная формулировка D3 (Reading B):**
> "Confirm whether AC-N12 (and AC-P10, which maps to AC-N12) is (Reading A) a required size-valid DGP for which CI coverage must be computed and must pass, or (Reading B) a documented statistical blocker for which no coverage is computed and AC-11 may complete with the blocker documented."
> **Option taken: Reading B.**

**Scope D3 (что охватывает):**
| Объект | Охвачено D3? | Основание |
|--------|-------------|-----------|
| AC-N12 CI coverage (все методы) | **ДА** | Entry D3: "AC-N12 ... documented statistical blocker ... no CI coverage is computed"; v1.4.0-AC11 §4 |
| AC-P10 CI coverage (все методы) | **ДА** | Entry D3: "AC-P10, which maps to AC-N12"; v1.4.0-AC11 §4; AC-P10 структурно идентичен AC-N12 |
| Subsamping family | **НЕТ** | Entry D3 §1.3: "D3 НЕ охватывает subsampling family — отдельное решение D5" |
| HAC, bootstrap, wild-bootstrap на других DGPs | **НЕТ** | D3 не исключает; подлежат обязательному вычислению per §16 |

D3 применяется **только** к AC-N12 и AC-P10. Исключение не распространяется на другие DGP, методы или части матрицы без отдельного owner решения.

**D-5 capability matrix и AC-11 D3 остаются разными решениями.** D-5 относится к применимости методов к структурам DGP для детекции/Type I error (Validation A/B). D3 относится к CI coverage (§12). Смешивание D3 с D-5 недопустимо.

### 5.3 Итоговая computation matrix с контрольной суммой

Подробно в разделе 1 настоящего документа. Контрольная сумма:

```
M_total + 6 + 2×C + 2×(8+B) = 608 (per preregistration draft)
```

где M_total = 2×(54+A). Эта формула содержит внутреннее противоречие (см. §1.5). Точные значения A, B, C: **NOT VERIFIED**.

### 5.4 Список методологических вопросов критику

1. **Уточнить точные значения A, B, C, D.** Computation matrix не детализирует применимость методов к положительным DGPs. Требуется детальный перечень положительных DGPs × методов × эффектов.
2. **Разрешить противоречие 8 vs 9 subsamping блокеров отрицательных DGPs.** Computation matrix §2.1 включает AC-N10 в применимые DGPs для subsampling (9 DGPs), preregistration draft перечисляет 8 (исключая N10).
3. **Разрешить противоречие контрольной суммы.** A+B+C=239 (из формулы M_total + 6 + 2×C + 2×(8+B) = 608) vs A+B+C+D=238 (из таблицы A.2). Разница 1 ячейку/серию.
4. **Подтвердить, все ли 608 исходных ячеек присутствуют.** При текущих числах получается 303 ячейки/серию вместо 304.
5. **Подтвердить, что AC-N10 не попадает под D3 исключение.** AC-N10 не является AC-N12 или AC-P10; его статус в subsamping家族 требует уточнения.
6. **Проверить, что PW-HAC evidence не подменяет confirmatory CI coverage.** PW-HAC — development evidence (n_rep=5,000, dev seed), не confirmatory accepted.
7. **Проверить, что 26 исторических некредитуемых вычислений не уменьшают confirmatory объём.** Все 608 cells вычисляются заново с b=6 и fresh семенами.
8. **Проверить отсутствие двойного счёта между категориями.** Каждая ячейка должна иметь ровно одну классификацию.

### 5.5 Список первичных документов и их хешей

| # | Документ | Путь | SHA-256 | Статус |
|---|----------|------|---------|--------|
| 1 | Новая preregistration Path A | `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md` | `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` | DRAFT / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED |
| 2 | Release candidate manifest | `D:\ft_userdata\AC11_PATH_A_RELEASE_CANDIDATE_MANIFEST.md` | не вычислен | DRAFT (не согласованный bundle) |
| 3 | Итоговый отчёт о подготовке | `D:\ft_userdata\AC11_PATH_A_PREPARATION_REPORT.md` | не вычислен | Финальный отчёт задачи |
| 4 | Computation matrix | `D:\ft_userdata\AC11_COMPUTATION_MATRIX.md` | `716A7E13F9AF587B52F4C1BD9E044924BFCE2C304F53D7AE64F8B4EB52B474E4` | Текущий документ |
| 5 | Базовая preregistration v1.4.0-AC11 | `...\AC11_PREREGISTRATION_V1_4_0_AC11.md` | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | FROZEN / NOT CRITIC-APPROVED |
| 6 | Owner Decisions Log (D1–D9) | `...\AC11_OWNER_DECISIONS_LOG.md` | `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` | DECISIONS RECORDED |
| 7 | Owner Decision Memo (D1'–D9') | `...\AC11_OWNER_DECISION_MEMO.md` | `2453965797064611A81B2414485AE40990E2A30C8A24E39D9A2A1E500A3588A8` | DRAFT memo |
| 8 | Дефектный реестр | `...\AC11_DEFECT_LEDGER.md` | `5CC682DD626848E4247DD2224DA61EDD7D63EBF9CFAB1BB13E76F02B3CBE2097` | v1.4.1-RC1 |
| 9 | Политика множественного тестирования | `...\AC11_MULTIPLE_TESTING_POLICY.md` | не вычислен | v1.4.1-RC3 |
| 10 | Реестр отсутствующих доказательств | `...\MISSING_EVIDENCE.md` | `3CE4A8DA61918858822AA3C1A73221A3AD568A9349BC317F506E08214B624637` | Отсутствующие артефакты |
| 11 | README бандла критика | `...\README.md` | `E0863364DEF848072CD174B7BE00ACA638EBBF67E7B3F994FEDC1F20083D80CC` | Бандл существует, внутренний ревью |
| 12 | PW-HAC результаты | `research_staging\AC11_ADVANCED_RESEARCH\results\all_12_dgps_n300.json` | `0A10486255223EB6C714E4CDD6ED653E57D1157B2F3B2F388ADA7191AE8958D5` | Исторически зарегистрировано |
| 13 | PW-HAC код | `research_staging\AC11_ADVANCED_RESEARCH\code\run_prewhitened_hac_correct.py` | `AE72E7E348CFD7A2C8D7904966C7C759739B0A728C7C55ED3C062F3199333C0A` | Исследовательский код |
| 14 | Canonical код RC2 (ZIP) | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\` | `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c` | D1 — canonical |
| 15 | Код манифест RC2 | `...\code\SHA256_MANIFEST.json` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | D1 — canonical |

### 5.6 PW-HAC development evidence

| Артефакт | Путь | SHA-256 | Классификация | Confirmatory accepted? |
|----------|------|---------|---------------|----------------------|
| PW-HAC результаты, все 12 DGPs, n=300 | `research_staging\AC11_ADVANCED_RESEARCH\results\all_12_dgps_n300.json` | `0A10486255223EB6C714E4CDD6ED653E57D1157B2F3B2F388ADA7191AE8958D5` | Development evidence = YES | **NO** |
| PW-HAC код (исправленная версия) | `research_staging\AC11_ADVANCED_RESEARCH\code\run_prewhitened_hac_correct.py` | `AE72E7E348CFD7A2C8D7904966C7C759739B0A728C7C55ED3C062F3199333C0A` | Исследовательский код | **NO** |
| PW-HAC root cause и кандидаты | `PHASE15_AC_N12_RESOLUTION\docs\ACN12_STATISTICAL_ROOT_CAUSE_AND_CANDIDATES.md` | — | Исследовательский документ | **NO** |

**Ключевые выводы по PW-HAC:**
- PW-HAC на AC-N12 (n=300): pw_hac_l2 0.903/0.953/0.9896 (все pass при n_rep=5,000), pw_hac_l4 0.901/0.9512/0.9886 (все pass), pw_hac_l8 0.8974/0.947/0.9846 (99% FAIL).
- PW-HAC — **development evidence only**. Не часть 12-методного confirmatory набора v1.4.0-AC11 §6. Не имеет critic signoff. Не при n_rep=10,000. Не с fresh confirmatory семенами.
- **PW-HAC не заменяет исходную CI coverage validation** (§12).

### 5.7 Открытые технические проблемы

| # | Проблема | Статус | Требует действия до ревью? |
|---|----------|--------|---------------------------|
| T1 | Точные значения A, B, C, D не установлены | OPEN | **Да** — требуется уточнённая computation matrix |
| T2 | Противоречие 8 vs 9 subsamping блокеров отрицательных DGPs | OPEN | **Да** — критику необходимо уточнение |
| T3 | Противоречие контрольной суммы матрицы (A+B+C=239 vs A+B+C+D=238) | OPEN | **Да** — требуется исправление preregistration |
| T4 | SHA-256 preregistration не фиксировано | OPEN | **Да** — требуется до confirmatory (не до Stage 1) |
| T5 | External trusted timestamp (M-01) отсутствует | OPEN | **Да** — требуется до confirmatory execution |
| T6 | Критик signoff = PENDING / NOT APPROVED | OPEN | **Да** — требуется до confirmatory execution |
| T7 | Research Status = PAUSED; `can_run_confirmatory = NOT ALLOW` | OPEN | **Да** — требуется действие владельца/governance |
| T8 | Несовпадение версий кода RC1/RC2/RC4 (M1) | OPEN | **Да** — требуется выравнивание перед релизом |
| T9 | Код pin'ет v1.4.0-AC11, новая версия VERSION PENDING (M2) | OPEN | **Да** — требуется re-pinning |
| T10 | Точный перечень положительных DGPs × методов не фиксирован (M7) | OPEN | **Да** — требуется уточнение из computation matrix |
| T11 | DEFECT-023 / S-01 — false acceptance, MC-полоса, equivalence margin | OPEN | **Да** — открытый вопрос для критика |

### 5.8 Границы review

**Входит в ревью критику:**
- Первичные документы preregistration, computation matrix, Owner Decisions Log, Owner Decision Memo.
- Арифметика матрицы и классификация всех 608 cells.
- Применение D3 (AC-N12/AC-P10) и D5 (subsamping).
- Статистические критерии (§9, §10, §16 новой preregistration).
- PW-HAC development evidence (как отдельная категория, не confirmatory).
- Seed-generation protocol (§11 новой preregistration).
- Границы D3 (что входит, что не входит).

**Не входит в ревью критику (без отдельного owner решения):**
- Изменение preregistration или кода.
- Генерация fresh confirmatory семян.
- Вычисление CI coverage, Monte Carlo, bootstrap.
- Изменение acceptance criteria, effect sizes, DGP, семян или порогов.
- Принятие решения о READY FOR EXECUTION.
- Выдача critic signoff (создаётся критиком независимо).

### 5.9 Запрещённые действия

Критику и любому лицу, работающему с этим handoff, **запрещено**:
- Любые новые эксперименты и расчёты.
- Monte Carlo, bootstrap, CI вычисления.
- Генерация семян.
- Изменение preregistration.
- Изменение кода, Gate, Registry, Ledger.
- Изменение STOP, Research Status, HoldoutGuard или protected holdout.
- Production changes.
- Изменение authorization.
- Commit/push/publish.
- Подмена числа matrix cells числом execution jobs (разные единицы).
- Использование D-5 как основания для исключения subsampling, если первичный текст D-5 не разрешает именно это.
- Подмена D-5 capability matrix и AC-11 D3 как одного решения.
- Объявление preregistration окончательно frozen.
- Объявление проекта READY FOR EXECUTION без выполнения всех precondition.

### 5.10 Критерии положительного и отрицательного заключения

**Положительное заключение (APPROVED) требует:**
1. Подтверждение Reading B (D3) как корректного применения к AC-N12 и AC-P10 только.
2. Подтверждение, что все 608 ячеек матрицы имеют ровно одну классификацию.
3. Подтверждение, что сумма взаимоисключающих категорий = 608 (с разрешёнными уточнениями A, B, C, D).
4. Подтверждение, что 26 исторических некредитуемых вычислений не уменьшают confirmatory объём.
5. Подтверждение, что PW-HAC — development evidence, не confirmatory acceptance.
6. Подтверждение, что seed-generation protocol соответствует §11 новой preregistration.
7. Подтверждение, что не требуется пост-хок релаксация критериев.

**Отрицательное заключение (NOT APPROVED / REFUTED) может быть выдано при:**
1. Обнаружении двойного счёта ячеек матрицы.
2. Подтверждении пересечения AC-N12 и AC-P10 exclusions.
3. Обнаружении, что D3 применён не только к AC-N12/AC-P10 (например, к subsampling).
4. Подтверждении, что 26 исторических вычислений некредитуемо и уменьшают confirmatory объём.
5. Обнаружении post-hoc релаксации критериев после просмотра результатов.
6. Обнаружении, что PW-HAC подменяет confirmatory CI coverage validation.
7. Невозможности установить точные значения A, B, C из доступных документов (в этом случае critic может вынести NOT VERIFIED с требованием уточнённой computation matrix).

---

## 6. Ограничения

- **Read-only** в отношении существующих документов и проекта. Никаких изменений не вносилось.
- Разрешено создать только `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_HANDOFF.md`.
- Запрещены: любые новые эксперименты и расчёты; Monte Carlo, bootstrap, CI; генерация seeds; изменение preregistration; изменение кода, Gate, Registry, Ledger; изменение STOP, Research Status, HoldoutGuard или protected holdout; production changes; изменение authorization; commit/push.
- После создания handoff останавливаюсь. Дополнительные аудиты и документы не создаются.

---

## 7. Целевое состояние

**Цель — передать независимому критику конкретную, идентифицированную версию preregistration с арифметически доказанной матрицей.**

Переданная версия:
- Файл: `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md`
- SHA-256: `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`
- Статус: DRAFT / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED

**Критику следует проверить первичные материалы**, а не принимать утверждения OpenCode без проверки. Точные численные значения A, B, C не могут быть установлены из доступных документов и требуют уточнённой computation matrix.

---

*Конец handoff-документа. Дополнительные аудиты и документы не создаются.*