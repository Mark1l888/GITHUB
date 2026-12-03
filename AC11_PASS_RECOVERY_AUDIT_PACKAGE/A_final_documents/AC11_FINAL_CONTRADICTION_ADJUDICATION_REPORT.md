# AC-11 — ФИНАЛЬНЫЙ АДЖУДИКАЦИОННЫЙ ОТЧЁТ ПЕРЕД АВТОРИЗАЦИЕЙ ДОКУМЕНТАЦИИ

**Режим:** STRICT READ-ONLY. Никаких изменений кода, файлов, семян, вычислений, манифестов, статусов не вносилось.  
**Дата:** 03.12.2026  
**Источник:** только первичные файлы репозитория `D:\ft_userdata`; все хеши SHA-256 фиксированы с диска.

---

## 1. EXECUTIVE VERDICT

AC-11 остаётся **NOT COMPLETE** по протоколу v1.4.0-AC11. Из девяти условий §16 выполнено 4 (включая условие #4 — SATISFIED), не выполнено 5. Confirmatory A (seed 555774268) и Confirmatory B (seed 2026112704) не запущены. Частичное выполнение Series A под семенем 2026112703 (26/304, b=7, без comp_seed, код v1.1.1-AC11) **не является** preregistered Confirmatory A и не кредитуется под v1.4.0-AC11.

Обнаружены:
- CONFIRMED FACTUAL ERROR: отчёты называют 2026112703 "Confirmatory A" / "fresh" / "independent" — это неверно;
- DOCUMENTATION AMBIGUITY: §5.3 утверждает "No CI coverage computed for these DGPs", но первичные файлы validation_A/validation_B для AC-N12 содержат вычисленное (провальное) CI coverage hac_fixed_lag;
- UNRESOLVED PROVENANCE: значения COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) не совпадают ни с одним найденным первичным файлом validation_B (0.8691/0.9268/0.9799, seed 2026112503) или validation_A (0.8735/0.9297/0.9784, seed 2026112502).

---

## 2. §16 CONDITION #4 ADJUDICATION AND CORRECTED NINE-CONDITION SUMMARY

### 2.1 Condition #4 — literal text and adjudication

**Primary file:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\AC11_PREREGISTRATION_V1_4_0_AC11.md`, §16, item 4 (lines 300–309).

**Точное дословное требование (§16, п.4):**

> "4. Methods and parameters fixed in this preregistration BEFORE confirmatory calculation"

**Что конкретно требуется для выполнения:**

| Элемент | Фиксированное значение (v1.4.0-AC11) | Источник |
|---|---|---|
| Методы (12) | hac_fixed_lag, hac_andrews, hac_prewhiten; block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher/mammen, dependent_wild_bootstrap_studentized_rademacher/mammen, block_wild_bootstrap_studentized_rademacher/mammen, subsampling_studentized | §2 эл.6, §3.7 |
| n_rep | 10,000 | §2 эл.3 |
| α | 0.05 two-sided | §2 эл.3 |
| b (subsampling) | floor(300^(1/3)) = 6 | §2 эл.8 |
| block_len | 11 | §2 эл.9 |
| p (stationary) | 1/11 | §2 эл.10 |
| n_bootstrap | 2,000 | §2 эл.7 |
| CI levels | 90%, 95%, 99% | §2 эл.11 |
| Seeds | confirm_A=555774268 (NEW, fresh); confirm_B=2026112704 (RESERVED, UNUSED); 2026112703 CONSUMED | §2 эл.14, §11 |
| comp_seed formula | (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1) | §2 эл.20 |

**Когда preregistration и параметры были зафиксированы:**

- Документ v1.4.0-AC11 датирован **2026-11-29** (line 5 preregistration).
- SHA-256 документа зафиксирован **2026-11-29 (UTC)** — `AC11_PREREGISTRATION_SHA256.txt` line 7: `Date fixed: 2026-11-29 (UTC)`; SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (§14, line 143 of owner decisions log D7).
- canonical код RC2 designated (D1), code manifest hash `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`.

**Было ли это до любого confirmatory execution:**

**Да.** Под v1.4.0-AC11 confirmatory calculation не происходил:
- confirm_A = 555774268 — status **NEW, fresh, unused** (§2 эл.14, §11.2).
- confirm_B = 2026112704 — status **RESERVED, UNUSED** (§2 эл.14, §11.3).
- Series B чекпоинт не существует (deferral record §6).

Частичное выполнение Series A под семенем 2026112703 (26/304) происходило под **v1.1.1-AC11** (не v1.4.0-AC11), с b=7 (неканонично), без comp_seed — см. дефрал-рекорд §5 и preregistration §0.1 п.1.

**Требует ли условие завершённого confirmatory расчёта или только предварительной фиксации:**

Только **предварительной фиксации методов и параметров до confirmatory calculation**. Условие #4 говорит о порядке (fixation before calculation), а не о завершении вычислений. Это подтверждается §188 preregistration: "Parameters fixed in this preregistration BEFORE confirmatory execution." Условие не требует completed confirmatory — оно требует, чтобы фиксация предшествовала вычислениям. Поскольку v1.4.0-AC11 заморожен 2026-11-29 до любого v1.4.0-AC11 confirmatory, условие #4 **выполнено**.

**Не классифицировать как NOT SATISFIED только из-за незавершённости AC-11:** условие #4 не зависит от завершённости confirmatory — оно проверяет только факт предварительной фиксации. Фиксация имела место (2026-11-29), confirmatory под v1.4.0-AC11 не начинался. ⇒ **SATISFIED.**

### 2.2 Comparison of condition #4 with condition #5

**Condition #5** (§16, п.5): "SHA-256 of this preregistration fixed BEFORE confirmatory calculations (§14)."

| Аспект | Condition #4 | Condition #5 |
|---|---|---|
| Объект фиксации | Методы и параметры (содержание) | SHA-256 документа (целостность) |
| Временное требование | BEFORE confirmatory calculation | BEFORE confirmatory calculations |
| Основание | §16 п.4 | §16 п.5, §14 |
| Статус | SATISFIED (заморожен 2026-11-29 до confirmatory) | SATISFIED (SHA-256 зафиксирован 2026-11-29 до confirmatory) |
| Требует completed confirmatory? | Нет | Нет |

Оба условия — требования "фиксации до вычислений". #4 касается содержательной части (какие методы/параметры), #5 — формальной целостности (хэш документа). Оба удовлетворены одним и тем же событием: заморозка v1.4.0-AC11 2026-11-29 до любого confirmatory под этой версией.

### 2.3 Corrected nine-condition summary (§16 COMPLETED)

Primary file: `.../AC11_PREREGISTRATION_V1_4_0_AC11.md`, §16 (lines 299–311).

| № | Condition | Status | Evidence |
|---|---|---|---|
| 1 | CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix | **NOT SATISFIED** | Confirmatory не запущен; только 26/304部分 Series A под старым семенем/кодом (не кредитуется) |
| 2 | All three confidence levels within MC CI of nominal for each passing method×DGP | **NOT SATISFIED** | Нет завершённых confirmatory вычислений |
| 3 | Both Confirmatory A (555774268) and Confirmatory B (2026112704) computed — two independent series | **NOT SATISFIED** | Confirm_A unused; Confirm_B reserved unused (deferral §6) |
| 4 | Methods and parameters fixed in this preregistration BEFORE confirmatory calculation | **SATISFIED** | v1.4.0-AC11 заморожен 2026-11-29; SHA-256 зафиксирован до confirmatory; подтверждение: `AC11_PREREGISTRATION_SHA256.txt` |
| 5 | SHA-256 of this preregistration fixed BEFORE confirmatory calculations (§14) | **SATISFIED** | SHA-256 `F79AFAF6…` зафиксирован 2026-11-29 (UTC), до confirmatory |
| 6 | Independent self-audit confirms implementation correctness | **NOT SATISFIED** | Нет completed confirmatory для аудита; существующие self-audit документы относятся к development коду, не к confirmatory под v1.4.0-AC11 |
| 7 | HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination | **NOT SATISFIED** | Нет завершённых confirmatory вычислений |
| 8 | Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS | **SATISFIED** | §5 preregistration; D3 Reading B adopted (owner decisions log D3) |
| 9 | Reading B selection for AC-N12/AC-P10 is recorded and honored | **SATISFIED** | D3 (owner decisions log); §4 preregistration "Reading B is adopted" |

**Tally:** SATISFIED = 4 (#4, #5, #8, #9); NOT SATISFIED = 5 (#1, #2, #3, #6, #7); BLOCKED/NOT YET EVALUABLE = 0.

Общий статус AC-11 не меняется: **NOT COMPLETE** (требуются Confirmatory A + B, сам-аудит, critic signoff, снятие PAUSED и т.д. — §20 preregistration, все precondition NOT DONE/PENDING).

---

## 3. EXACT SEED LINEAGE

Primary sources:
- Preregistration v1.4.0-AC11 §2 эл.14, §11 (D6)
- Owner decisions log D6 (`.../AC11_OWNER_DECISIONS_LOG.md`, lines 110–130)
- Deferral record §5, §7, §8 (`.../AC11_DEFERRAL_RECORD_20261127.md`)

| Seed | Intended role | Actual role | Execution status | Creditability |
|---|---|---|---|---|
| **555774268** | Confirmatory Series A (v1.4.0-AC11) | Confirmatory Series A (fresh, OS crypto via `secrets`) | **NOT EXECUTED** (NEW, fresh, unused) | HIGH — allocated via OS cryptographic randomness, collision-free, documented in `AC11_SEED_HISTORY.md` |
| **2026112704** | Confirmatory Series B (v1.4.0-AC11) | Confirmatory Series B (reserved, unused) | **NOT STARTED** (RESERVED, UNUSED) | HIGH — reserved, never used, collision-free |
| **2026112703** | Confirmatory Series A (v1.1.1-AC11) | Partial Series A execution under v1.1.1-AC11 | **PARTIAL** (26/304 computations) | **NOT CREDITABLE** under v1.4.0-AC11 |

**Answers to Task 2 questions:**

1. **К какому эксперименту относится 2026112703:** Частичное выполнение Series A под preregistration v1.1.1-AC11 (не v1.4.0-AC11). 26 из 304 вычислений выполнены и зачекипоинтованы (deferral record §5; checkpoint SHA-256 `0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E`).

2. **Был ли он ошибочно назван Confirmatory A:** Да. v1.1.1-AC11 §2 элемент 13 определял 2026112703 как "new, independent" confirmatory seed (D2 rationale, owner decisions log line 46: "contradicted by physical evidence (seed consumed: 26/304 Series A computations under v1.1.1-AC11, b=7, no comp_seed)"). Отчёты, называющие 2026112703 "Confirmatory A" под v1.4.0-AC11, неточны.

3. **Почему он не является исполнением preregistered Confirmatory A:**
   - v1.4.0-AC11 §2 эл.14 определяет Confirmatory A как seed 555774268 (NEW, fresh), а не 2026112703.
   - 2026112703 physically consumed (26/304), fresh status не восстанавливается переименованием чекпоинта (§0.1 п.1, D6).
   - Выполнялся под b=7 (арифметическая ошибка; канонично b=6) и без per-DGP×method comp_seed (defect R-1) — §0.1 п.1.
   - Код v1.1.1-AC11, не v1.4.0-AC11 (§0.1 п.1; D2 rationale).

4. **Какие артефакты подтверждают 26/304, n_rep, b=7 и partial seed consumption:**
   - `AC11_DEFERRAL_RECORD_20261127.md` §5: 26/304, latest AC-N4 DWB_rad, cov95=0.9455 FAIL; §7 seed manifest (confirm_A=2026112703 IN PROGRESS 26/304).
   - Checkpoint `ci_coverage_confirmatory_confirm_a_checkpoint.json` (26 computations, SHA-256 `0F4D5679…`).
   - `confirmatory_run.log` (SHA-256 `214019E5…`), last entry "[26/304] AC-N4 dependent_wild_bootstrap_studentized_rademacher cov95=0.9455 (0/3 pass) FAIL".
   - `COMPUTATION_MATRIX.md` §2.3: "Код на момент вычислений: subsample_b=7 (старый код, до исправления b=7→6)"; "Seed 2026112703 (частично израсходовано, 26/304)".

5. **Какие формулировки в отчётах следует считать неточными:**
   - Любое указание 2026112703 как "Confirmatory A" под v1.4.0-AC11 — неточно (Confirmatory A = 555774268).
   - Любое указание 2026112703 как "fresh", "independent", "new" — неточно (CONSUMED).
   - Представление 26/304 как creditable под v1.4.0-AC11 — неточно (b=7≠b=6, нет comp_seed, код v1.1.1-AC11).

**Не объединять разные семена в одну серию:** 555774268, 2026112704 и 2026112703 — три различных семени с разными ролями и статусами.

---

## 4. §5.3 SCOPE ADJUDICATION

Primary file: `.../AC11_PREREGISTRATION_V1_4_0_AC11.md`, §5.3 (lines 160–162).

**Текст §5.3:**
> "No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10. No CI coverage computed for these DGPs. Documented blocker with evidence, not forced to PASS."

### A. Structural applicability
- **Метод:** метод × DGP отображение §3.7 (hac_prewhiten → Serial dependence; обе DWB → Все 12 структур; hac_fixed_lag → IID, hetero-only).
- **DGP:** AC-N12 (Combined: AR+x-hetero+t5), AC-P10 (Combined alternative).
- **Экспериментальная серия:** preregistration v1.4.0-AC11, §3.7 matrix.
- **Фактический статус:** hac_prewhiten и обе DWB варианта — APPLICABLE по §3.7 для соответствующих DGPs.
- **Документальное основание:** §3.7 таблицы (lines 112–125); D-5 audit §3.3.

### B. Empirical size-validity classification
- **Метод:** Type I error при n_rep=10,000 (Validation A/B).
- **DGP:** AC-N1…N12.
- **Экспериментальная серия:** Validation A (seed 2026112502), Validation B (seed 2026112503).
- **Фактический статус:** Для hac_fixed_lag на AC-N12 — `size_valid: false`, `inapplicable: true` (validation_B AC-N12.json lines 35–39). Для hac_prewhiten и DWB — частичные данные из чекпоинта Series A (b=7 код, НЕ канонично, не кредитуемо): hac_prewhiten на AC-N2 — FAIL (all over); DWB на AC-N3 — FAIL.
- **Документальное основание:** validation JSON файлы; чекпоинт Series A (deferral §5); COMPUTATION_MATRIX §2.3.

**Важно:** APPLICABLE по §3.7 не исключает SIZE_INVALID по эмпирическому Type I error (hac_prewhiten, DWB варианты).

### C. CI coverage execution
- **Метод:** CI coverage (covered/total vs MC CI bands).
- **DGP:** AC-N12, AC-P10.
- **Экспериментальная серия:** Validation A/B.
- **Фактический статус:** hac_fixed_lag CI coverage БЫЛО вычислено на AC-N12 (0.8691/0.9268/0.9799 в validation_B seed 2026112503; 0.8735/0.9297/0.9784 в validation_A seed 2026112502), но все уровни FAIL MC CI acceptance. Для остальных методов (bootstrap/wild/subsampling) CI coverage в Validation A/B НЕ вычислялось (D-5 audit §5: "CI coverage вычисляется только для hac_fixed_lag").
- **Документальное основание:** validation_B\dgp_AC-N12.json lines 60410–60431 (ci_coverage section, method: hac_fixed_lag); validation_A\dgp_AC-N12.json lines 60410–60431.

### Answers to Task 3 questions

**1. На каком основании hac_fixed_lag мог иметь CI coverage в Validation A/B, если §5.3 говорит «No CI coverage computed for these DGPs»?**

Первичные файлы показывают, что hac_fixed_lag CI coverage на AC-N12 **было вычислено** (validation_B: 0.8691/0.9268/0.9799; validation_A: 0.8735/0.9297/0.9784), несмотря на то что метод помечен `inapplicable: true` (reason: "INAPPLICABLE: hac_fixed_lag not valid for DGP structure 'combined'"). Все три уровня FAILют MC CI acceptance (90%=[0.8941,0.9059], 95%=[0.9457,0.9543], 99%=[0.9880,0.9920]).

Утверждение §5.3 "No CI coverage computed for these DGPs" **неточно, если читать буквально** — coverage было вычислено, но все методы провалились (нет валидного/проходящего покрытия). Корректная трактовка: "no VALID/passing CI coverage was computed for AC-N12/AC-P10" — т.е. ни один метод не достиг покрытия внутри MC CI.

**2. Содержит ли сам §5.3 явное ограничение на Confirmatory scope в целом?**

Нет. §5.3 ограничивает **AC-N12 и AC-P10 конкретно** ("No CI coverage computed for these DGPs" — про эти два DGP). Он не вводит общего ограничения на Confirmatory scope для size-valid DGPs.

**3. Если явного ограничения на Confirmatory scope в целом нет, где оно установлено в первичных документах?**

Ограничение Confirmatory scope для AC-N12/AC-P10 установлено в:
- §5.3 preregistration (AC-N12/AC-P10: no valid coverage, documented blocker)
- §4 preregistration (Reading B, D3: AC-N12/AC-P10 are documented blockers, no coverage computed)
- §6 preregistration (matrix: CI coverage computed per §6 matrix on size-valid DGPs; AC-N12/AC-P10: no coverage per Reading B)
- §16 условие #8 (genuine failures documented as blockers, not forced to PASS) и #9 (Reading B recorded and honored)

**4. Можно ли однозначно согласовать обе формулировки без изменения смысла протокола?**

Да. §5.3 ("No CI coverage computed for these DGPs") относится к AC-N12/AC-P10 и означает отсутствие валидного/проходящего покрытия. Confirmatory scope (§6, §16) распространяется на size-valid DGPs с constant β₁, за исключением AC-P9 (descriptive) и AC-N12/AC-P10 (Reading B блокеры). Формулировки согласуются при чтении §5.3 как "no valid coverage on AC-N12/AC-P10", а не как полное отсутствие каких-либо вычислений覆тия.

**DOCUMENTATION AMBIGUITY:** буквальная формулировка §5.3 "No CI coverage computed" contradicts primary files showing hac_fixed_lag coverage computed (but failing). Это не ошибка, требующая правки документа (фронзен v1.4.0-AC11 не редактировать), а документальная неоднозначность, которую следует учитывать при интерпретации.

---

## 5. VALIDATION B / STAGING PROVENANCE COMPARISON

### Primary values

| Source | File | Seed | generated_at | hac_fixed_lag CI coverage on AC-N12 (90/95/99) |
|---|---|---|---|---|
| Validation B primary | `.../HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\dgp_AC-N12.json` | 2026112503 | 2026-11-26T12:18:36Z | **0.8691 / 0.9268 / 0.9799** |
| Validation A primary | `.../validation_A\dgp_AC-N12.json` | 2026112502 | 2026-11-25T20:26:43Z | 0.8735 / 0.9297 / 0.9784 |
| Clean-room repro (validation_A) | `.../CLEAN_ROOM_REPRO\results\validation_a\dgp_AC-N12.json` | 2026112502 | 2026-11-27T04:50:06Z | 0.8735 / 0.9297 / 0.9784 (repro matches primary) |
| "Validation_B" copy (profit_discovery archive) | `.../profit_discovery\archive_extract\01_PHASE_AC_VALIDATION\Validation_B\dgp_AC-N12.json` | **2026112320** | 2026-11-24T00:08:12Z | 0.8754 / 0.9298 / 0.9817 (DIFFERENT seed/run) |
| "Validation_B" copy (CLAUDE_INDEPENDENT_REVIEW) | `.../CLAUDE_INDEPENDENT_REVIEW_20261124\...` | 2026112320 | 2026-11-24T00:08:12Z | 0.8754 / 0.9298 / 0.9817 (same as above) |
| "Validation_B" copy (HYBRID_PHASE_AC_STATISTICAL_REMEDIATION_20261123) | `.../results\validation_B\dgp_AC-N12.json` | 2026112320 | (same content) | 0.8754 / 0.9298 / 0.9817 (same) |
| Staging part4 (validation_a_parts) | `.../HYBRID_PHASE_AC_STATISTICAL_REMEDIATION_20261122\results\validation_a_parts\part4\dgp_AC-N12.json` | **2026112202** | 2026-11-22T20:13:20Z | 0.8639 / 0.9245 / 0.9815 (different seed/run) |
| COMPUTATION_MATRIX §3.2 | `.../tmp_ac11\v2_compare\09_previous_audits\root_level\AC11_COMPUTATION_MATRIX.md` line 141 | "(Val seed)" | not stated | **0.8747 / 0.9310 / 0.9793** |

### Task 4 determination

**COMPUTATION_MATRIX §3.2 значения (0.8747 / 0.9310 / 0.9793) не совпадают ни с одним найденным первичным файлом:**
- ≠ validation_B primary (0.8691/0.9268/0.9799, seed 2026112503)
- ≠ validation_A primary (0.8735/0.9297/0.9784, seed 2026112502)
- ≠ profit_discovery archive "Validation_B" (0.8754/0.9298/0.9817, seed 2026112320)
- ≠ part4 staging (0.8639/0.9245/0.9815, seed 2026112202)

**Классиification: #3 UNRESOLVED PROVENANCE** — значения COMPUTATION_MATRIX §3.2 не прослеживаются ни к одному первичному артефакту на диске. Нет манифеста, нет SHA-256, нет generation timestamp, нет source artifact path, связывающего эти значения с конкретным запуском. Принудительная классификация как "#1 один запуск с ошибкой в сводном документе" недопустима, так как не доказано, что документы описывают один и тот же эксперимент.

Существует также отдельный запуск под семенем 2026112320 (помеченный как "Validation_B", но с другим seed и другой датой), что подтверждает наличие нескольких разных вычислений под одинаковой меткой "validation_B".

**Минимальная формулировка для сохранения обоих результатов с правильной маркировкой:**
- Результат validation_B primary (seed 2026112503): **0.8691 / 0.9268 / 0.9799** — пометить как первичный артефакт Validation B.
- Результат COMPUTATION_MATRIX §3.2: **0.8747 / 0.9310 / 0.9793** — пометить как provenance TBD / другой запуск, не связанный с первичным файлом validation_B.
- Не объединять, не называть документационной ошибкой без доказательства тождества экспериментов.

---

## 6. THREE-AXIS AC-N12 MATRIX FOR ALL 12 METHODS

**Primary sources:** v1.4.0-AC11 §2 эл.6, §3.7; validation_A/validation_B JSON файлы; D-5 audit §5; COMPUTATION_MATRIX §2.1–2.2.

| # | Method | Axis 1 Structural Applicability | Axis 2 Empirical Size Validity | Axis 3 CI Coverage Execution | Source | Experiment series | Creditability under original protocol |
|---|---|---|---|---|---|---|---|
| 1 | hac_fixed_lag | APPLICABLE (IID, hetero-only: AC-N1,N4,N5,N8,N9,N11); INAPPLICABLE for serial dep DGPs | SIZE_INVALID on AC-N12 (`size_valid:false`, `inapplicable:true`); per-DGP Type I not fully verified | **COMPUTED** (validation files show ci_coverage: 0.8691/0.9268/0.9799 on AC-N12 val_B; 0.8735/0.9297/0.9784 on AC-N12 val_A) | §3.7; validation JSON files | Validation A/B | Partial — computed but FAIL on most DGPs; not creditable for confirmatory |
| 2 | hac_andrews | APPLICABLE (IID only: AC-N1) | NOT_COMPUTED | NOT_COMPUTED | §3.7; D-5 §5 | Validation A/B | Not creditable (no CI coverage computed) |
| 3 | hac_prewhiten | APPLICABLE (Serial dependence DGPs: AC-N2,N3,N6,N7,N10,N12) | NOT_COMPUTED (per-DGP Type I at n_rep=10,000 not verified from primary files) | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 4 | block_bootstrap_studentized | APPLICABLE (IID, hetero-only) | NOT_COMPUTED | NOT_COMPUTED | §3.7; D-5 §5 | Validation A/B | Not creditable |
| 5 | stationary_bootstrap_studentized | APPLICABLE (IID, hetero-only) | NOT_COMPUTED | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 6 | wild_bootstrap_studentized_rademacher | APPLICABLE (IID, hetero-only, heavy tails) | NOT_COMPUTED | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 7 | wild_bootstrap_studentized_mammen | APPLICABLE (IID, hetero-only, heavy tails) | NOT_COMPUTED | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 8 | dependent_wild_bootstrap_studentized_rademacher | APPLICABLE (All 12 structures) | NOT_COMPUTED | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 9 | dependent_wild_bootstrap_studentized_mammen | APPLICABLE (All 12 structures) | NOT_COMPUTED | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 10 | block_wild_bootstrap_studentized_rademacher | APPLICABLE (Serial + heteroskedasticity) | NOT_COMPUTED | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 11 | block_wild_bootstrap_studentized_mammen | APPLICABLE (Serial + heteroskedasticity) | NOT_COMPUTED | NOT_COMPUTED | §3.7 | Validation A/B | Not creditable |
| 12 | subsampling_studentized | APPLICABLE (Simple structures only; NOT AC-N6, AC-N8, AC-N12 per §3.7) | NOT_COMPUTED | NOT_COMPUTED | §3.7 (§2 эл.8: b=6; NOT AC-N6,N8,N12) | Validation A/B | Not creditable; b=7 код в чекпоинте не канонично |

**Key findings for Task 5:**

- `hac_prewhiten` и оба `DWB` варианта: APPLICABLE по §3.7 **не исключает** SIZE_INVALID по эмпирическому Type I error. Частичные чекпоинтные результаты (b=7 код, не кредитуемо) показывают FAIL для hac_prewhiten на AC-N2 и DWB на AC-N3.
- `hac_fixed_lag`: CI coverage вычислялся (Axis 3 = COMPUTED), но structural applicability (Axis 1) и size-validity (Axis 2) отражаются отдельно — hac_fixed_lag INAPPLICABLE на AC-N12 (`size_valid:false`).
- Development results (чектойнт Series A под b=7, seed 2026112703) **не смешиваются** с оригинальной Validation A/B. Чекпоинтные результаты NOT CREDITABLE под v1.4.0-AC11 (b≠6, семя частично израсходовано, код v1.1.1-AC11).

---

## 7. SUBSAMPLING_PERCENTILE (b=11) PROVENANCE

**Primary file:** `D:\ft_userdata\tmp_ac11_primary\02_statistical_sources_and_deps\stats_ac_ci.py`

**1. Точное имя вызываемой функции:** `subsamping_ci_samples` (строка 665; опечатка в имени — пропущена "u"). Функция существует в коде staging модуля.

**2. Тип интервала:** percentile (когда `studentized=False`). Функция имеет параметр `studentized=True` по умолчанию (studentized режим) и `studentized=False` (percentile режим, использует `beta_sub` напрямую без студентизации). COMPUTATION_MATRIX §3.2 заголовок указывает "percentile методы", что соответствует `studentized=False`. Тип процедуры установлен не по имени строки, а по коду функции + метке "percentile" в COMPUTATION_MATRIX.

**3. Значение block length и его смысл:** b=11 в COMPUTATION_MATRIX. Это **не каноничная длина блока для subsampling** — preregistration v1.4.0-AC11 §2 эл.8 требует b=6 (floor(300^(1/3))). b=11 — это block_len для block_bootstrap / block_wild_bootstrap / stationary_bootstrap (p=1/11), а не для subsampling. Код функции по умолчанию вычисляет `max(2, int(round(n ** (1.0 / 3.0))))` = 7 для n=300 (subsamping_ci_samples) или `math.floor` = 6 (subsamping_studentized_ci_samples, строка 1325). b=11 — неканоничная конфигурация.

**4. Параметры процедуры:** `block_len=11`, `studentized=False`, `seed` (validation seed), `n_subsample`, `batch_size=100`.

**5. Входной DGP:** AC-N12 (также AC-N1, AC-P10 × 0.2 — зафиксировано в COMPUTATION_MATRIX §3.2).

**6. Seed:** 2026112502 / 2026112503 (validation seeds, согласно заголовку COMPUTATION_MATRIX §3.2 "deterministic, seed 2026112502/2026112503").

**7. Результат:** 1.0000 / 1.0000 / 1.0000 (over-conservative, FAIL на всех трёх уровнях) для AC-N12, AC-N1, AC-P10 × 0.2.

**8. Соответствие названию в COMPUTATION_MATRIX:** COMPUTATION_MATRIX §3.2 выводит "subsampling_percentile (b=11)" — соответствует вызову `subsamping_ci_samples(studentized=False, block_len=11)`.

**Классификация:** НЕ UNRESOLVED PROVENANCE — функция и конфигурация устанавливаются из исходного кода + COMPUTATION_MATRIX. Однако b=11 неканонично для subsampling (должно быть b=6), и результаты относятся к staging (детерминированные, percentile методы), а не к confirmatory вычислениям под v1.4.0-AC11.

---

## 8. FINAL DOCUMENTATION AUTHORIZATION MATRIX

| Document | Finding | Proven severity | Proposed minimum action | Frozen/history constraint | Owner approval |
|---|---|---|---|---|---|
| v1.4.0-AC11 preregistration (`AC11_PREREGISTRATION_V1_4_0_AC11.md`) | NO CHANGE REQUIRED | — | None (FROZEN) | FROZEN, SHA-256 `F79AFAF6…`, не редактировать | — |
| §5.3 preregistration | DOCUMENTATION AMBIGUITY | Medium | Уточнить трактовку: "no VALID/passing CI coverage on AC-N12/AC-P10" вместо буквального "no CI coverage computed" | Не редактировать v1.4.0-AC11; уточнение отдельно | Требует уточнения (не правки фрознена) |
| COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) | UNRESOLVED PROVENANCE | Medium | Пометить как provenance TBD / другой запуск; не объединять с validation_B primary | История не перезаписывать | Требует уточнения происхождения |
| validation_B AC-N12.json (0.8691/0.9268/0.9799, seed 2026112503) | NO CHANGE REQUIRED | — | Сохранить как первичный артефакт | Первичный файл, не менять | — |
| Отчёты, называющие 2026112703 "Confirmatory A"/"fresh"/"independent" | CONFIRMED FACTUAL ERROR | High | Исправить формулировку: 2026112703 = CONSUMED partial Series A под v1.1.1-AC11; Confirmatory A = 555774268 | Исторические отчёты не перезаписывать; исправление только в новых документах | Требует исправления |
| Subsampling_percentile (b=11) в COMPUTATION_MATRIX | DIFFERENT EXPERIMENTS / NOT AN ERROR | Low | Пометить как staging результат с неканоничной b=11 (должно быть b=6); неconfirmatory | Не менять | — |
| Owner decisions log D1–D9 | NO CHANGE REQUIRED | — | Сохранить как есть | Append-only, не редактировать | — |
| Deferral record 20261127 | NO CHANGE REQUIRED | — | Сохранить как есть | Append-only, не редактировать | — |

**Frozen constraint:** v1.4.0-AC11 не редактировать. Исторические отчёты не перезаписывать. Новых документов не создавать. Существующие не редактировать.

---

## 9. REMAINING UNRESOLVED FACTS

1. **COMPUTATION_MATRIX §3.2 provenance:** значения 0.8747/0.9310/0.9793 не прослеживаются к какому-либо первичному артефакту (не совпадают с validation_A seed 2026112502, validation_B seed 2026112503, profit_discovery archive seed 2026112320, part4 staging seed 2026112202). Нет манифеста, SHA-256, generation timestamp, source artifact path.
2. **Empirical size-validity (Axis 2) для большинства методов×DGPs:** первичные файлы validation_A/validation_B содержат Type I error (rejects/denominator) для всех методов, но проверено только AC-N12 для hac_fixed-lag (`size_valid:false`, `inapplicable:true`). Остальные method×DGP пары не проверены из первичных файлов в рамках этого аудита.
3. **hac_fixed_lag CI coverage на AC-N12:** вычислено (0.8691/0.9268/0.9799 val_B; 0.8735/0.9297/0.9784 val_A), но метод помечен `inapplicable`. Противоречие с буквальным §5.3 "No CI coverage computed" не разрешено протоколом (остаётся DOCUMENTATION AMBIGUITY).
4. **Independent self-audit (условие #6):** не выполнено для confirmatory под v1.4.0-AC11 (нет completed confirmatory для аудита).

---

## 10. READ-ONLY INTEGRITY CONFIRMATION

Подтверждаю, что в ходе этого аудита:
- Никакого кода не изменено.
- Никаких экспериментов не запущено.
- Никаких вычислений CI coverage не проведено.
- Никаких семян не сгенерировано и не израсходовано.
- Protected Holdout не открыт.
- Confirmatory execution не запускалось и не возобновлялось.
- STOP/Gate/HoldoutGuard/Research Status не изменены.
- Preregistration v1.4.0-AC11 не редактировался (FROZEN, SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`).
- Release Lock и манифесты не изменены.
- Git изменений не внесено.
- Документация не редактировалась.
- Новых файлов не создано.

Все утверждения основаны на первичных файлах в `D:\ft_userdata` с указанием путей, разделов/строк и SHA-256 где применимо.

**Итоговый статус:** AC-11 = **NOT COMPLETE** (4 из 9 условий §16 SATISFIED, 5 NOT SATISFIED; Confirmatory A+B не выполнены; governance precondition не выполнены).
