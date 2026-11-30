# AC11 — ТРЕБОВАНИЕ §12/§13: РЕКОНСТРУКЦИЯ (REQUIREMENT RECONCILIATION)

**Проект:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Версия preregistration:** v1.1.0-FIXED (не изменяется)  
**Дата:** 27.11.2026  
**Статус:** Документ подготовки; не является confirmatory расчётом  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED

---

## 0. Назначение

Точное установление первоначальных требований §12 и §13 preregistration v1.1.0-FIXED к AC-11 (CI coverage) и сверка их с существующими результатами Validation A/B. Никакие требования не расширяются и не сужаются без документированного основания. Исторические результаты и preregistration v1.1.0-FIXED не изменяются.

---

## 1. Точный текст §12 — критерии CI coverage (preregistration v1.1.0-FIXED, §2, элемент 12)

> "CI coverage criteria: Empirical CI coverage within MC CI of nominal (90/95/99) on size-valid (calibrated) DGPs with constant β₁. **Computed for HAC AND bootstrap/wild-bootstrap/subsampling.** Reported per DGP × method × conf level. Regime-switching DGPs (AC-P9) reported descriptively only; coverage acceptance not gated on them. Both Validation_A and Validation_B compute coverage."

### 1.1 Элементы требования §12

| Элемент | Требование §12 | Источник |
|---------|---------------|----------|
| Методы | HAC **AND** bootstrap / wild-bootstrap / subsampling | §12, элемент 12 |
| Estimand | CI coverage = P(CI содержит истинный β₁) против актуального истинного β₁ DGP | §2 элемент 4, §12 |
| DGPs | Size-valid (calibrated) DGPs с konstant β₁ | §12 |
| Confidence levels | 90%, 95%, 99% | §12, §2 элемент 29 (ci_levels) |
| Acceptance rule | Empirical coverage внутри MC CI номинала | §12 |
| MC CI (n_rep=10,000) | 90%: [0.8941, 0.9059]; 95%: [0.9457, 0.9543]; 99%: [0.9880, 0.9920] | §2 элемент 8, §12 |
| Исключения | AC-P9 (regime-switching): descriptive only, coverage acceptance не gated | §12 |
| Валидации | Обе Validation_A и Validation_B вычисляют coverage | §12 |
| Report format | Per DGP × method × conf level | §12, §5 |

### 1.2 Семейства методов, обязанные иметь CI coverage

Согласно §12 ("HAC AND bootstrap/wild-bootstrap/subsampling") и §3 preregistration (таблица применимости):

| Семейство | Методы (из §3 preregistration) | Применимые DGP struktury | Неприменимые |
|-----------|-------------------------------|-------------------------|--------------|
| HAC | hac_fixed_lag (lag=4) | IID, heteroskedastic-only | Serial dependence, persistent predictor, combined |
| HAC | hac_andrews (Andrews bandwidth) | IID | Serial dependence, overlapping MA |
| HAC | hac_prewhiten (AR pre-whitening) | Serial dependence | — |
| Bootstrap | block_bootstrap (n_boot=2000, block_len=11) | IID, heteroskedastic-only (per D-5 applicability) | Serial + heteroskedasticity |
| Bootstrap | stationary_bootstrap (n_boot=2000, p=1/11) | IID, heteroskedastic-only (per D-5 applicability) | Serial + heteroskedasticity |
| Wild bootstrap | wild_bootstrap_rademacher (n_boot=2000) | IID, heteroskedastic-only, heavy tails | Serial dependence, persistent predictor, combined |
| Wild bootstrap | wild_bootstrap_mammen (n_boot=2000) | IID, heteroskedastic-only, heavy tails | Serial dependence, persistent predictor, combined |
| Dependent wild bootstrap | dependent_wild_bootstrap_rademacher (n_boot=2000) | Все 12 структур | — |
| Dependent wild bootstrap | dependent_wild_bootstrap_mammen (n_boot=2000) | Все 12 структур | — |
| Block wild bootstrap | block_wild_bootstrap_rademacher (n_boot=2000, block_len=11) | Serial + heteroskedasticity | IID-only, heteroskedastic-only |
| Block wild bootstrap | block_wild_bootstrap_mammen (n_boot=2000, block_len=11) | Serial + heteroskedasticity | IID-only, heteroskedastic-only |
| Subsampling | subsampling_regression (block_len=11, studentized) | Все 12 структур | — |

**hac_fixedb_kv:** ЯВЛЯЕТСЯ NOT PERMITTED (§3: KV при n=500 применён к n=300, size-invalid везде). Не входит в обязательное покрытие.

---

## 2. Точный текст §13 — multiple-testing policy (preregistration v1.1.0-FIXED, §2, элемент 13)

> "Multiple-testing policy: Holm-Bonferroni (FWER, arbitrary dependence) for confirmatory primary family. Nominal α=0.05. Family: DGPs per method × effect size; family size = number of DGPs per effect size. BH (independence/PRDS) and BY (arbitrary dependence) computed and reported alongside raw. Adjusted non-rejections NOT treated as REJECTED/REFUTED. Applied only after size-validity gating (AC-1) and power gating. Adjusted-CI mapping: raw ci_upper used against preregistered MME (staging default). (D-8, OWNER_DELEGATED_TO_EXECUTOR)"

### 2.1 Связь §13 с AC-11

§13 регулирует multiple testing (p-values), а не CI coverage напрямую. Однако:
- Adjusted-CI mapping: raw ci_upper используется против preregistered MME (staging default)
- Multiple testing применяется ТОЛЬКО после size-validity gating (AC-1) и power gating
- CI coverage §12 — независимое требование от multiple testing §13

---

## 3. Ограничения на повторные вычисления (preregistration §4, §6, §13)

| Ограничение | Текст / источник | Воздействие на AC-11 remediation |
|-------------|-----------------|----------------------------------|
| Fixation rule | "After this preregistration is fixed (SHA-256 recorded), the following MUST NOT be changed before validation: DGP list…, effect sizes, sample sizes…, seeds, acceptance criteria, methods and parameters, multiple-testing policy, power target, MME values, CI coverage estimand definition" (§4) | Невозможно изменить v1.1.0-FIXED; требуется отдельный addendum |
| No re-running after seeing results | "No re-running the batch after seeing results" (§6) | Нельзя повторно запускать Validation A/B теми же seeds |
| No changing criteria after seeing results | "No changing acceptance criteria, effect sizes, DGPs, or seeds after seeing results" (§6) | Критерии §12 фиксированы; новый addendum требует Owner одобрения |
| No confirmatory research | "No confirmatory research (requires can_run_confirmatory + critic signoff APPROVED)" (§1) | Новые confirmatory вычисления требуют отдельной авторизации |
| Stop conditions | "Stop conditions: seed collision, source hash mismatch vs manifest, stop file changed, PAUSED lifted…" (§1) | STOP-файлы и PAUSED сохраняются |

---

## 4. Таблица требований: DGP × method × estimand × confidence level

MC CI при n_rep=10,000: 90%=[0.8941, 0.9059]; 95%=[0.9457, 0.9543]; 99%=[0.9880, 0.9920]

### 4.1 Negative controls (β₁ = 0, constant) — 12 DGPs

| DGP | Структура | Method | Estimand | Conf level | Требуется §12? | Статус существующих доказательств | Основание статуса |
|-----|-----------|--------|----------|------------|----------------|-----------------------------------|-------------------|
| AC-N1 | IID | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI) | dgp_AC-N1.json validation_A: 0.8899/0.9424/0.9876 |
| AC-N1 | IID | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал); PASS на AC-N1 в staging (только 1 DGP) | Запущено в AC11_CI_COVERAGE_STAGING |
| AC-N1 | IID | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал); не тестировалось в staging | — |
| AC-N1 | IID | wild_bootstrap_rademacher | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал); FAIL на AC-N1 в staging (0.8918/0.9437/0.9871) | Запущено в staging |
| AC-N1 | IID | wild_bootstrap_mammen | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал + staging) | — |
| AC-N1 | IID | dependent_wild_bootstrap_rademacher | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал); FAIL на AC-N1 в staging | Запущено в staging |
| AC-N1 | IID | dependent_wild_bootstrap_mammen | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N1 | IID | block_wild_bootstrap_rademacher | β₁ CI coverage | 90/95/99 | Метод INAPPLICABLE для IID-only | — | Prereg §3: block_wild_bootstrap не для IID-only |
| AC-N1 | IID | block_wild_bootstrap_mammen | β₁ CI coverage | 90/95/99 | Метод INAPPLICABLE для IID-only | — | Prereg §3 |
| AC-N1 | IID | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал); FAIL 100% over-conservative в staging | Запущено в staging |
| AC-N2 | Serial dep (AR) | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (0.8952/0.9426/0.9855 — 95,99 вне MC CI) | validation_A |
| AC-N2 | Serial dep (AR) | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N2 | Serial dep (AR) | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N2 | Serial dep (AR) | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | METHOD INAPPLICABLE | — | Prereg §3: wild boot не для serial dep |
| AC-N2 | Serial dep (AR) | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N2 | Serial dep (AR) | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N2 | Serial dep (AR) | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N3 | Persistent predictor | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI) | validation_A |
| AC-N3 | Persistent predictor | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N3 | Persistent predictor | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N3 | Persistent predictor | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | METHOD INAPPLICABLE | — | Prereg §3 |
| AC-N3 | Persistent predictor | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N3 | Persistent predictor | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N3 | Persistent predictor | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N4 | Hetero time | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | PASS на 90/95/99 (0.8947/0.9462/0.9885) | validation_A |
| AC-N4 | Hetero time | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N4 | Hetero time | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N4 | Hetero time | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N4 | Hetero time | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N4 | Hetero time | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N4 | Hetero time | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N5 | X-linked hetero | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI) | validation_A |
| AC-N5 | X-linked hetero | block_bootstrap | β₁ CI coverage | 90/95/99 | METHOD INAPPLICABLE | — | D-5: block_bs не для serial+hetero (x-linked hetero считается hetero-only, но bootstrap применим) |
| AC-N5 | X-linked hetero | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N5 | X-linked hetero | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N5 | X-linked hetero | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N5 | X-linked hetero | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N5 | X-linked hetero | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N6 | Serial + hetero | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI) | validation_A |
| AC-N6 | Serial + hetero | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N6 | Serial + hetero | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N6 | Serial + hetero | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | METHOD INAPPLICABLE | — | Prereg §3 |
| AC-N6 | Serial + hetero | dependent_wild_bootstrap_rademacher | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал); FAIL на AC-N6 в staging | Запущено в staging |
| AC-N6 | Serial + hetero | dependent_wild_bootstrap_mammen | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N6 | Serial + hetero | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N6 | Serial + hetero | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N7 | Near-unit-root x | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI) | validation_A |
| AC-N7 | Near-unit-root x | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N7 | Near-unit-root x | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N7 | Near-unit-root x | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | METHOD INAPPLICABLE | — | Prereg §3 |
| AC-N7 | Near-unit-root x | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N7 | Near-unit-root x | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N7 | Near-unit-root x | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N8 | Heavy tails | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI) | validation_A |
| AC-N8 | Heavy tails | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N8 | Heavy tails | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N8 | Heavy tails | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N8 | Heavy tails | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N8 | Heavy tails | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N8 | Heavy tails | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N9 | Structural break | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI) | validation_A |
| AC-N9 | Structural break | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N9 | Structural break | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N9 | Structural break | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N9 | Structural break | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N9 | Structural break | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N9 | Structural break | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N10 | Overlapping H=5 | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (90,99 вне MC CI; 95 проходит) | validation_A |
| AC-N10 | Overlapping H=5 | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N10 | Overlapping H=5 | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N10 | Overlapping H=5 | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N10 | Overlapping H=5 | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N10 | Overlapping H=5 | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N10 | Overlapping H=5 | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N11 | Dep between hypotheses | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (95,99 вне MC CI; 90 на границе) | validation_A |
| AC-N11 | Dep between hypotheses | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N11 | Dep between hypotheses | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N11 | Dep between hypotheses | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N11 | Dep between hypotheses | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N11 | Dep between hypotheses | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N11 | Dep between hypotheses | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N12 | Combined | hac_fixed_lag | β₁ CI coverage | 90/95/99 | Да | FAIL (все 3 уровня вне MC CI: 0.8735/0.9297/0.9784) | validation_A |
| AC-N12 | Combined | block_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N12 | Combined | stationary_bootstrap | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N12 | Combined | wild_bootstrap_* | β₁ CI coverage | 90/95/99 | METHOD INAPPLICABLE | — | Prereg §3 |
| AC-N12 | Combined | dependent_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N12 | Combined | block_wild_bootstrap_* | β₁ CI coverage | 90/95/99 | Да | NOT TESTED | — |
| AC-N12 | Combined | subsampling_regression | β₁ CI coverage | 90/95/99 | Да | NOT TESTED (оригинал); FAIL 100% over-conservative в staging | Запущено в staging |

### 4.2 Positive controls (konstant β₁ ≠ 0, AC-P9 제외) — 9 DGPs × 3 эффекта

| DGP | Структура | β₁ | Method | Conf level | Требуется §12? | Статус |
|-----|-----------|-----|--------|------------|----------------|--------|
| AC-P1…P8, P10 | Maps to null structure | 0.10/0.20/0.40 | Все методы из §4.1, где size-valid | 90/95/99 | Да | NOT TESTED (original); 제한된 staging тесты |
| AC-P9 | Regime-switching | — | Все | 90/95/99 | Нет (descriptive only) | EXCLUDED от acceptance |

**Примечание:** Размеро-validность для положительных DGPs наследуется от соответствующего null DGP (preregistration §14).

---

## 5. Статус существующих CI покрытий (сверка)

| Метод | Вычислено в оригинальных per-DGP файлах? | DGPs покрыто | Результат | Источник |
|-------|------------------------------------------|--------------|-----------|----------|
| hac_fixed_lag | Да | 42/42 (обе валидации) | FAIL на большинстве DGPs (ни один не проходит на всех 3 уровнях) | dgp_AC-*.json validation_A/B |
| block_bootstrap | Нет | 0/42 | NOT TESTED | — |
| stationary_bootstrap | Нет | 0/42 | NOT TESTED | — |
| wild_bootstrap_* | Нет | 0/42 | NOT TESTED | — |
| dependent_wild_bootstrap_* | Нет | 0/42 | NOT TESTED | — |
| block_wild_bootstrap_* | Нет | 0/42 | NOT TESTED | — |
| subsampling_regression | Нет | 0/42 | NOT TESTED | — |

**Различие FAIL / NOT TESTED / METHOD INAPPLICABLE / INSUFFICIENT EVIDENCE:**
- **FAIL:** Empirical coverage вне MC CI номинала (документировано для hac_fixed_lag на большинстве DGPs; для wild-bootstrap на AC-N1 в staging)
- **NOT TESTED:** CI coverage никогда не вычислялось (все bootstrap/wild-bootstrap/subsampling методы в оригинальной валидации)
- **METHOD INAPPLICABLE:** Метод не применим к структуре DGP (per preregistration §3; например, wild bootstrap для serial dependence)
- **INSUFFICIENT EVIDENCE:** Есть частичные данные (1-2 DGP в staging), недостаточно для обоснованного вывода о применимости/неприменимости на всех DGPs структуры

**Важно:** Block Bootstrap прошёл AC-N1 на трёх уровнях в staging, но это не делает его "полностью пройденным" — только 1 DGP из многих. Нельзя объявлять метод непригодным на основании одного DGP.

---

## 6. Проблема percentile bootstrap в staging-модуле

staging-код `stats_ac_ci.py` реализует percentile bootstrap CI:
- Центрирование на наблюдаемой OLS оценке β̂_obs
- Неоконцентрированные residuals (из полной OLS аппроксимации)
- Квантили распределения bootstrap оценок β̂_b

**Найденное в staging focused-тестах:**
- Wild bootstrap percentile CI: подпокрытие (undercovers) на AC-N1 (IID) — систематическая проблема калибровки
- Dependent wild bootstrap percentile CI: подпокрытие на AC-N1, AC-N6
- Subsampling percentile CI (block_len=11): 100% покрытие (over-conservative) — блок слишком короток для CI
- Block bootstrap percentile CI: PASS на AC-N1 (только 1 DGP)

**Вывод:** percentile bootstrap процедура в staging требует пересмотра (studentization,基本 bootstrap, bias-corrected, или inversion of tests). Применимость проверяется к каждой структуре DGP отдельно.

---

## 7. Связь с §13 (multiple testing)

§13 не меняет требование §12 к CI coverage. Multiple testing (Holm-Bonferroni, BH, BY) применяется к p-values после size-validity gating. Adjusted-CI mapping использует raw ci_upper против preregistered MME. Это независимо от AC-11 CI coverage требования.

---

## 8. Итог рекONSEНТРАЦИИ

AC-11 требует CI coverage для 4 семейств методов (HAC, bootstrap, wild-bootstrap, subsampling) на size-valid DGPs с konstant β₁, уровнях 90/95/99, в обеих валидациях. Существующие результаты:
- **HAC:** вычислен везде, но не проходит acceptance на большинстве DGPs
- **Bootstrap/wild-bootstrap/subsampling:** никогда не вычислялся в оригинале (NOT TESTED)
- **Staging:** показывает проблемы с percentile bootstrap калибровкой, но тестирование ограничено 1-4 DGP — INSUFFICIENT EVIDENCE для общих выводов

Необходима новая preregistration версия (addendum) с фиксированными методами CI, параметрами, seeds и разделение development/calibration/confirmatory перед любыми nuevos confirmatory расчётами.

---

*End of document. Исторические результаты и preregistration v1.1.0-FIXED не изменены.*
