# AC-11 — ФИНАЛЬНЫЙ АДДЕНДУМ ПРОВЕРКИ КОНСИСТЕНТНОСТИ АУДИТА

**Режим:** STRICT READ-ONLY. Никаких изменений кода, файлов, семян, вычислений, манифестов, статусов не вносилось.  
**Дата:** 03.12.2026  
**Источник:** только первичные файлы репозитория `D:\ft_userdata`; все утверждения сверены с первичными источниками.  
**Базовый отчёт:** `D:\ft_userdata\AC11_FINAL_CONTRADICTION_ADJUDICATION_REPORT.md` (не перезаписывается).

---

## 0. КРАТКИЙ ИТОГ

| Вопрос | Вердикт | Основание |
|--------|---------|-----------|
| §5.3 vs фактические CI coverage (AC-N12/AC-P10) | **LITERAL CONTRADICTION** | §5.3 буквально говорит "No CI coverage computed for these DGPs", но Validation A/B JSON содержат вычисленное (провальное) CI coverage для hac_fixed_lag на AC-N12 и AC-P10 |
| COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) | **UNRESOLVED PROVENANCE** | Значения не совпадают ни с одним первичным JSON (Val A: 0.8735/0.9297/0.9784; Val B: 0.8691/0.9268/0.9799) |
| subsampling_percentile (b=11) | **UNRESOLVED PROVENANCE** | Нет первичного JSON артефакта; только COMPUTATION_MATRIX суммари; b=11 неканонично для subsampling (должно быть b=6) |
| seed 2026112703 как "Confirmatory A" | **CONFIRMED FACTUAL ERROR** | v1.4.0-AC11 §2 эл.14: Confirmatory A = 555774268; 2026112703 = CONSUMED под v1.1.1-AC11 |
| Three-axis AC-N12 matrix | **PARTIALLY VERIFIED** | hac_fixed_lag верифицировано из первичных JSON; остальные методы: NOT_COMPUTED (нет первичных доказательств) |
| §16 условия | 4 SATISFIED (#4,#5,#8,#9) / 5 NOT SATISFIED (#1,#2,#3,#6,#7) | Прямое чтение §16 preregistration v1.4.0-AC11 |
| Финальный статус AC-11 | **NOT COMPLETE** | Confirmatory A+B не выполнены; governance precondition не выполнены |

---

## 1. TASK 1 — §5.3: literal statement vs actual evidence

### 1.1 Точный текст §5.3 v1.4.0-AC11 с контекстом

**Первичный файл:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\AC11_PREREGISTRATION_V1_4_0_AC11.md`

**§5.2 (непосредственно предшествующий контекст, строки 154–159):**
> ### 5.2 Subsampling limitations (Blocker 1, Decision D5)
> Subsampling at n=300 cannot achieve consistent coverage across all DGPs. No single b achieves coverage within MC CI at all three levels across all DGPs; on AC-N6, AC-N8, AC-N12 no b works at any level (tested b=4–30). b=6 (= floor(300^(1/3))) is the theoretically justified default, but subsampling works only on simple DGPs (IID, AR, hetero-only) with DGP-appropriate b (8–15).
> **Action:** b=6 fixed as default. Subsampling results reported honestly per DGP×level. The subsampling method-family requirement (≥1 passing method×DGP at all 3 levels) **CANNOT BE MET** at n=300 — documented blocker, not forced to PASS.

**§5.3 (строки 160–162):**
> ### 5.3 AC-N12 / AC-P10 limitations (Blocker 2, Decision D3)
> No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10. **No CI coverage computed for these DGPs.** Documented blocker with evidence, not forced to PASS.

**§5.4 (непосредственно следующий контекст, строки 164–168):**
> ### 5.4 Other documented limitations
> - DWB undercovers on AC-N3 (persistent x) at 99% — reported honestly.
> - Block-wild catastrophically undercovers on AC-N12 — METHOD_INAPPLICABLE.

### 1.2 Что охватывает утверждение §5.3

| Элемент | Охват по тексту §5.3 |
|---------|---------------------|
| DGP | AC-N12 и AC-P10 ("these DGPs" — именно эти два) |
| Методы | Все методы ("No CI method") |
| Стадия | CI coverage computation |
| Тип расчёта | CI coverage (не Type I error, не power) |

### 1.3 Явные ограничения в самом тексте §5.3

1. **Ограничение на DGPs:** только AC-N12 и AC-P10. Не распространяется на остальные 10 отрицательных DGPs (AC-N1…N11) и не на Confirmatory scope в целом.
2. **Нет ограничения на конкретные методы:** говорит "No CI method" — все методы сразу.
3. **Нет ограничения на категорию CI coverage:** говорит "No CI coverage computed" — не "no valid/passing CI coverage".
4. **Нет ссылки на Confirmatory scope:** §5.3 не говорит "in Confirmatory" или "for AC-11 completion". Это утверждение о факте вычисления (или его отсутствии) для этих двух DGPs.

### 1.4 Сопоставление с первичными Validation A/B JSON для hac_fixed_lag на AC-N12

**Validation A (seed 2026112502):**
- Файл: `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\dgp_AC-N12.json`
- `generated_at`: 2026-11-25T20:26:43Z
- `dgp_structure`: "combined"
- hac_fixed_lag (строки 22–39): `"applicable": false`, `"inapplicable": true`, `"size_valid": false`, `"size_distorted": true`, `"reason": "INAPPLICABLE: hac_fixed_lag not valid for DGP structure 'combined'"`
- Type I error: `"rejects": 0`, `"denominator": 10000`, `"rate": NaN`, `"nan_count": 10000` (все p_val = NaN)
- **ci_coverage (строки 60410–60431):**
  - 90%: `covered: 8735`, `valid: 10000`, `coverage: 0.8735`, `nominal: 0.9`, `method: "hac_fixed_lag"`
  - 95%: `covered: 9297`, `coverage: 0.9297`, `nominal: 0.95`
  - 99%: `covered: 9784`, `coverage: 0.9784`, `nominal: 0.99`
- Все три уровня FAILют MC CI acceptance bands (§2 эл.13: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920]):
  - 0.8735 < 0.8941 (FAIL), 0.9297 < 0.9457 (FAIL), 0.9784 < 0.9880 (FAIL)

**Validation B (seed 2026112503):**
- Файл: `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\dgp_AC-N12.json`
- `generated_at`: 2026-11-26T12:18:36Z
- `dgp_structure`: "combined"
- hac_fixed_lag (строки 22–39): `"applicable": false`, `"inapplicable": true`, `"size_valid": false`, `"size_distorted": true`, `"reason": "INAPPLICABLE: hac_fixed_lag not valid for DGP structure 'combined'"`
- Type I error: `"rejects": 0`, `"denominator": 10000`, `"rate": NaN`, `"nan_count": 10000`
- **ci_coverage (строки 60410–60433):**
  - 90%: `covered: 8691`, `valid: 10000`, `coverage: 0.8691`, `nominal: 0.9`, `method: "hac_fixed_lag"`
  - 95%: `covered: 9268`, `coverage: 0.9268`, `nominal: 0.95`
  - 99%: `covered: 9799`, `coverage: 0.9799`, `nominal: 0.99`
- Все три уровня FAILют MC CI acceptance bands:
  - 0.8691 < 0.8941 (FAIL), 0.9268 < 0.9457 (FAIL), 0.9799 < 0.9880 (FAIL)

**Вывод:** CI coverage для hac_fixed_lag на AC-N12 **было вычислено** в обеих валидациях (A и B), но метод помечен `inapplicable: true`, и все три уровня проваливают MC CI acceptance.

### 1.5 AC-P10: фактические CI coverage артефакты

AC-P10 существует в Validation A/B **только как positive control** (beta1 = 0.1, 0.2, 0.4). Нет plain AC-P10 с beta1=0 (отрицательный контроль).

**AC-P10 beta1=0.4, Validation B (seed 2026112503):**
- Файл: `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\dgp_AC-P10_beta1_0.4.json`
- `generated_at`: 2026-11-26T23:52:55Z
- `dgp_structure`: "combined"
- hac_fixed_lag (строки 23–44): `"applicable": false`, `"inapplicable": true`, `"size_valid": false`, `"reason": "INAPPLICABLE: hac_fixed_lag not valid for DGP structure 'combined'"`
- **ci_coverage (строки 60501–60525):**
  - 90%: `covered: 8713`, `valid: 10000`, `coverage: 0.8713`, `nominal: 0.9`, `method: "hac_fixed_lag"`, `true_beta: 0.4`
  - 95%: `covered: 9310`, `coverage: 0.931`, `nominal: 0.95`
  - 99%: `covered: 9817`, `coverage: 0.9817`, `nominal: 0.99`
- Все три уровня FAILют MC CI bands (0.8713 < 0.8941, 0.931 < 0.9457, 0.9817 < 0.9880)

**AC-P10 beta1=0.4, Validation A (seed 2026112502):**
- Файл: `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\dgp_AC-P10_beta1_0.4.json`
- ci_coverage: 0.8711 / 0.9272 / 0.9826 (все FAIL)

### 1.6 Вердикт TASK 1

**LITERAL CONTRADICTION.**

Текст §5.3 буквально утверждает "No CI coverage computed for these DGPs" (про AC-N12 и AC-P10). Первичные файлы Validation A и Validation B содержат вычисленное CI coverage для hac_fixed_lag на AC-N12 (оба семени) и на AC-P10 beta1=0.4 (Оба семени). Coverage было вычислено, но все уровни FAILют MC CI acceptance bands, и метод помечен `inapplicable: true`.

§5.3 не ограничивает Confirmatory scope в целом — оно относится только к AC-N12 и AC-P10. Но буквальное утверждение "No CI coverage computed" ложно по отношению к фактическим артефактам: coverage было вычислено.

Корректная формулировка должна была бы быть: "No VALID/passing CI coverage was computed for AC-N12/AC-P10" или "CI coverage was computed but FAILED MC CI acceptance for all methods on AC-N12/AC-P10". Это не подтверждается точным текстом протокола.

**Не подменяем:** буквальное "No CI coverage computed" ≠ "No valid/passing CI coverage". Текст §5.3 противоречит первичным артефактам.

---

## 2. TASK 2 — AC-N12 three-axis matrix

### 2.1 Методология и источники

- **Axis 1 (Structural applicability):** §3.7 табл. "Method × CI procedure mapping" (строки 112–125 preregistration v1.4.0-AC11)
- **Axis 2 (Empirical size validity):** Validation A (seed 2026112502) и Validation B (seed 2026112503) per-DGP JSON; критерий SIZE_VALID = Type I error ∈ [0.0457, 0.0543] (§2 эл.16, §5.1)
- **Axis 3 (CI coverage execution):** те же JSON файлы, секция `ci_coverage`

Критически важно: Axis 2 остаётся NOT_COMPUTED или UNKNOWN, если нет прямого эмпирического результата Type I error. SIZE_INVALID не выводится из INAPPLICABLE или из CI coverage FAIL.

### 2.2 Триосевая матрица для AC-N12 (все 12 методов)

| # | Method | Axis 1 Structural | Axis 2 Empirical Size | Axis 3 CI Coverage | Первичный источник (Axis 1) | Первичный источник (Axis 2) | Первичный источник (Axis 3) | Creditable для AC-11 |
|---|--------|-------------------|----------------------|-------------------|----------------------------|----------------------------|----------------------------|---------------------|
| 1 | hac_fixed_lag | INAPPLICABLE (§3.7: IID, hetero-only; AC-N12 = "combined") | SIZE_INVALID (`size_valid: false`, `inapplicable: true`) | **COMPUTED** (Val B: 0.8691/0.9268/0.9799; Val A: 0.8735/0.9297/0.9784) — FAIL все 3 уровня | §3.7 стр. 114; Val B str. 35–39 | Val B str. 35–39 (`size_valid:false`) | Val B str. 60410–60432 (`ci_coverage`) | ❌ НЕТ — inapplicable + FAIL + не Confirmatory |
| 2 | hac_andrews | INAPPLICABLE для AC-N12 (§3.7: IID only; AC-N12 = "combined") | NOT_COMPUTED (не применим к AC-N12) | NOT_COMPUTED | §3.7 стр. 115 | — | — | ❌ НЕТ |
| 3 | hac_prewhiten | APPLICABLE (§3.7: Serial dependence; AC-N12 имеет серийную зависимость) | NOT_COMPUTED (нет Type I error из первичных файлов для AC-N12) | NOT_COMPUTED | §3.7 стр. 116 | — | — | ❌ НЕТ |
| 4 | block_bootstrap_studentized | INAPPLICABLE для AC-N12 (§3.7: IID, hetero-only) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 117 | — | — | ❌ НЕТ |
| 5 | stationary_bootstrap_studentized | INAPPLICABLE для AC-N12 (§3.7: IID, hetero-only) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 118 | — | — | ❌ НЕТ |
| 6 | wild_bootstrap_studentized_rademacher | INAPPLICABLE для AC-N12 (§3.7: IID, hetero-only, heavy tails) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 119 | — | — | ❌ НЕТ |
| 7 | wild_bootstrap_studentized_mammen | INAPPLICABLE для AC-N12 (§3.7: IID, hetero-only, heavy tails) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 120 | — | — | ❌ НЕТ |
| 8 | dependent_wild_bootstrap_studentized_rademacher | APPLICABLE (§3.7: All 12 structures) | NOT_COMPUTED (нет Type I error из первичных файлов) | NOT_COMPUTED | §3.7 стр. 121 | — | — | ❌ НЕТ |
| 9 | dependent_wild_bootstrap_studentized_mammen | APPLICABLE (§3.7: All 12 structures) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 122 | — | — | ❌ НЕТ |
| 10 | block_wild_bootstrap_studentized_rademacher | APPLICABLE (§3.7: Serial + heteroskedasticity; AC-N12 = combined) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 123 | — | — | ❌ НЕТ |
| 11 | block_wild_bootstrap_studentized_mammen | APPLICABLE (§3.7: Serial + heteroskedasticity) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 124 | — | — | ❌ НЕТ |
| 12 | subsampling_studentized | INAPPLICABLE для AC-N12 (§3.7: NOT AC-N6, AC-N8, AC-N12) | NOT_COMPUTED | NOT_COMPUTED | §3.7 стр. 125 | — | — | ❌ НЕТ |

### 2.3 Комментарии к осям

**Axis 1:** hac_fixed_lag — INAPPLICABLE для AC-N12, так как §3.7 ограничивает его "IID, hetero-only", а AC-N12 имеет структуру "combined". DWB варианты APPLICABLE ("All 12 structures"). subsampling_studentized INAPPLICABLE для AC-N12 (§3.7 прямо исключает).

**Axis 2:** Только hac_fixed_lag имеет подтверждённый SIZE_INVALID из первичных файлов (`size_valid: false`, `inapplicable: true`, reason: "INAPPLICABLE: hac_fixed_lag not valid for DGP structure 'combined'"). Для остальных методов Axis 2 = NOT_COMPUTED, так как нет эмпирических Type I error результатов из первичных JSON для method×DGP пар на AC-N12. **Не выводим SIZE_INVALID из INAPPLICABLE.**

**Axis 3:** Только hac_fixed_lag имеет COMPUTED CI coverage (в обеих валидациях). Все числа coverage FAILют MC CI acceptance bands. Для остальных методов Axis 3 = NOT_COMPUTED — в секции `ci_coverage` первичных JSON только hac_fixed_lag.

**Creditability:** hac_fixed_lag CI coverage на AC-N12 не creditable для AC-11: (1) метод inapplicable для структуры DGP, (2) все уровни FAILют MC CI bands, (3) это Validation A/B, не Confirmatory A/B. Никакая CI coverage единица для AC-N12 не creditable под v1.4.0-AC11.

---

## 3. TASK 3 — subsampling_percentile (b=11)

### 3.1 Реализация в stats_ac_ci.py

**Первичный файл:** `D:\ft_userdata\tmp_ac11_primary\02_statistical_sources_and_deps\stats_ac_ci.py`

**Точное имя функции:** `subsampling_ci_samples` (строка 665) — **не** `subsamping_ci_samples` (опечатка в предыдущем отчёта; такой функции в коде нет).

**Полная сигнатура (строки 665–667):**
```python
def subsampling_ci_samples(y, X, coef_index=1, n_subsample=None,
                           block_len=None, seed=42, studentized=True,
                           batch_size=100):
```

**Параметры:**
- `y, X` — данные регрессии
- `coef_index=1` — индекс коэффициента
- `n_subsample=None` — количество субсемплов (по умолчанию = n_positions = n - block_len + 1)
- `block_len=None` — длина блока (по умолчанию `max(2, int(round(n ** (1.0 / 3.0))))` = 7 для n=300)
- `seed=42` — seed для RNG
- `studentized=True` — режим studentized/percentile
- `batch_size=100` — размер батча

### 3.2 Формирование интервала при studentized=False

Строки 687–690:
```python
if studentized:
    obs_stat = b_obs / np.where(se_obs > 0, se_obs, np.nan)
else:
    obs_stat = b_obs.copy()
```
Строки 732–740:
```python
if studentized:
    ...
    test_stat = t_sub
else:
    test_stat = beta_sub
```
При `studentized=False`: используется сырая оценка наклона `b_obs` как `obs_stat`, а `test_stat = beta_sub` (сырые статистики субсемплов без студентизации). Интервал строится перцильным методом по `test_stat` (через `_percentile_ci_from_samples` или аналог в вызывающем коде).

### 3.3 Откуда поступает b=11

В коде `subsampling_ci_samples` параметр `block_len` (который corresponds к `b` в терминологии subsampling) имеет значение по умолчанию `max(2, int(round(n ** (1.0 / 3.0))))`. Для n=300: `int(round(6.69...))` = 7.

**b=11 НЕ является значением по умолчанию** для `subsampling_ci_samples`. Оно должно быть передано явно как `block_len=11`.

b=11 — это canonicheskaya длина блока для:
- `block_bootstrap_ci_samples` / `block_bootstrap_studentized_ci_samples` (block_len=11, §2 эл.9 preregistration)
- `block_wild_bootstrap_ci_samples` / `block_wild_bootstrap_studentized_ci_samples` (block_len=11)
- `stationary_bootstrap_ci_samples` / `stationary_bootstrap_studentized_ci_samples` (p=1/11, §2 эл.10)

b=11 **НЕ является** canonicheskim параметром для subsampling. Preregistration v1.4.0-AC11 §2 эл.8 требует `b = floor(300^(1/3)) = 6` для subsampling.

### 3.4 Связь с DGP, seed и результатами 1.0000/1.0000/1.0000

COMPUTATION_MATRIX §3.2 (строки 129–141) утверждает:
- DGP: AC-N1 × 0.0, AC-N12 × 0.0, AC-P10 × 0.2
- Метод: subsampling_percentile (b=11)
- Результат: 1.0000 / 1.0000 / 1.0000 (все три уровня, over-conservative, FAIL)
- Seed: 2026112502/2026112503 (validation seeds)

**НО:** Нет первичного JSON артефакта, подтверждающего этот запуск. Grep по `subsampling_percentile` и `subsampling_ci` в директории `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results` возвращает **нет совпадений**. В секции `ci_coverage` первичных JSON файлов валидации Presence только `hac_fixed_lag`.

### 3.5 Требование preregistration относительно b=6

Preregistration v1.4.0-AC11 §2 эл.8:
> **b = floor(300^(1/3)) = 6** for n=300, confirmed by the normative formula floor(n^(1/3)). Default only; subsampling results reported honestly per DGP×level.

§2 эл.9:
> **block_len = 11** ... for block_bootstrap, block_wild_bootstrap, stationary_bootstrap

Таким образом, b=6 — для subsampling; block_len=11 — для block/bootstrap/block-wild/stationary. b=11 для subsampling — **неканоничная конфигурация**.

### 3.6 Вердикт TASK 3

**UNRESOLVED PROVENANCE.**

Обоснование:
1. Функция `subsampling_ci_samples` существует и принимает `block_len` параметр — мы знаем, как технически был бы вызов с b=11.
2. b=11 неканонично для subsampling (должно быть b=6).
3. **Нет первичного JSON артефакта** (никакого файла результатов в validation_A/validation_B), содержащего `subsampling_percentile` или `subsampling_ci` с b=11.
4. Единственный источник результатов 1.0000/1.0000/1.0000 — COMPUTATION_MATRIX §3.2 (суммари-документ, не первичный артефакт выполнения).
5. Нельзя подтвердить seed, точный вызов функции, или то, что этот эксперимент вообще был выполнен.

Этот результат **нельзя использовать** для какого-либо AC-11 acceptance criterion, потому что:
- Он не из Confirmatory A или B
- b=11 неканонично для subsampling (требуется b=6)
- Нет первичного execution artifact для верификации
- Он не creditable под v1.4.0-AC11

---

## 4. TASK 4 — Reconcile §16

### 4.1 Точные условия §16 (строки 285–311 preregistration)

**PASS:**
- Method×DGP: coverage within MC CI of nominal at all three levels (90/95/99), on a size-valid DGP.
- Series: all required method×DGP cells computed and PASS per the completion criterion.

**FAIL:**
- A method×DGP that fails coverage at any level is reported FAIL, not forced to PASS.
- A required combination that objectively cannot achieve coverage is documented as a blocker (§4, §5), not forced to PASS.

**BLOCKED:**
- Governance block: `can_run_confirmatory ≠ ALLOW`, critic signoff ≠ APPROVED, Research Status = PAUSED, stop files = STOP, preregistration SHA-256 not recorded, seed governance unresolved.
- Technical block: source hash mismatch, seed collision, checkpoint incompatibility, crash without checkpoint.

**COMPLETED (AC-11)** — только если ВСЕ 9 условий выполнены:
1. CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix
2. All three confidence levels within MC CI of nominal for each passing method×DGP
3. Both Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series
4. Methods and parameters fixed in this preregistration BEFORE confirmatory calculation
5. SHA-256 of this preregistration fixed BEFORE confirmatory calculations (§14)
6. Independent self-audit confirms implementation correctness
7. HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination
8. Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS
9. The Reading B selection for AC-N12/AC-P10 is recorded and honored

### 4.2 Таблица условий §16

| № | Условие | Точный критерий | Evidence | Статус | Почему не зависит от завершения AC-11 |
|---|---------|-----------------|----------|--------|--------------------------------------|
| 1 | CI coverage computed for HAC+bootstrap+wild-bootstrap on all size-valid DGPs | §6 matrix; все size-valid DGPs с constant β₁, кроме AC-P9 | Confirmatory не запущен; CI coverage для bootstrap/wild/subsampling nunca вычислялось в Val A/B | **NOT SATISFIED** | Требует фактических confirmatory вычислений; не связано с оформлением документации |
| 2 | All three CI levels within MC CI of nominal | §2 эл.13: 90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920] | Нет завершённых confirmatory вычислений | **NOT SATISFIED** | Требует выполненных confirmatory серий |
| 3 | Both Confirmatory A and B computed | Seed 555774268 + 2026112704; две независимые серии | Confirm_A = 555774268 (NEW, fresh, unused); Confirm_B = 2026112704 (RESERVED, UNUSED); §2 эл.14, §11 | **NOT SATISFIED** | Требует запуска обеих серий; семена не израсходованы |
| 4 | Methods and parameters fixed BEFORE confirmatory calculation | v1.4.0-AC11 заморожен 2026-11-29; §2 эл.1–21; §188 | §1 строки 5, 8; §20 табл. (SHA-256 recorded = DONE); AC11_PREREGISTRATION_SHA256.txt | **SATISFIED** | Условие о порядке (fixation before calculation), а не о завершении вычислений; фиксация имела место до любого confirmatory под v1.4.0-AC11 |
| 5 | SHA-256 fixed BEFORE confirmatory calculations | §14; SHA-256 F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E | §20 табл.: "Preregistration v1.4.0-AC11 SHA-256 recorded — DONE (at fixation)"; §14 стр. 268 | **SATISFIED** | Фиксация хэша до confirmatory; не требует завершения вычислений |
| 6 | Independent self-audit confirms implementation correctness | Требует completed confirmatory для аудита | Нет completed confirmatory под v1.4.0-AC11; существующие self-audit относятся к development коду | **NOT SATISFIED** | Требует выполненных confirmatory вычислений для аудита |
| 7 | HAC, bootstrap, wild-bootstrap each ≥1 passing method×DGP | Требует passing результатов confirmatory | Нет завершённых confirmatory вычислений | **NOT SATISFIED** | Требует фактических passing результатов |
| 8 | Genuine failures (subsampling, AC-N12/AC-P10) documented as blockers | §4, §5; Reading B (D3) | §4 "Reading B is adopted"; §5.3; §5.2; D3 owner decision | **SATISFIED** | Документировано в preregistration; не требует завершения AC-11 |
| 9 | Reading B selection recorded and honored | §4 "Reading B is adopted"; D3 | §4 строки 129–140; D3 в owner decisions log | **SATISFIED** | Записано в preregistration; honor Reading B = не forzare AC-N12/P10 к PASS |

**Tally:** SATISFIED = 4 (#4, #5, #8, #9); NOT SATISFIED = 5 (#1, #2, #3, #6, #7); BLOCKED / NOT YET EVALUABLE = 0.

### 4.3 Общий статус AC-11

**NOT COMPLETE.**

Требуются: Confirmatory A + B, сам-аудит (условие #6), critic signoff, снятие PAUSED и т.д. (§20 preregistration — все precondition NOT DONE/PENDING).

Условия #4 и #5 SATISFIED независимо от завершения AC-11, так как они проверяют только факт предварительной фиксации (которая состоялась 2026-11-29), а не завершение вычислений. Условия #1, #2, #3, #6, #7 NOT SATISFIED, потому что требуют фактического выполнения confirmatory, которое не началось.

---

## 5. TASK 5 — Final audit disposition

### 5.1 Таблица аджудикации

| Issue | Final classification | Evidence completeness | Requires owner decision? | Safe documentation action |
|-------|---------------------|----------------------|-------------------------|---------------------------|
| §5.3 "No CI coverage computed" vs actual hac_fixed_lag CI coverage on AC-N12 (Val A: 0.8735/0.9297/0.9784; Val B: 0.8691/0.9268/0.9799) and AC-P10 (Val B beta1=0.4: 0.8713/0.931/0.9817; Val A: 0.8711/0.9272/0.9826) | LITERAL CONTRADICTION | COMPLETE — первичные JSON файлы подтверждают вычисленное (но провальное) CI coverage | Yes | Документировать как addendum; не редактировать frozen v1.4.0-AC11 |
| COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) не совпадает с Val A (0.8735/0.9297/0.9784) или Val B (0.8691/0.9268/0.9799) | UNRESOLVED PROVENANCE | INCOMPLETE — нет манифеста, SHA-256, generation timestamp, source artifact path | Yes | Пометить как provenance TBD; не объединять с Validation B primary |
| Three-axis AC-N12 matrix (все 12 методов) | PARTIALLY VERIFIED | hac_fixed_lag верифицировано из первичных JSON; остальные методы: NOT_COMPUTED (нет первичных доказательств) | No | Документировать матрицу как-is с NOT_COMPUTED где нет доказательств |
| subsampling_percentile (b=11) → 1.0000/1.0000/1.0000 | UNRESOLVED PROVENANCE | INCOMPLETE — нет первичного JSON артефакта; только COMPUTATION_MATRIX суммари | Yes | Пометить как staging-only, non-canonical b=11 (требуется b=6), не creditable |
| seed 2026112703 помечен как "Confirmatory A"/"fresh"/"independent" | CONFIRMED FACTUAL ERROR | COMPLETE — v1.4.0-AC11 §2 эл.14 (Confirmatory A = 555774268), §17, deferral record (26/304, b=7, no comp_seed) | Yes | Исправить формулировку в новых документах; не перезаписывать исторические отчёты |
| §16 условие #4 | SATISFIED | COMPLETE — v1.4.0-AC11 заморожен 2026-11-29 до любого confirmatory; SHA-256 зафиксирован | No | Изменений не требуется |
| Финальный статус 4/9 (§16) | CONFIRMED | COMPLETE — все 9 условий проверены против текста preregistration | No | AC-11 остаётся NOT COMPLETE |

### 5.2 Классификация по категориям

**1. Подтверждённые фактические ошибки:**
- Отчёты называют 2026112703 "Confirmatory A" / "fresh" / "independent" под v1.4.0-AC11 — неверно. Confirmatory A = 555774268; 2026112703 = CONSUMED под v1.1.1-AC11 (26/304, b=7, без comp_seed).

**2. Буквальные противоречия:**
- §5.3 буквально говорит "No CI coverage computed for these DGPs" (про AC-N12 и AC-P10), но Validation A и B JSON содержат вычисленное CI coverage для hac_fixed_lag на AC-N12 (оба семени) и на AC-P10 beta1=0.4 (оба семени).

**3. Неоднозначности:**
- Интерпретация §5.3: "no CI coverage" vs "no valid/passing CI coverage". Точный текст говорит первое; факты поддерживают второе только если переинтерпретировать.

**4. Unresolved provenance:**
- COMPUTATION_MATRIX §3.2 значения (0.8747/0.9310/0.9793) не прослеживаются ни к одному первичному артефакту.
- subsampling_percentile (b=11) результаты (1.0000/1.0000/1.0000) не имеют первичного JSON артефакта; единственный источник — COMPUTATION_MATRIX суммари.

**5. Вопросы, требующие owner decision:**
- Уточнение интерпретации §5.3 (literal "no CI coverage" vs "no valid/passing coverage").
- Определение происхождения значений COMPUTATION_MATRIX §3.2.
- Статус subsampling_percentile (b=11) — было ли это выполнено вообще, и с каким seed.
- Исправление неточных формулировок о 2026112703 в существующих отчётах (только в новых документах).

**6. Вопросы, по которым изменений не требуется:**
- §16 условия #4, #5, #8, #9 — SATISFIED, подтверждены первичными документами.
- Финальный статус AC-11 = NOT COMPLETE (4/9 conditions).
- Preregistration v1.4.0-AC11 остаётся FROZEN, не редактируется.

---

## 6. ПОДТВЕРЖДЕНИЕ READ-ONLY INTEGRITY

Подтверждаю, что в ходе этого аудита:

1. Никакого кода не изменено (включая `stats_ac_ci.py`).
2. Никаких экспериментов не запущено.
3. Никаких вычислений CI coverage не проведено.
4. Никаких семян не сгенерировано и не израсходовано.
5. Protected Holdout не открыт.
6. Confirmatory A/B execution не запускалось и не возобновлялось.
7. STOP/Gate/HoldoutGuard/Research Status не изменены.
8. Preregistration v1.4.0-AC11 не редактировался (FROZEN, SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`).
9. Release Lock и манифесты не изменены.
10. Git изменений не внесено.
11. Документация не редактировалась.
12. Новых файлов не создано (кроме этого addendum, который является отдельным выходным файлом, не перезаписывающим существующие).

---

## 7. ВЫХОДНЫЕ ДАННЫЕ

### 7.1 Путь к addendum
`D:\ft_userdata\AC11_FINAL_AUDIT_CONSISTENCY_ADDENDUM.md`

### 7.2 SHA-256 addendum
`4A7B4385AEFF30C4A622951E0079F5F1B2439572AEBC64CBF34C1E7F196CE162`

### 7.3 Список фактически просмотренных первичных файлов

| # | Файл | Что проверялось |
|---|------|-----------------|
| 1 | `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\AC11_PREREGISTRATION_V1_4_0_AC11.md` | §5.3 (строки 160–162), §3.7 (строки 112–125), §4 (строки 129–140), §6 (строки 171–173), §2 эл.8–9 (строки 62–64), §2 эл.14 (строка 68), §16 (строки 299–311), §14 (строка 268), §20 (строки 364–374) |
| 2 | `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\dgp_AC-N12.json` | Seed 2026112502; hac_fixed_lag `inapplicable:true`, `size_valid:false`; ci_coverage 0.8735/0.9297/0.9784 (строки 60410–60432) |
| 3 | `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\dgp_AC-N12.json` | Seed 2026112503; hac_fixed_lag `inapplicable:true`, `size_valid:false`; ci_coverage 0.8691/0.9268/0.9799 (строки 60410–60433) |
| 4 | `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\dgp_AC-P10_beta1_0.4.json` | Seed 2026112503; hac_fixed_lag `inapplicable:true`; ci_coverage 0.8713/0.931/0.9817 (строки 60501–60525) |
| 5 | `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\dgp_AC-P10_beta1_0.4.json` | Seed 2026112502; ci_coverage 0.8711/0.9272/0.9826 |
| 6 | `D:\ft_userdata\tmp_ac11_primary\02_statistical_sources_and_deps\stats_ac_ci.py` | `subsampling_ci_samples` (строка 665, не `subsamping_ci_samples`); сигнатура; `studentized=False` логика (строки 687–690, 732–740); default block_len; отсутствие `subsamping_ci_samples` |
| 7 | `D:\ft_userdata\AC11_COMPUTATION_MATRIX.md` | §3.2 (строки 129–141): values 0.8747/0.9310/0.9793 for AC-N12 hac_fixed_lag; 1.0000/1.0000/1.0000 for subsampling_percentile (b=11) |
| 8 | `D:\ft_userdata\AC11_INDEPENDENT_REVIEW_EVIDENCE_20261201\01_governance_and_preregistration\AC11_COMPUTATION_MATRIX.md` | То же §3.2 (подтверждение несоответствия значениям primary JSON) |

### 7.4 Подтверждение отсутствия изменений, запусков, seed consumption и holdout access

Подтверждаю: **нулевые изменения**, **нулевые запуски**, **нулевое потребление семян**, **нулевой доступ к holdout**. Все проверки были read-only.

### 7.5 Окончательный AC-11 status

**AC-11 = NOT COMPLETE**

- §16 условия: 4 SATISFIED (#4, #5, #8, #9), 5 NOT SATISFIED (#1, #2, #3, #6, #7), 0 BLOCKED/NOT YET EVALUABLE.
- Confirmatory A (555774268): не выполнено.
- Confirmatory B (2026112704): не начато.
- Governance precondition (§20): Research Status = PAUSED, autonomous_stop.txt = STOP, can_run_confirmatory ≠ ALLOW, critic signoff = PENDING.

### 7.6 Что требует owner decision

1. **Интерпретация §5.3:** оставить буквальное "No CI coverage computed" как LITERAL CONTRADICTION с фактическими артефактами, или уточнить документально (в отдельном документе, не в frozen preregistration) на "No VALID/passing CI coverage".
2. **Происхождение COMPUTATION_MATRIX §3.2:** определить источник значений 0.8747/0.9310/0.9793 (не совпадают с primary Validation A/B).
3. **subsampling_percentile (b=11):** определить, было ли это выполнено вообще; если да — при каких параметрах и seed; пометить как non-canonical (b≠6), не creditable.
4. **Исправление неточных формулировок:** отчёты, называющие 2026112703 "Confirmatory A"/"fresh"/"independent", требуют исправления в новых документах (исторические отчёты не перезаписывать).
5. **Никаких новых completion pathways** не придумывать; §16 условия остаются как есть.

---

*Конец аддендума. Статус: read-only integrity подтверждена. Файл не перезаписывает существующие отчёты или первичные документы.*
