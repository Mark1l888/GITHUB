# AC11 — ПРОБЕЛЫ В ПОКРЫТИИ DGP (DGP COVERAGE GAPS)

**Проект:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Версия preregistration:** v1.1.0-FIXED (не изменяется)  
**Дата:** 27.11.2026  
**Статус:** Документ анализа пробелов; не является confirmatory расчётом  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED

---

## 0. Назначение

Установить, какие комбинации DGP × метод × уровень доверия имеют доказательства CI coverage, а какие отсутствуют. Разделение на категории: PASS / FAIL / NOT TESTED / METHOD INAPPLICABLE / INSUFFICIENT EVIDENCE. Не делать вывод о непригодности метода на основании одного DGP.

---

## 1. Определение категорий

| Категория | Значение |
|-----------|----------|
| **PASS** | Empirical coverage внутри MC CI номинала на всех требуемых уровнях (документировано) |
| **FAIL** | Empirical coverage вне MC CI номинала на каком-то требуемом уровне (документировано) |
| **NOT TESTED** | CI coverage никогда не вычислялось для этого метода на этом DGP |
| **METHOD INAPPLICABLE** | Метод не применим к структуре DGP (per preregistration §3) |
| **INSUFFICIENT EVIDENCE** | Есть частичные данные (1-2 DGP), недостаточно для обобщения на всю структуру |

---

## 2. Массив комбинаций, требующихся §12

§12 требует CI coverage для:
- **Методы:** HAC + bootstrap + wild-bootstrap + subsampling (см. AC11_REQUIREMENT_RECONCILIATION.md §1.2)
- **DGPs:** Size-valid (calibrated) DGPs с konstant β₁
- **Уровни:** 90%, 95%, 99%
- **Валидации:** Обе Validation_A и Validation_B
- **Исключение:** AC-P9 (regime-switching) — descriptive only

### 2.1 Методы, подлежащие CI coverage, и их применимость (per §3 preregistration)

| Метод | Применимые DGPs (null) | Неприменимые DGPs |
|-------|------------------------|-------------------|
| hac_fixed_lag | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9 | AC-N2, AC-N3, AC-N6, AC-N7, AC-N10, AC-N11, AC-N12 |
| hac_andrews | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9 | AC-N2, AC-N3, AC-N6, AC-N7, AC-N10, AC-N11, AC-N12 |
| hac_prewhiten | AC-N2, AC-N3, AC-N6, AC-N7, AC-N10, AC-N11, AC-N12 | — |
| block_bootstrap | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9, AC-N10 | AC-N2, AC-N3, AC-N6, AC-N7, AC-N11, AC-N12 |
| stationary_bootstrap | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9, AC-N10 | AC-N2, AC-N3, AC-N6, AC-N7, AC-N11, AC-N12 |
| wild_bootstrap_rademacher | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9 | AC-N2, AC-N3, AC-N6, AC-N7, AC-N10, AC-N11, AC-N12 |
| wild_bootstrap_mammen | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9 | AC-N2, AC-N3, AC-N6, AC-N7, AC-N10, AC-N11, AC-N12 |
| dependent_wild_bootstrap_rademacher | Все 12 (AC-N1…N12) | — |
| dependent_wild_bootstrap_mammen | Все 12 (AC-N1…N12) | — |
| block_wild_bootstrap_rademacher | AC-N2, AC-N3, AC-N6, AC-N7, AC-N10, AC-N11, AC-N12 | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9 |
| block_wild_bootstrap_mammen | AC-N2, AC-N3, AC-N6, AC-N7, AC-N10, AC-N11, AC-N12 | AC-N1, AC-N4, AC-N5, AC-N8, AC-N9 |
| subsampling_regression | Все 12 (AC-N1…N12) | — |

**Итого применимых комбинаций (null DGPs):** ~102 method×DGP пары × 3 уровня = ~306 покрытий на валидацию × 2 валидации = ~612 расчётов.

**Положительные控制ы:** те же методы на тех же структурах, где null DGP size-valid, β₁∈{0.10, 0.20, 0.40}, AC-P9 제외.

---

## 3. Существующие доказательства (сверка с оригинальными результатами)

### 3.1 HAC fixed-lag — вычислено на всех 42 DGPs

| DGP | Структура | 90% | 95% | 99% | Итог | Источник |
|-----|-----------|-----|-----|-----|------|----------|
| AC-N1 | IID | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8899/0.9424/0.9876 |
| AC-N2 | Serial dep | PASS | FAIL | FAIL | FAIL | validation_A: 0.8952/0.9426/0.9855 |
| AC-N3 | Persistent x | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8801/0.9350/0.9855 |
| AC-N4 | Hetero time | PASS | PASS | PASS | PASS | validation_A: 0.8947/0.9462/0.9885 |
| AC-N5 | X-linked hetero | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8874/0.9385/0.9865 |
| AC-N6 | Serial + hetero | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8917/0.9383/0.9842 |
| AC-N7 | Near-unit-root | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8791/0.9358/0.9837 |
| AC-N8 | Heavy tails | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8911/0.9442/0.9869 |
| AC-N9 | Structural break | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8908/0.9423/0.9865 |
| AC-N10 | Overlapping | FAIL | PASS | FAIL | FAIL | validation_A: 0.8909/0.9459/0.9878 |
| AC-N11 | Dep hypotheses | PASS | PASS | PASS | PASS | validation_A: 0.8995/0.9472/0.9892 |
| AC-N12 | Combined | FAIL | FAIL | FAIL | FAIL | validation_A: 0.8735/0.9297/0.9784 |

**Итог HAC fixed-lag (validation_A):** 2 PASS (AC-N4, AC-N11), 10 FAIL из 12 null DGPs. AC-P9 (descriptive): FAIL. Подобная картина в validation_B.

### 3.2 Bootstrap / wild-bootstrap / subsampling — НЕ вычислено в оригинале

| Метод | DGPs с evidence | Статус | Комментарий |
|-------|----------------|--------|-------------|
| block_bootstrap | 0 | NOT TESTED | Никогда не вычислялось в per-DGP файлах |
| stationary_bootstrap | 0 | NOT TESTED | Никогда не вычислялось |
| wild_bootstrap_rademacher | 0 | NOT TESTED | Никогда не вычислялось |
| wild_bootstrap_mammen | 0 | NOT TESTED | Никогда не вычислялось |
| dependent_wild_bootstrap_rademacher | 0 | NOT TESTED | Никогда не вычислялось |
| dependent_wild_bootstrap_mammen | 0 | NOT TESTED | Никогда не вычислялось |
| block_wild_bootstrap_rademacher | 0 | NOT TESTED | Никогда не вычислялось |
| block_wild_bootstrap_mammen | 0 | NOT TESTED | Никогда не вычислялось |
| subsampling_regression | 0 | NOT TESTED | Никогда не вычислялось |

### 3.3 Staging focused-тесты (AC11_CI_COVERAGE_STAGING — детерминированный пересчёт)

| Метод | DGP | β₁ | 90% | 95% | 99% | Категория | Комментарий |
|-------|-----|-----|-----|-----|-----|-----------|-------------|
| block_bootstrap percentile | AC-N1 | 0.0 | PASS | PASS | PASS | PASS | 1 DGP только |
| wild_bootstrap_rademacher percentile | AC-N1 | 0.0 | FAIL | FAIL | FAIL | FAIL | 1 DGP — подпокрытие |
| dependent_wild_bootstrap_rademacher percentile | AC-N1 | 0.0 | FAIL | FAIL | FAIL | FAIL | 1 DGP — подпокрытие |
| dependent_wild_bootstrap_rademacher percentile | AC-N6 | 0.0 | FAIL | FAIL | FAIL | FAIL | 1 DGP — подпокрытие |
| subsampling percentile (studentized, block_len=11) | AC-N1 | 0.0 | FAIL | FAIL | FAIL | FAIL | 100% over-conservative |
| subsampling percentile (studentized, block_len=11) | AC-N12 | 0.0 | FAIL | FAIL | FAIL | FAIL | 100% over-conservative |
| subsampling percentile (studentized, block_len=11) | AC-P10 | 0.2 | FAIL | FAIL | FAIL | FAIL | 100% over-conservative |
| hac_fixed_lag analytical | AC-N1 | 0.0 | FAIL | FAIL | PASS | PARTIAL | Верификация 20261125 seed |
| hac_fixed_lag analytical | AC-N12 | 0.0 | FAIL | FAIL | FAIL | FAIL | Верификация 20261125 seed |

---

## 4. Объём пробелов (gap analysis)

### 4.1 По методам (null DGPs, применимые комбинации)

| Метод | Применимых null DGPs | Протестировано (оригинал) | Протестировано (staging) | Пробел (not tested) |
|-------|----------------------|---------------------------|--------------------------|---------------------|
| hac_fixed_lag | 5 | 5 | 5 | 0 (но 10/12 FAIL) |
| hac_andrews | 5 | 0 | 0 | 5 |
| hac_prewhiten | 7 | 0 | 0 | 7 |
| block_bootstrap | 6 | 0 | 1 | 5 |
| stationary_bootstrap | 6 | 0 | 0 | 6 |
| wild_bootstrap_rademacher | 5 | 0 | 1 | 4 |
| wild_bootstrap_mammen | 5 | 0 | 0 | 5 |
| dependent_wild_bootstrap_rademacher | 12 | 0 | 2 | 10 |
| dependent_wild_bootstrap_mammen | 12 | 0 | 0 | 12 |
| block_wild_bootstrap_rademacher | 7 | 0 | 0 | 7 |
| block_wild_bootstrap_mammen | 7 | 0 | 0 | 7 |
| subsampling_regression | 12 | 0 | 3 | 9 |

**Итого пробел (null, оригинал):** 102 применимых комбинации, протестировано 5 (только HAC) = **97 не протестировано**

**Итого пробел (null, включая staging):** 102 применимых, протестировано ~13 = **89 не протестировано**

### 4.2 По структурам DGP (какая структура не покрыта вообще)

| DGP | Структура | Методы с хоть каким evidence | Методы без evidence |
|-----|-----------|------------------------------|---------------------|
| AC-N1 | IID | hac_fixed_lag, block_bootstrap, wild_bootstrap_rademacher, dependent_wild_bootstrap_rademacher, subsampling | stationary_bootstrap, wild_bootstrap_mammen, dependent_wild_bootstrap_mammen |
| AC-N2 | Serial dep | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N3 | Persistent x | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N4 | Hetero time | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N5 | X-linked hetero | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N6 | Serial + hetero | hac_fixed_lag, dependent_wild_bootstrap_rademacher | Все остальные bootstrap/wild/subsampling |
| AC-N7 | Near-unit-root | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N8 | Heavy tails | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N9 | Structural break | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N10 | Overlapping | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N11 | Dep hypotheses | hac_fixed_lag | Все bootstrap/wild/subsampling |
| AC-N12 | Combined | hac_fixed_lag, subsampling | Все остальные bootstrap/wild |

**Ключевой вывод:** Для 10 из 12 null DGPs (все кроме AC-N1 и AC-N6), bootstrap/wild-bootstrap/subsampling методы имеют НОЛЬ evidence. Даже на AC-N1 и AC-N6 evidence ограничен 1-2 DGP.

### 4.3 Положительные控制ы (positive controls)

Все 9 положительных DGPs × 3 эффекта × применимые методы × 3 уровня — **NIKAKИ не протестированы** в оригинале. В staging протестирован только AC-P10 × subsampling (FAIL over-conservative).

---

## 5. Почему нельзя делать вывод о непригодности метода на одном DGP

1. **AC-N1 — только одна структура (IID).** Wild bootstrap подпокрытие на AC-N1 не доказывает подпокрытие на AC-N4 (hetero time) или AC-N8 (heavy tails).
2. **Разные DGP имеют разные свойства ошибок.** Метод может работать на IID и не работать на serial dependence, и наоборот.
3. **§12 требует покрытия на size-valid DGPs.** Нельзя экстраполировать с 1 DGP на все 12.
4. **Статус INSUFFICIENT EVIDENCE** присвоен всем комбинациям, где протестировано менее 3 DGPs одной структуры.

---

## 6. Минимальный набор новых вычислений для закрытия пробелов

Для полного выполнения §12 необходимо вычислить CI coverage для:

| Приоритет | Метод | Структуры DGPs | Количество DGPs | Уровни | Примечание |
|-----------|-------|----------------|-----------------|--------|------------|
| Высокий | Заменяемая percentile procédure → studentized/bootstrap-t | Все 12 null (где применимо) | ~12 | 90/95/99 | Первичная цель addendum |
| Средний | HAC (hac_fixed_lag и альтернативы) | 5 DGPs где применим | 5 | 90/95/99 | Уже вычислено, но FAIL — требует новой процедуры |
| Средний | Subsampling с обоснованным block length | Все 12 null | 12 | 90/95/99 | block_len фиксируется в addendum ДО расчёта |
| Низкий | Положительные控制ы | 9 DGPs × 3 эффекта | 27 | 90/95/99 | После null DGPs |

**Не требуется:** Повторять все 84 ячейки Validation A/B. Требуется только CI coverage (не power, не type I error, не multiple testing).

---

## 7. Итоговая матрица пробелов (сжатая)

| Категория | Количество комбинаций (null × метод × уровень) | Комментарий |
|-----------|------------------------------------------------|-------------|
| PASS | ~6 (HAC: AC-N4, AC-N11 на всех 3 уровнях; + block_bs AC-N1 staging) | Минимально |
| FAIL | ~54 (HAC на большинстве DGPs; + wild bootstrap на AC-N1, AC-N6; + subsampling) | Документировано |
| NOT TESTED | ~250+ (все bootstrap/wild/subsampling на большинстве DGPs) | Основной пробел |
| METHOD INAPPLICABLE | ~40 (per §3 применимость) | Не требует расчёта |
| INSUFFICIENT EVIDENCE | ~13 (staging focused-тесты на 1-2 DGP) | Недостаточно для вывода |

---

## 8. Связь с addendum

Новый preregistration addendum должен:
1. Зафиксировать методы CI и процедуры для каждой структуры DGP (согласно матрице §2 этого документа)
2. Зафиксировать seeds для development / calibration / confirmatory отдельно
3. Определить минимальный набор confirmatory DGPs (покрывающий все структуры)
4. Зафиксировать block length для subsampling ДО вычислений
5. Разделить development (исследование процедур), calibration (настройка параметров) и confirmatory (финальное принятие)

---

*End of document. Исторические результаты не изменены. Никакой метод не объявлен непригодным на основе одного DGP.*
