# AC-11 PASS RECOVERY & COMPLETION FEASIBILITY PLAN

**Проект:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Дата:** 03.12.2026  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; `user_data/autonomous_stop.txt` = STOP; holdout закрыт  
**Статус документа:** ПЛАНИРОВАНИЕ и FORENSIC ANALYSIS. Никаких confirmatory действий не выполняется. Никаких изменений кода, preregistration, семян, статусов не вносится.

---

## 0. EXECUTIVE SUMMARY

AC-11 остаётся **NOT COMPLETE** по протоколу v1.4.0-AC11. Из девяти условий §16 выполнено 4 (#4, #5, #8, #9), не выполнено 5 (#1, #2, #3, #6, #7). Confirmatory A (seed `555774268`) и Confirmatory B (seed `2026112704`) не запущены.

Reading B (D3/D3') принят владельцем и остаётся в силе: AC-N12 и AC-P10 — документированные статистические блокеры, CI coverage для них не вычисляется, AC-11 может завершиться с задокументированным блоком, не форсируя PASS. Reading B **не является** отказом от цели PASS — он определяет границу того, что можно считать выполнимым при n=300.

**Главный вывод:** исходный PASS по §16 **достижим в princípio** при условии:
1. Reading B остаётся неприкосновенным (AC-N12/AC-P10 исключены из coverage要求);
2. Subsamping家族 документирован как blocker (не требуется для §16 эл.1 и эл.7, которые требуют только HAC + bootstrap + wild-bootstrap);
3. HAC, bootstrap и wild-bootstrap семьи каждая получают ≥1 passing method×DGP комбинацию (условие #7) — это **не гарантировано** существующими данными (известно только, что block_bootstrap проходит на AC-N1; статус HAC и wild-bootstrap на остальных DGPs неизвестен, так как CI coverage для этих семей никогда не вычислялось в оригинальной валидации);
4. Все governance предусловия (§20 preregistration, D1–D13, E.1–E.11, S-01/DEFECT-023) устранены владельцем.

Если любая из семей HAC, bootstrap, wild-bootstrap не имеет ни одной passing комбинации после выполнения confirmatory, condition #7 не может быть удовлетворен, и PASS становится **недостижимым без изменения протокола**.

---

## 1. ВСЕ 9 УСЛОВИЙ §16 С ТОЧНЫМИ КРИТЕРИЯМИ

Источник первичный: `AC11_PREREGISTRATION_V1_4_0_AC11.md`, §16 (строки 285–311), дата 2026-11-29, SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`.

### Условие #1 — CI coverage computed for HAC AND bootstrap AND wild-bootstrap

**Буквальная формулировка (§16, п.1):**
> "CI coverage computed for HAC AND bootstrap AND wild-bootstrap on all size-valid DGPs with constant β₁ (except AC-P9 descriptive), per §6 matrix"

**Точный критерий PASS:**
- Вычислено empirical CI coverage (covered / total, n_rep = 10 000) для каждой пары method×DGP из §6 матрицы, где метод относится к семействам HAC, bootstrap или wild-bootstrap, DGP — size-valid с constant β₁, за исключением AC-P9 (descriptive) и за исключением AC-N12/AC-P10 (Reading B блокеры, покрытие не вычисляется);
- Вычислено в обеих confirmatory сериях: A (seed `555774268`) и B (seed `2026112704`);
- Все три уровня доверия: 90%, 95%, 99%;
- Invalid CI (NaN/Inf границы, lo > hi) считаются non-covered (включаются в знаменатель);
- Метод с NaN для >50% репликаций на DGP → stop condition, method×DGP marked FAILED;
- Missing replicate-level results → NOT TESTED, никогда не сообщаются как PASS.

**Необходимые методы:** 3 HAC (hac_fixed_lag, hac_andrews, hac_prewhiten) + 9 bootstrap/wild-bootstrap/subsampling, но §16 эл.1 требует coverage для HAC AND bootstrap AND wild-bootstrap. Subsamping — blocker D5, не входит в обязательный перечень §16 эл.1.

**Необходимые DGP:** все size-valid DGPs с constant β₁ (отрицательные AC-N1…N11 за исключением AC-N12 по Reading B; положительные AC-P1…P8 × {0.10, 0.20, 0.40} за исключением AC-P9 descriptive и AC-P10 по Reading B). Точный состав size-valid DGPs определяется Validation A/B (Type I error ∈ [0.0457, 0.0543]) — §2 эл.16.

**Требуемые CI levels:** 90%, 95%, 99% (§2 эл.11).

**MC acceptance bands (§2 эл.13):** 90%=[0.8941, 0.9059]; 95%=[0.9457, 0.9543]; 99%=[0.9880, 0.9920] (при n_rep = 10 000; неокруглённые границы в коде: [0.89412, 0.90588] и т.д.).

**Требуемые серии и семена:** Confirmatory A (seed `555774268`, NEW, fresh, через `secrets`) + Confirmatory B (seed `2026112704`, RESERVED, UNUSED). Две независимые серии, neither substitutes for the other (§2 эл.19).

**Требования к независимой проверке:** Independent self-audit (условие #6) подтверждает корректность реализации CI coverage; внешний critic signoff (D9) на preregistration и на результаты.

**Governance preconditions (§20):** Research Status lifted from PAUSED; `autonomous_stop.txt` addressed; `can_run_confirmatory = ALLOW`; critic signoff = APPROVED; preregistration SHA-256 recorded; canonical code RC2 designated; seed allocation resolved.

**Имеющиеся подтверждения:** Никаких. CI coverage для bootstrap/wild-bootstrap/subsampling никогда не вычислялось в Validation A/B (~700 единиц MISSING). hac_fixed_lag вычислен на всех 42 DGPs в обеих валидациях, но FAIL на большинстве.

**Недостающие доказательства:** Весь объём confirmatory CI coverage (608 method×DGP пар × 3 уровня = ~1824 уровней доверия across both series) не выполнен.

---

### Условие #2 — All three confidence levels within MC CI of nominal

**Буквальная формулировка (§16, п.2):**
> "All three confidence levels within MC CI of nominal for each passing method×DGP"

**Точный критерий PASS:** Для каждой method×DGP пары, которая считается passing, observed coverage на всех трёх уровнях (90/95/99) должно лежать внутри соответствующих MC CI acceptance bands. Если любой уровень вне полосы — пара FAIL, не форсируется в PASS.

**Необходимые методы и DGP:** те же, что в условии #1 (HAC + bootstrap + wild-bootstrap на size-valid DGPs, кроме AC-P9, AC-N12, AC-P10).

**Требуемые CI levels:** 90%, 95%, 99% — все три должны быть в полосе для passing пары.

**MC acceptance bands:** те же, что в условии #1.

**Требуемые серии и семена:** Confirmatory A + B.

**Требования к независимой проверке:** Self-audit + critic review.

**Governance preconditions:** те же, что условие #1.

**Имеющиеся подтверждения:** Нет. Ни одна bootstrap/wild-bootstrap/subsampling пара не имеет подтверждённого CI coverage. hac_fixed_lag имеет coverage на всех DGPs, но проходит все три уровня только на AC-N4 (0.8947/0.9462/0.9885 — validation_A) и AC-N11 (0.8995/0.9472/0.9892 — validation_A); на остальных 10 DGPs — FAIL на каком-то уровне.

**Недостающие доказательства:** Весь confirmatory объём.

---

### Условие #3 — Both Confirmatory A and Confirmatory B computed

**Буквальная формулировка (§16, п.3):**
> "Both Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed — two independent series"

**Точный критерий PASS:** Обе confirmatory серии полностью вычислены (все 304 method×DGP пары каждая) с использованием указанных семян. Seed `555774268` — Series A; seed `2026112704` — Series B. Никакая серия не заменяет другую (§2 эл.19).

**Необходимые методы и DGP:** 12 методов × применимые DGPs = 304 вычисления на серию (243 bootstrap/wild/subsampling + 61 HAC).

**Требуемые CI levels:** 90%, 95%, 99%.

**MC acceptance bands:** применяются к coverage результатам.

**Требуемые серии и семена:** Series A = seed `555774268` (NEW, fresh, НЕ использован); Series B = seed `2026112704` (RESERVED, UNUSED). Seed `2026112703` — CONSUMED, использование запрещено (§2 эл.14, §11, §12).

**Требования к независимой проверке:** Provenance валидация (seed, source hash, preregistration hash, task manifest hash, config) при запуске и resume (§13).

**Governance preconditions:** все §20 предусловия + D6 (seed allocation) + D7 (SHA-256) + D8 (conditional authorization) + D9 (critic signoff).

**Имеющиеся подтверждения:** Seed `555774268` выделен через `secrets` (OS crypto), collision-free, задокументирован в `AC11_SEED_HISTORY.md`. Seed `2026112704` зарезервирован, не использован. Но ни одна серия не вычислена confirmatory-под v1.4.0-AC11.

**Недостающие доказательства:** Полное выполнение Series A (304/304) и Series B (304/304) с fresh семенами.

---

### Условие #4 — Methods and parameters fixed BEFORE confirmatory calculation

**Буквальная формулировка (§16, п.4):**
> "Methods and parameters fixed in this preregistration BEFORE confirmatory calculation"

**Точный критерий PASS:** Методы и параметры зафиксированы в preregistration до любого confirmatory вычисления под этой версией.

**Статус: SATISFIED** (подтверждено в AC11_FINAL_CONTRADICTION_ADJUDICATION_REPORT.md §2).

**Доказательство:** v1.4.0-AC11 заморожен 2026-11-29 (до любого confirmatory под этой версией); SHA-256 зафиксирован в `AC11_PREREGISTRATION_SHA256.txt`; фиксация предшествовала любым confirmatory вычислениям под v1.4.0-AC11.

**Не требует:** завершённых confirmatory вычислений. Проверяет только порядок (fixation before calculation).

---

### Условие #5 — SHA-256 of preregistration fixed BEFORE confirmatory calculations

**Буквальная формулировка (§16, п.5):**
> "SHA-256 of this preregistration fixed BEFORE confirmatory calculations (§14)"

**Точный критерий PASS:** SHA-256 документа preregistration вычислен и записан до любых confirmatory вычислений.

**Статус: SATISFIED** (SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` зафиксирован 2026-11-29 до confirmatory).

**Доказательство:** `AC11_PREREGISTRATION_SHA256.txt` line 7; §20 табл. (SHA-256 recorded = DONE); §14 стр. 268.

---

### Условие #6 — Independent self-audit confirms implementation correctness

**Буквальная формулировка (§16, п.6):**
> "Independent self-audit confirms implementation correctness"

**Точный критерий PASS:** Выполнен независимый self-audit, подтверждающий корректность реализации CI coverage процедур, MC интервалов, применимости DGP, семян, provenance.

**Статус: NOT SATISFIED.** Требует completed confirmatory вычислений для аудита. Существующие self-audit документы относятся к development коду, не к confirmatory под v1.4.0-AC11.

**Необходимые методы:** все 12 методов, реализованные в коде CI coverage.

**Необходимые DGP:** все size-valid DGPs из confirmatory объёма.

**Требования к независимой проверке:** Self-audit должен быть независимым (не тот же агент, который выполнил вычисления).

**Governance preconditions:** требует completed confirmatory + critic signoff.

**Имеющиеся подтверждения:** Нет completed confirmatory под v1.4.0-AC11 для аудита.

**Недостающие доказательства:** Self-audit отчёт после выполнения Confirmatory A+B.

---

### Условие #7 — HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP

**Буквальная формулировка (§16, п.7):**
> "HAC, bootstrap, wild-bootstrap families each have ≥1 passing method×DGP combination"

**Точный критерий PASS:** Каждая из трёх семейств (HAC, bootstrap, wild-bootstrap) имеет хотя бы одну method×DGP пару, которая проходит все три уровня доверия (90/95/99) внутри MC CI на size-valid DGP.

**Конъюнкция между семействами, дизъюнкция внутри каждого:** достаточно ≥1 passing в каждой семье.

**Необходимые методы:**
- HAC family: hac_fixed_lag, hac_andrews, hac_prewhiten
- Bootstrap family: block_bootstrap_studentized, stationary_bootstrap_studentized
- Wild-bootstrap family: wild_bootstrap_studentized_rademacher, wild_bootstrap_studentized_mammen
(Subsamping family — blocker D5, не требуется для эл.7)

**Требуемые DGP:** size-valid DGPs (кроме AC-N12/AC-P10 по Reading B, кроме AC-P9 descriptive).

**Требуемые CI levels:** 90%, 95%, 99% — все три для passing пары.

**MC acceptance bands:** те же.

**Требуемые серии и семена:** Confirmatory A + B.

**Критический научный риск:** Статус passing комбинаций для HAC и wild-bootstrap **неизвестен**. Существующие данные:
- HAC: hac_fixed_lag FAIL на всех 12 null DGPs в validation_A (только AC-N4 и AC-N11 проходят все три уровня — см. DGP_COVERAGE_GAPS §3.1). Статус hac_andrews, hac_prewhiten — NEVER computed (0 из применимых DGPs протестировано).
- Bootstrap: block_bootstrap_studentized PASS на AC-N1 в staging (0.8950/0.9465/0.9884 — все три уровня). Статус stationary_bootstrap — NEVER computed.
- Wild-bootstrap: wild_bootstrap_studentized_rademacher FAIL на AC-N1 в staging (undercovers). Статус wild_bootstrap_studentized_mammen, dependent_wild_bootstrap_* — NEVER computed на большинстве DGPs.

Если после выполнения confirmatory любая семья не имеет ни одной passing комбинации, condition #7 не удовлетворяется и PASS **недостижим без изменения протокола**.

---

### Условие #8 — Genuine failures documented as blockers

**Буквальная формулировка (§16, п.8):**
> "Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS"

**Точный критерий PASS:** Subsamping семейство и AC-N12/AC-P10 документированы как genuine blockers с доказательствами; никакой метод не принуждается к PASS где teoria не поддерживает применимость.

**Статус: SATISFIED** (D3 Reading B, D5 документированные блокеры, §5 preregistration).

**Доказательство:** §4 "Reading B is adopted"; §5.2 subsampling blocker; §5.3 AC-N12/AC-P10 blocker; D3, D5 в owner decisions log.

---

### Условие #9 — Reading B selection recorded and honored

**Буквальная формулировка (§16, п.9):**
> "The Reading B selection for AC-N12/AC-P10 is recorded and honored"

**Точный критерий PASS:** Reading B зафиксировано в preregistration §4 и соблюдено: AC-N12/AC-P10 не вычисляются, не форсируются в PASS.

**Статус: SATISFIED** (D3/D3' подтверждены, §4 preregistration).

**Доказательство:** §4 строки 129–141; D3 в owner decisions log; D3' в `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` (Reading B confirmed, unchanged).

---

### Итоговая таблица условий §16

| № | Condition | Статус | Требует confirmatory вычислений? | Требует owner решения? |
|---|-----------|--------|----------------------------------|------------------------|
| 1 | CI coverage HAC+bootstrap+wild-bootstrap на всех size-valid DGPs | NOT SATISFIED | Да (608 пар × 2 серии) | Да (D1–D13, S-01) |
| 2 | Все три уровня в MC CI для каждой passing пары | NOT SATISFIED | Да | Да (E.6a–E.6d) |
| 3 | Confirmatory A + B computed (две независимые серии) | NOT SATISFIED | Да (608 пар всего) | Да (D6–D12) |
| 4 | Методы и параметры зафиксированы ДО confirmatory | SATISFIED | Нет | Нет (уже DONE) |
| 5 | SHA-256 preregistration зафиксирован ДО confirmatory | SATISFIED | Нет | Нет (уже DONE) |
| 6 | Independent self-audit подтверждает корректность | NOT SATISFIED | Да (требует completed confirmatory) | Да (critic signoff) |
| 7 | HAC, bootstrap, wild-bootstrap каждая ≥1 passing комбинация | NOT SATISFIED | Да (результат не гарантирован) | Да (S-01/DEFECT-023) |
| 8 | Genuine failures (subsamping, AC-N12/AC-P10) Dokumentiert | SATISFIED | Нет | Нет (уже DONE, D3/D5) |
| 9 | Reading B зафиксировано и соблюдается | SATISFIED | Нет | Нет (уже DONE, D3/D3') |

**Tally:** SATISFIED = 4 (#4, #5, #8, #9); NOT SATISFIED = 5 (#1, #2, #3, #6, #7).

---

## 2. EVIDENCE MATRIX

| Evidence item | Path | Status | Creditable for AC-11? | Notes |
|---------------|------|--------|----------------------|-------|
| Preregistration v1.4.0-AC11 | `research_staging\AC11_FINAL_EXECUTION_PACKAGE\AC11_PREREGISTRATION_V1_4_0_AC11.md` | FROZEN, SHA-256 `F79AFAF6…` | Yes (normative basis) | §16 conditions, §4 Reading B, §5 blockers, §6 matrix, §20 governance |
| Owner Decisions Log D1–D9 | `AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\02_governance\AC11_OWNER_DECISIONS_LOG.md` | DONE (D1–D9 recorded) | Yes | D3 Reading B, D6 seeds, D7 SHA-256, D9 critic pending |
| Owner Decision Memo (D3') | `AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISION_MEMO.md` | Reading B confirmed unchanged | Yes | Confirms D3 |
| Owner Trust Root Briefing E.1–E.11 | `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` | PENDING (all 11 decisions) | No (decisions not made) | S-01/DEFECT-023 open items E.6a–E.6d |
| Validation A (Type I/power/multiple testing) | `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\` | COMPLETED, VERIFIED_VALID | Yes (for Type I/power only) | Seed 2026112502, 42 per-DGP files, NOT for CI coverage |
| Validation B (Type I/power/multiple testing) | `...\validation_B\` | COMPLETED, VERIFIED_VALID | Yes (for Type I/power only) | Seed 2026112503, 42 per-DGP files, NOT for CI coverage |
| Clean-room reproduction | `...\CLEAN_ROOM_REPRO\` | COMPLETED (128/128 match) | Yes | Confirms Validation A reproducibility |
| D-5 capability matrix | `AC_FINAL_ACCEPTANCE.md` §5 | CONFIRMED (12/12 null DGPs ≥1 size-valid method) | Yes | Type I error gate only |
| hac_fixed_lag CI coverage (Val A) | `validation_A\dgp_AC-*.json` | COMPUTED, FAIL on most DGPs | No (not confirmatory, fails acceptance) | 0.8735/0.9297/0.9784 on AC-N12 (all FAIL) |
| hac_fixed_lag CI coverage (Val B) | `validation_B\dgp_AC-*.json` | COMPUTED, FAIL on most DGPs | No | 0.8691/0.9268/0.9799 on AC-N12 (all FAIL) |
| hac_fixed_lag on AC-P10 β₁=0.4 (Val A/B) | `validation_A/B\dgp_AC-P10_beta1_0.4.json` | COMPUTED, FAIL all levels | No | Reading B blocker |
| Confirmatory A checkpoint (26/304, seed 2026112703) | `...\AC11_CI_COVERAGE_STAGING\code\results\ci_coverage_confirmatory_confirm_a_checkpoint.json` | PARTIAL, NOT CREDITABLE | No | b=7≠b=6, seed consumed, code v1.1.1-AC11 |
| Confirmatory A execution log | `...\confirmatory_run.log` SHA-256 `214019E5…` | PARTIAL | No | Last entry: AC-N4 DWB_rad cov95=0.9455 FAIL |
| Confirmatory B | Does not exist | NOT STARTED | No | Seed 2026112704 reserved, unused |
| Bootstrap/wild/bootstrap/subsampling CI coverage (Val A+B) | — | MISSING (~700 units) | No | Never computed in original validation |
| Staging focused tests (AC11_CI_COVERAGE_STAGING) | `stats_ac_ci.py` / `runner_ac_ci.py` | Exploratory, NOT confirmatory | No | block_bs PASS on AC-N1; wild_bs FAIL on AC-N1; subsampling 100% over-conservative |
| COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) | `AC11_COMPUTATION_MATRIX.md` | UNRESOLVED PROVENANCE | No | Does not match any primary artifact |
| Subsampling_percentile (b=11) → 1.0000/1.0000/1.0000 | `AC11_COMPUTATION_MATRIX.md` §3.2 | UNRESOLVED PROVENANCE | No | No primary JSON artifact; b=11 non-canonical (b=6 required) |
| Independent critic review Stage 1 | `AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | NOT APPROVED | No | SHA-256 mismatch on draft artifact; multiple open issues |
| Multiple Testing Open Decision | `AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | OPEN | No | δ not selected; false acceptance ~61% per cell |
| DGP Coverage Gaps | `AC11_DGP_COVERAGE_GAPS.md` | Analysis only | No | 97 of 102 null method×DGP combos not tested |
| Seed history | `AC11_SEED_HISTORY.md` | Documented | Yes | 555774268 allocated via `secrets`, collision-free |
| Deferral record | `user_data\AC11_DEFERRAL_EVIDENCE_20261127\AC11_DEFERRAL_RECORD_20261127.md` | DEFERRED, RESUMABLE | Yes | 26/304 Series A under v1.1.1-AC11, b=7 |

---

## 3. СПИСОК ЗАЧЁТНЫХ И НЕЗАЧЁТНЫХ РЕЗУЛЬТАТОВ

### Зачётные (creditable) результаты

| Единица | Статус | Можно зачесть под §16? | Причина |
|---------|--------|----------------------|---------|
| Validation A (Type I error, power, multiple testing, 42 DGPs, seed 2026112502) | VERIFIED_VALID | Да — для условий, не требующих CI coverage | Тип I ошибка, power, multiple testing завершены и верифицированы |
| Validation B (Type I error, power, multiple testing, 42 DGPs, seed 2026112503) | VERIFIED_VALID | Да — для условий, не требующих CI coverage | То же самое |
| Clean-room reproduction (128/128) | COMPLETED | Да — подтверждает валидность Validation A | Unabhängige репродукция |
| D-5 capability matrix (12/12 null DGPs ≥1 size-valid method) | CONFIRMED | Да — size-validity gate (§2 эл.16) | Каждый null DGP имеет ≥1 size-valid метод |
| Preregistration v1.4.0-AC11 fixation (SHA-256) | DONE | Да — условия #4, #5 | Зафиксировано до confirmatory |
| Reading B (D3/D3') | DONE | Да — условия #8, #9 | Документировано в prereg §4, owner log |
| Seed allocation (555774268 A / 2026112704 B) | DONE | Да — условия #3 (потребуется при выполнении) | Fresh seeds, collision-free, не израсходованы |
| Canonical code RC2 (D1) | DONE | Да — provenance (§13, §14) | Манифест хешей записан |

### Незачётные (non-creditable) результаты

| Единица | Статус | Причина не-зачёта |
|---------|--------|-------------------|
| 26 вычислений Confirmatory A (seed 2026112703, b=7) | PARTIAL / NOT CREDITABLE | b=7≠b=6 (v1.3.0-AC11 §2 эл.8); seed частично израсходовано; версия кода v1.1.1-AC11 ≠ v1.3.0-AC11; без comp_seed |
| 278 оставшихся вычислений Confirmatory A | NOT EXECUTED | Не выполнены |
| 304 вычисления Confirmatory B (seed 2026112704) | NOT STARTED | Чекпоинт не существует; серия не запускалась |
| Bootstrap CI coverage (Validation A+B) | MISSING | Никогда не вычислялось (только p-values) |
| Wild-bootstrap CI coverage (Validation A+B) | MISSING | Никогда не вычислялось |
| Subsamping CI coverage (Validation A+B) | MISSING | Никогда не вычислялось |
| hac_fixed_lag CI coverage на большинстве DGPs | VERIFIED_INVALID (FAIL) | Вычислено, но FAIL на 90%/95%/99% уровнях |
| hac_fixed_lag CI coverage на AC-N12 | VERIFIED_INVALID (FAIL) | 0.8735/0.9297/0.9784 (Val A), 0.8691/0.9268/0.9799 (Val B) — все уровни FAIL MC CI |
| Staging focused tests (block_bs AC-N1 PASS, wild_bs AC-N1 FAIL, subsampling 100% over-conservative) | EXPLORATORY / NOT CONFIRMATORY | 1-2 DGP только; INSUFFICIENT EVIDENCE для общих выводов |
| COMPUTATION_MATRIX §3.2 (0.8747/0.9310/0.9793) | UNRESOLVED PROVENANCE | Не совпадает ни с одним первичным артефактом |
| Subsampling_percentile (b=11) → 1.0000/1.0000/1.0000 | UNRESOLVED PROVENANCE | Нет первичного JSON артефакта; b=11 неканонично |

### Разработка vs Staging vs Confirmatory

| Категория | Примеры | Можно использовать для §16 PASS? |
|-----------|---------|----------------------------------|
| Development (исследование процедур) | Staging focused tests, percentile bootstrap, subsampling b=11 | Нет — exploratory только |
| Calibration (подтверждение параметров) | b=6, n_bootstrap=2000 на отдельных данных | Нет — параметры зафиксированы ДО confirmatory |
| Staging (промежуточные вычисления) | 26 вычислений Confirmatory A под b=7 | Нет — не канонично, seed израсходован, код несоответствует |
| Confirmatory A (seed 555774268, b=6) | Не выполнено | Да — при выполнении с fresh семенем, b=6, код RC2 |
| Confirmatory B (seed 2026112704, b=6) | Не начато | Да — при выполнении с reserved семенем, b=6, код RC2 |

---

## 4. НАУЧНЫЕ БЛОКЕРЫ

### Блокер 1: Subsamping семейство — не может быть выполнено при n=300

**Конкретная причина:** При n=300 ни одна длина блока b не обеспечивает coverage внутри MC CI при всех трёх уровнях на всех DGPs. Протестировано b=4–30. На AC-N6, AC-N8, AC-N12 не работает ни один b на любом уровне. Корневая причина — конечно-выборочное ограничение: b должно →∞ и b/n → 0, но при n=300 жизнеспособный диапазон b очень узок и зависит от DGP.

**Первичное доказательство:** `AC11_PREREGISTRATION_V1_4_0_AC11.md` §5.2; `AC11_DGP_COVERAGE_GAPS.md` §4.1; staging evidence: subsampling percentile 1.0000/1.0000/1.0000 (100% over-conservative) на AC-N1, AC-N12, AC-P10.

**Можно ли устранить без изменения протокола:** Нет. Это genuine statistical limitation, не дефект кода. Не может быть устранена изменениями кода или дополнительными вычислениями при зафиксированном n=300.

**Потребуются ли новые эксперименты:** Нет — дополнительные вычисления не исправят фундаментальное ограничение.

**Научные риски при устранении:** Нет устранения возможно. Риск — если владелец потребует зачета subsampling для condition #1 или #7, это недопустимо (subsamping не входит в §16 эл.1 и эл.7 как обязательная семья).

**Что произойдёт, если устранение невозможно:** Subsamping остаётся документированным блоком (D5). Condition #1 и #7 требуют только HAC + bootstrap + wild-bootstrap. Subsamping не блокирует COMPLETED (§16 эл.8).

### Блокер 2: AC-N12 — нет CI метода с валидным покрытием при n=300

**Конкретная причина:** Комбинация AR(1) в x (ρ=0.5) + AR(1) в ошибках (ρ=0.3) + x-зависимая гетероскедастичность + t(5) инновации при n=300 превышает конечно-выборочную способность всех протестированных CI методов. Протестировано 10+ методов: hac_fixed_lag (0.8735/0.9297/0.9784 — все FAIL), hac_andrews (0.8754/0.9302/0.9802 — все FAIL), hac_prewhiten (overcoverage), block_bootstrap (~0.77/0.84/0.93 — catastrophic under), block_wild (0.7008/0.7856/0.8908 — catastrophic), subsampling (никакой b не работает), sieve_bootstrap_ar1 (0.8935/0.9397/0.9847 — closest, но все 3 уровня FAIL), self-normalized CI (0.8330/0.8982/0.9712 — все FAIL).

**Первичное доказательство:** `AC11_PREREGISTRATION_V1_4_0_AC11.md` §5.3; `AC11_DGP_COVERAGE_GAPS.md` §3.1 (AC-N12: 0.8735/0.9297/0.9784, все FAIL); `AC11_BLOCKER_RESOLUTION_FINDINGS.md` §3.

**Можно ли устранить без изменения протокола:** Нет. Reading B (D3) документирует это как genuine blocker. Нет метода с валидным покрытием на AC-N12 при n=300.

**Потребуются ли новые эксперименты:** Нет — подтверждено, что ни один метод не проходит. Новые вычисления не изменят этот факт.

**Научные риски:** Reading B исключает AC-N12/AC-P10 из coverage要求. Если владелец решит пересмотреть Reading B (Reading A), AC-11 становится невыполнимым при n=300 без redesign (увеличение n или другой подход к инференсу — вне preregistration).

**Что произойдёт, если устранение невозможно:** AC-N12/AC-P10 остаются блоками. AC-11 может завершиться с документированным блоком (Reading B). Conditions #1, #2, #7 применяются только к size-valid DGPs, исключая AC-N12/AC-P10.

### Блокер 3: S-01 / DEFECT-023 — фиксированная MC полоса не контролирует false acceptance

**Конкретная причина:** Правило "coverage внутри фиксированной MC полосы" — это failure-to-reject H₀: p = nominal, а не доказательство эквивалентности. False acceptance probability ≈ 61% для одной ячейки на уровне 90% при истинном p = 0.895 (отклонение 0.5 п.п. от номинала). Семейное правило (дизъюнкция внутри familie, конъюнкция между familie) усиливает риск: с 153 compute cells на серию вероятность хотя бы одного ложного прохождения существенна. Holm-Bonferroni из v1.1.0-FIXED §13 применяется к Validation A/B detection family, его применимость к AC-11 CI-coverage acceptance family **not established and not silently imported** (v1.4.0-AC11 §10).

**Первичное доказательство:** `AC11_MULTIPLE_TESTING_OPEN_DECISION.md` §1–3; `AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` §4.2; `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` E.6a–E.6d.

**Можно ли устранить без изменения протокола:** Частично. Condition #2 (все три уровня в MC CI) может быть выполнен технически (coverage в полосе), но claim-bearing интерпретация требует контроля false acceptance. Варианты: A (descriptive-only — не поддерживает claim-bearing PASS), B (TOST + FWER, требует δ), C (simultaneous bands, требует δ).

**Потребуются ли новые эксперименты:** Нет для варианта A (только owner decision принять остаточный риск). Да для вариантов B/C (требует нового кода TOST/FWER, новой preregistration, повторного critic review).

**Научные риски:** Variante A оставляет неконтролируемое false acceptance — не может служить основанием для claim-bearing AC-11 COMPLETED. Variante B/C требуют δ без научного обоснования в существующих документах ("No such margin exists").

**Что произойдёт, если устранение невозможно:** Если владелец выберет вариант A (descriptive-only), condition #2 формально может быть выполнен (coverage в полосе), но claim-bearing вывод невозможен. Если варианты B/C не реализованы (нет δ), claim-bearing PASS недостижим.

### Блокер 4: Статус passing комбинаций для HAC и wild-bootstrap семей неизвестен

**Конкретная причина:** CI coverage для bootstrap/wild-bootstrap семей никогда не вычислялось в оригинальной Validation A/B. Существующие данные ограничены:
- HAC: hac_fixed_lag проходит все три уровня только на AC-N4 и AC-N11 (validation_A). Статус hac_andrews, hac_prewhiten — NEVER computed.
- Bootstrap: block_bootstrap PASS на AC-N1 (staging). Статус stationary_bootstrap — NEVER computed.
- Wild-bootstrap: wild_bootstrap_rademacher FAIL на AC-N1, AC-N4 (staging). Статус остальных wild-bootstrap/DWB — NEVER computed на большинстве DGPs.

**Первичное доказательство:** `AC11_DGP_COVERAGE_GAPS.md` §4.1–4.2 (97 из 102 применимых null комбинаций не протестировано); `AC11_COMPUTATION_MATRIX.md` §2.2 (все bootstrap/wild/subsampling ❌ Нет в Val A/B).

**Можно ли устранить без изменения протокола:** Да — выполнением confirmatory вычислений (608 method×DGP пар × 2 серии). Но результат не гарантирован: если любая семья не получит ≥1 passing комбинации, condition #7 не удовлетворяется.

**Потребуются ли новые эксперименты:** Да — полное выполнение Confirmatory A+B (608 вычислений, ~38–40 часов).

**Научные риски:** После выполнения confirmatory возможен сценарий, где HAC или wild-bootstrap familia не имеет ни одной passing комбинации. В этом случае condition #7 не выполним, и PASS недостижим без изменения протокола (Reading A или изменение критериев).

**Что произойдёт, если устранение невозможно:** PASS по §16 становится недостижимым. Требуется owner решение: принять неполноту (частичный PASS без condition #7 — недопустимо по протоколу) или изменить протокол (требует новой preregistration + critic review).

### Блокер 5: Точный состав claim-bearing семьи F не установлен

**Конкретная причина:** Положительные DGPs: 43–61 cells/серию имеют статус METHOD APPLICABILITY NOT SPECIFIED. Точные значения A, B, C, D не установлены. A_specified=129, B=21, C=18, D=27 — сумма 195 ≠ 238/серию. Нехватка 43 cells/серию. `family_size = 633` — unapproved candidate, не утверждённый владельцем.

**Первичное доказательство:** `AC11_OWNER_DECISION_REQUEST.md` §5.A, §5.B (AC-P10: гипотеза 1 → 9 cells/серию, гипотеза 2 → 18; не разрешено первичными источниками); `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` E.6c.

**Можно ли устранить без изменения протокола:** Требуется independent methodological determination (D1) + owner amendment (D3) для классификации неуказанных cells.

**Потребуются ли новые эксперименты:** Нет — это классификационное решение, не вычисление.

**Научные риски:** Неверное определение F влияет на размер family, контроль múltiльности, интерпретацию condition #7.

**Что произойдёт, если устранение невозможно:** Confirmatory невозможен — неизвестно, какие именно method×DGP пары вычислять.

### Блокер 6: Release Lock и версия кода не выровнены

**Конкретная причина:** Три версии кода претендуют на canonicity (RC1, RC2, RC4). Release lock привязан к RC4-DRAFT, а verify_preregistration_identity требует v1.4.0-AC11 (F79AFAF6…). Оба уровня не могут пройти одновременно для одного файла. Docstring кода всё ещё читает "v1.1.1-AC11" (F-14 OPEN).

**Первичное доказательство:** `AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` §3 (A-2, D-2, D-3); `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFing.md` U6.

**Можно ли устранить без изменения протокола:** Да — техническая ремедиация (утвердить RC2 как canonical, выровнять version pin и хеши манифестов). Не требует変更 preregistration критериев.

**Потребуются ли новые эксперименты:** Нет.

**Научные риски:** Provenance fail-closed на resume — несовместимые чекпоинты отвергаются.

**Что произойдёт, если устранение невозможно:** Confirmatory выполнение невозможно — fail-closed provenance валидация блокирует запуск.

---

## 5. ПОСЛЕДСТВИЯ READING B

### Что Reading B создал (обязательства)

Reading B (D3, 2026-11-29; D3' подтвержден без изменений) устанавливает:

1. **AC-N12 и AC-P10 — документированные статистические блокеры.** Все методы SIZE_INVALID или METHOD_INAPPLICABLE. CI coverage для этих DGPs не вычисляется.
2. **AC-11 может завершиться с задокументированным блоком, не форсируя PASS.** Reading B не делает AC-N12/P10 обязательными для passing.
3. **Не делается утверждения о вседгпном покрытии.** Никакой метод не объявляется непригодным универсально — только ограничение при n=300 для протестированных методов.
4. **D3 не распространяется на subsampling family.** Subsamping — отдельное решение D5.
5. **D3 не распространяется на детекцию/Type I error (D-5 capability matrix).** Разные области.

### Можно ли официально пересмотреть или дополнить решение владельца

**Да, но только владельцем.** Reading B — owner решение (D3), записано в `AC11_OWNER_DECISIONS_LOG.md` (append-only) и в preregistration §4 (FROZEN). Пересмотр требует:

- Нового owner решения (не автономного агента);
- Если меняется само preregistration v1.4.0-AC11 — novas versioned preregistration + повторный critic signoff + новая SHA-256 фиксация;
- Reading A (принуждение AC-N12 к passing) сделал бы AC-11 невыполнимым при n=300 (требует redesign — увеличение n или другой подход — вне preregistration).

**Нельзя:** автономный агент не может изменить Reading B. Historische отчёты не перезаписываются.

### Конкретные owner approvals, необходимые в связи с Reading B

1. **Подтверждение dass Reading B остаётся в силе** (D3/D3' уже приняты — не требуют нового решения, если владелец не хочет пересмотреть);
2. **Принятие subsamping блока как достаточного (D5)** — не требует per-cell waiver, если владелец не пожелает иного (D4);
3. **Решение по S-01/DEFECT-023 (E.6a–E.6d)** — независимо от Reading B, но необходимо для claim-bearing интерпретации condition #2.

### Требуется ли новая preregistration или amendment

- **Нет, если Reading B остаётся и владелец принимает вариант A (descriptive-only)** — v1.4.0-AC11 остаётся FROZEN, изменений не требуется;
- **Да, если владелец выбирает вариант B или C (TOST/FWER/simultaneous bands)** — требуется новая versioned preregistration с δ, процедурой multiplicity control, определённой семьёй F;
- **Да, если владелец хочет пересмотреть Reading B** — требуется новая preregistration (Reading A сделает AC-11 невыполнимым при n=300).

### Условия, которые должны быть выполнены до любых confirmatory calculations

1. Owner решение по S-01 (E.6a) — режим descriptive-only vs claim-bearing;
2. Если claim-bearing: δ (E.6b), процедура multiplicity control (E.6c), состав семьи F (E.6c);
3. Новая versioned preregistration утверждена (E.6d) — если меняются критерии;
4. Independent critic signoff = APPROVED (D9/D8);
5. External trusted timestamp или owner waiver (D11/E.11);
6. `can_run_confirmatory = ALLOW` (D9);
7. Research Status lifted from PAUSED (D10);
8. Fresh семена сгенерированы и зафиксированы (D12);
9. Release bundle выровнен (D13);
10. STOP-файлы остаются STOP (не меняются autonomously);
11. Protected Holdout не открыт.

### STOP/Gate/HoldoutGuard блокировки, являющиеся обязательными

| Блокировка | Текущий статус | Может ли автономный агент снять? |
|------------|---------------|----------------------------------|
| `user_data/autonomous_stop.txt` = STOP | STOP | Нет |
| `user_data/data_acquisition_stop.txt` = STOP | STOP | Нет |
| Research Status = PAUSED | PAUSED | Нет |
| `can_run_confirmatory` = NOT ALLOW | NOT ALLOW | Нет |
| Critic signoff | PENDING (необходим внешний APPROVED) | Нет |
| Protected Holdout | Закрыт | Нет (запрещён без отдельной авторизации) |
| Production `research_platform/` | READ-ONLY | Нет |

---

## 6. НЕОБХОДИМЫЕ OWNER DECISIONS

Из `AC11_OWNER_DECISION_REQUEST.md` §6 и `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` §6:

### Owner decisions (масштаб, исключения, нормативные изменения, допустимый риск)

| ID | Точный вопрос | Варианты | Кто утверждает | Блокирует без решения |
|----|--------------|----------|----------------|----------------------|
| D3 (владелец) | Точные значения A, B, C, D (сумма 238/серию) | (a) методолог определяет применимость → A/B/C/D вычисляются arithmetically; (b) owner amendment для неуказанных cells | Владелец | Матрица не верифицируется; critic signoff невозможен |
| D4 (владелец) | Отдельная обработка каждого subsampling элемента | (a) документировать семейство как блокер (D5 sufficient); (b) per-cell waiver amendment | Владелец | Неясность статуса subsampling cells |
| D5 (владелец) | Финальный номер версии preregistration | (a) v1.4.1-AC11; (b) канонизировать одну из RC; (c) VERSION PENDING | Владелец | Невозможно зафиксировать SHA-256 и timestamp |
| D6 (владелец) | Утверждение новой versioned preregistration | (a) утвердить после разрешения unresolved секций + repeat critic review; (b) не утверждать | Владелец | Выполнение невозможно |
| D9 (владелец) | Установка `can_run_confirmatory = ALLOW` | (a) установить после всех предусловий; (b) оставить NOT ALLOW | Владелец | Confirmatory execution заблокирован |
| D10 (владелец) | Снятие Research Status с PAUSED | (a) снять после всех предусловий; (b) оставить PAUSED | Владелец | Confirmatory execution заблокирован |
| D11 (владелец) | External trusted timestamp (RFC3161 TSA / OpenTimestamps) или owner waiver | (a) получить external timestamp; (b) owner waiver с documented residual risk | Владелец | Pre-results fixation не подтверждена |

### Independent methodological determinations (не владелец как голосующий)

| ID | Точный 질문 | Кто определяет | Блокирует без решения |
|----|------------|---------------|----------------------|
| D1 | Применимость методов CI к positive DGP × эффект; классификация неуказанных cells | Независимый статистический методолог | Матрица неполная (43–61 cells/серию NOT SPECIFIED) |
| D8 | Critic signoff = APPROVED | Независимый внешний критик | STATISTICAL ACCEPTANCE невозможен |

### Execution / Governance (предусловия выполнения)

| ID | Точный вопрос | Кто | Блокирует без решения |
|----|------------|-----|----------------------|
| D7 | Назначение независимого критика | Владелец / governance | Critic signoff невозможен |
| D12 | Генерация и фиксация fresh confirmatory семян | Execution (после утверждения preregistration) | Confirmatory execution невозможен |
| D13 | Выравнивание код/preregistration версий (RC1/RC2/RC4) | Technical remediation | Provenance fail-closed на resume |

### S-01 / DEFECT-023 (E.6a–E.6d) — методологические решения владельца

| ID | Точный вопрос | Варианты | Необходимость для PASS |
|----|--------------|----------|----------------------|
| E.6a | Режим S-01: descriptive-only / claim-bearing TOST+FWER / simultaneous bands | A / B / C | Обязательно — определяет интерпретацию condition #2 |
| E.6b | Эквивалентный маржин δ (если B или C) | Числовое значение + научное обоснование | Обязательно для вариантов B/C |
| E.6c | Точный состав claim-bearing семьи F | Состав famille F, утверждённый владельцем | Обязательно — определяет |F| и control múltiльности |
| E.6d | Утверждение новой versioned preregistration | Новый документ | Обязательно если меняются критерии |

---

## 7. МИНИМАЛЬНЫЙ МАРШРУТ К PASS

### Общая логика

Маршрут maximally повторно использует валидные результаты (Validation A/B, D-5, seed allocation, SHA-256 fixation, Reading B) и исключает повторные вычисления без необходимости. Confirmatory A+B (~608 method×DGP пар, ~38–40 часов) — единственные новые дорогостоящие вычисления, необходимые для условий #1, #2, #3, #6, #7.

### Последовательность этапов (строго последовательно)

#### Этап 0: Владельческие решения (не требует вычислений)

1. **E.6a:** Владелец выбирает режим S-01 (A/B/C). Рекомендация: вариант B (TOST + FWER) для claim-bearing PASS, или вариант A (descriptive-only) если приемлемо отсутствие claim.
2. **E.6b (если B/C):** Владелец утверждает δ с независимым статистическим методологом.
3. **E.6c:** Unabhängiger методолог определяет применимость методов к positive DGPs (D1); владелец утверждает точный состав семьи F (A/B/C/D, D3).
4. **E.6d:** Владелец утверждает новую versioned preregistration (если требуется изменение критериев).
5. **D4:** Владелец решает о per-cell subsampling (рекомендация: D5 sufficient, без per-cell waiver).
6. **D5:** Владелец утверждает финальную версию preregistration.
7. **D6:** Владелец утверждает новую versioned preregistration.
8. **D7:** Владелец назначает независимого критика.
9. **D11:** Владелец выбирает external trusted timestamp или owner waiver.

#### Этап 1: Technical remediation (не требует вычислений, не меняет preregistration критерии)

1. **D13:** Выровнять код/preregistration версии (RC2 canonical, версия pin, хеши манифестов).
2. **D2:** Отразить 9 subsampling DGPs (включая AC-N10) в preregistration draft (техническая правка дефекта пропуска N10).
3. **D-4:** Добавить флаг report-only для β₁=0.10 задач.
4. **D-3:** Пересчитать |F| после определения состава семьи (не использовать 12 для multiplicity control).
5. **D-5:** Установить явную процедуру multiplicity control после утверждения дизайна.

#### Этап 2: Independent review и timestamp

1. **D8:** Повторный independent critic review утвержденной preregistration + RC1 кода → вердикт APPROVED.
2. **D11:** External trusted timestamp (RFC3161 TSA / OpenTimestamps) на SHA-256 preregistration, или owner waiver с documented residual risk.

#### Этап 3: Governance release (не требует вычислений)

1. **D9:** `can_run_confirmatory = ALLOW` (реальный результат ExperimentGate, после всех предусловий).
2. **D10:** Research Status lifted from PAUSED (последний шаг перед confirmatory).
3. **D12:** Генерация и фиксация fresh confirmatory семян (confirm_A = 555774268 уже выделен; confirm_B = 2026112704 зарезервирован — подтвердить collision-free, не израсходованы).

#### Этап 4: Confirmatory вычисления (единственные новые дорогие вычисления)

1. **Confirmatory A (seed 555774268, b=6, код RC2):** 304 method×DGP пары, ~18–19 часов.
2. **Confirmatory B (seed 2026112704, b=6, код RC2):** 304 method×DGP пары, ~20 часов. Запускается ТОЛЬКО после полного завершения Series A (§2 эл.19, §6 эл.18).

#### Этап 5: Post-confirmatory (не требует новых вычислений)

1. **Self-audit (условие #6):** Unabhängiger аудит реализации CI coverage, MC интервалов, применимости DGP, семян, provenance.
2. **Critic review результатов:** Внешний критик проверяет Confirmatory A+B результаты.
3. **Объявление AC-11 COMPLETED:** Только если все 9 условий §16 выполнены.
4. **Установка READY_FOR_AF_OWNER_REVIEW.**

### Fail-fast критерии

На каждом этапе confirmatory выполнения:
- Если метод возвращает NaN для >50% репликаций на DGP → stop condition, method×DGP marked FAILED (§8);
- Если seed collision с любым существующим семенем → остановка выполнения (§15);
- Если source hash mismatch vs recorded manifest → остановка (§13);
- Если checkpoint incompatibility → остановка, не принимать автоматически (§13);
- Если любая из семей HAC, bootstrap, wild-bootstrap не имеет ≥1 passing комбинации после завершения обеих серий → condition #7 не выполним, PASS недостижим без изменения протокола (сообщить владельцу, не форсировать PASS).

---

## 8. РАСЧЁТ СТОИМОСТИ И ДЛИТЕЛЬНОСТИ

### Объём вычислений

| Компонент | Method×DGP пар | Уровни доверия | Всего единиц coverage | Время (на одну пару) | Итого время |
|-----------|---------------|----------------|----------------------|---------------------|-------------|
| Confirmatory A (seed 555774268, b=6) | 304 | 3 | 912 | ~5 мин (bootstrap/wild), ~0 мин (HAC) | ~18–19 ч |
| Confirmatory B (seed 2026112704, b=6) | 304 | 3 | 912 | ~5 мин (bootstrap/wild), ~0 мин (HAC) | ~20 ч |
| **Итого** | **608** | **3** | **1824** | | **~38–40 ч** |

Разбивка по типам (на серию, 304 пары):
- Bootstrap/wild/bootstrap/subsampling: 243 пары × ~5 мин = ~20 часов
- HAC: 61 пар × ~0 мин = незначительно

### Подтверждение оценки

- Чекпоинт Series A: 26 вычислений за ~1.5 часа (17:21 → 18:52, 27.11.2026) → ~3.5 мин на вычисление в среднем (включая HAC, которые быстрые);
- `AC11_DEFERRAL_RECORD_20261127.md` §9: ~18–19 ч для残り Series A, ~20 ч для Series B;
- `AC11_FINAL_COMPLETION_REPORT.md` Приложение 5: ~38–40 ч всего, wall-clock ~2 календарных дня при последовательном выполнении (одно ядро).

### Стоимость (ориентировочная)

| Ресурс | Оценка | Примечание |
|--------|--------|------------|
| Machine time | ~38–40 часов CPU | Одно ядро, последовательно (A затем B) |
| Wall-clock | ~2 календарных дня | При последовательном выполнении, без competing processes |
| Storage | ~МБ | Checkpoint JSON после каждого вычисления, result файлы |
| Человеко-часы (владелец, методолог, критик) | ~2–3 дня | Решения, ревью, аудит |

### Зависимости между вычислениями

- Confirmatory B зависит от полного завершения Confirmatory A (ни одна серия не заменяет другую);
- Self-audit зависит от завершения обеих серий;
- Critic review результатов зависит от self-audit;
- Объявление COMPLETED зависит от critic signoff на результатах.

---

## 9. GOVERNANCE PREREQUISITES

### Полный список предусловий (§20 preregistration v1.4.0-AC11)

| # | Precondition | Требуемое состояние | Текущий статус | Может ли autonome agent изменить? |
|---|-------------|-------------------|---------------|----------------------------------|
| 1 | Research Status lifted from PAUSED | Lifted | PAUSED | Нет |
| 2 | `autonomous_stop.txt` addressed per governance | STOP (не менять) | STOP | Нет |
| 3 | `can_run_confirmatory = ALLOW` | ALLOW | NOT ALLOW | Нет |
| 4 | Independent critic signoff = APPROVED | APPROVED | PENDING (external) | Нет |
| 5 | Preregistration v1.4.0-AC11 SHA-256 recorded | Recorded | DONE | Нет (FROZEN) |
| 6 | Canonical code RC2 designated | RC2 | DONE | Нет |
| 7 | Seed allocation resolved (555774268 A / 2026112704 B) | Resolved | DONE | Нет |

### Дополнительные предусловия из Owner Decision Request

| ID | Precondition | Статус |
|----|-------------|--------|
| D13 | Release bundle alignment (RC1/RC2/RC4) | PENDING |
| D11 | External trusted timestamp или owner waiver | NOT OBTAINED |
| D8 | Critic signoff APPROVED на утвержденной preregistration | PENDING |
| E.6a–E.6d | S-01 режим, δ, состав семьи F, новая preregistration | OPEN |

### Что НЕ является предусловием (не может быть использовано как обход)

- Нельзя ссылаться на прошедшие Validation A/B как замену confirmatory CI coverage;
- Нельзя засчитать 26 частичных вычислений Confirmatory A (b=7, seed израсходован);
- Нельзя использовать staging results (b=11 subsampling, percentile методы) как confirmatory evidence;
- Нельзя открыть Protected Holdout;
- Нельзя сгенерировать новые семена без owner решения;
- Нельзя изменить STOP-файлы или Research Status autonomously.

---

## 10. НЕЗАВИСИМАЯ КРИТИКА СОБСТВЕННОГО ПЛАНА

### Самообзор на скрытые проблемы

| Риск | Оценка в плане | Статус после проверки |
|------|---------------|----------------------|
| Скрытое изменение критериев §16 | План не изменяет критерии; все 9 условий остаются как в preregistration v1.4.0-AC11 | ✅ VERIFIED |
| Повторное использование зависимых семян | План требует fresh семена (555774268, 2026112704), не израсходованные; 2026112703 явно исключён | ✅ VERIFIED |
| Несанкционированное использование holdout | План запрещает доступ к Protected Holdout; holdout остаётся закрыт | ✅ VERIFIED |
| Смешение development и confirmatory evidence | План чётко разделяет: Validation A/B (Type I/power/multiple testing только), development (staging), confirmatory (fresh семена, b=6) | ✅ VERIFIED |
| Multiple-testing leakage | План выносит S-01/DEFECT-023 как отдельное решение владельца (E.6a–E.6d); не применяет Holm-Bonferroni автоматически | ✅ VERIFIED |
| Ошибки в applicability classification | План требует independent methodological determination (D1) перед определением семьи F | ✅ VERIFIED |
| Невалидные CI | План требует self-audit и critic review после confirmatory; invalid CI считаются non-covered | ✅ VERIFIED |
| Неполная независимость A/B | План требует двух независимых семян, collision-free, disjoint value spaces (§11 preregistration) | ✅ VERIFIED |
| Ложные PASS conditions | План требует выполнения ВСЕХ 9 условий; condition #7 (каждая семья ≥1 passing) явно отмечен как не гарантированный | ✅ VERIFIED |
| Нарушение release provenance | План требует D13 (выравнивание версий), D7 (SHA-256), fail-closed provenance валидацию | ✅ VERIFIED |

### Остаточные научные риски плана

1. **Condition #7 не гарантирован:** После выполнения confirmatory возможен сценарий, где HAC или wild-bootstrap familia не имеет ни одной passing method×DGP комбинации. В этом случае PASS недостижим без изменения протокола. Это не можно устранить заранее — требуется выполнить вычисления и увидеть результат.

2. **S-01/DEFECT-023:** Даже если все 9 условий выполнены формально, вариант A (descriptive-only) не поддерживает claim-bearing вывод о валидности покрытия. Для claim-bearing PASS требуются варианты B или C с δ, который не имеет научного обоснования в существующих документах.

3. **Точный состав семьи F неизвестен:** 43–61 cells/серию NOT SPECIFIED. Без independent methodological determination (D1) и owner amendment (D3) confirmatory невозможен.

4. **Время выполнения:** ~38–40 часов machine time. Если какой-то метод×DGP пара упадет с ошибкой или требует перезапуска, время увеличится.

### Исправления плана (применены до выдачи отчёта)

- План явно помечает condition #7 как SCIENTIFICALLY UNCERTAIN (не гарантированный существующими данными);
- План не предлагает никакихartificial completion pathways;
- План не пытаетсяフォрсировать любой метод к PASS;
- План требует owner decisión для всех нормативных изменений;
- План не выполняет никаких confirmatory действий на данном этапе.

---

## 11. GO/NO-GO ОЦЕНКА ДОСТИЖИМОСТИ PASS

### Вердикт: CONDITIONAL GO (достижим в принципе, но с существенными научными неопределённостями)

PASS по всем 9 условиям §16 **достижим при следующих условиях**:

1. **Reading B остаётся в силе** (AC-N12/AC-P10 исключены из coverage要求) — уже принято владельцем (D3/D3');
2. **Subsamping bleibt dokumentiertem Blocker** (не требуется для условий #1, #2, #7) — уже принято (D5);
3. **HAC, bootstrap и wild-bootstrap семьи каждая получают ≥1 passing method×DGP комбинацию** — **НЕ ГАРАНТИРОВАНО** существующими данными; может быть определено только после выполнения confirmatory;
4. **Все governance предусловия устранены владельцем** (D1–D13, E.1–E.11, S-01/DEFECT-023);
5. **S-01/DEFECT-023 разрешён** (вариант A — descriptive-only, или вариант B/C с δ для claim-bearing).

### Научные риски, делающие PASS потенциально недостижимым

| Риск | Вероятность | Последствие | Может ли быть устранено без изменения протокола? |
|------|-------------|-------------|----------------------------------|
| HAC familia без ≥1 passing комбинации | Средняя (hac_fixed_lag FAIL на 10/12 DGPs, hac_andrews/hac_prewhiten never computed) | Condition #7 не выполним | Нет — требуется выполнить confirmatory и увидеть; если nessun passing, протокол требует изменения |
| Wild-bootstrap familia без ≥1 passing комбинации | Средняя (wild_bs_rademacher FAIL на AC-N1, AC-N4; остальные never computed) | Condition #7 не выполним | Нет — то же самое |
| S-01/DEFECT-023 не разрешён (нет δ, нет метода контроля false acceptance) | Высокая (открыто с ноября 2026) | Claim-bearing PASS невозможен; только descriptive-only | Да — owner решение E.6a–E.6d |
| Точный состав семьи F не установлен | Высокая (43–61 cells/серию NOT SPECIFIED) | Confirmatory невозможен — неизвестно, что вычислять | Да — D1 (методолог) + D3 (владелец) |

### Если PASS недостижим на текущих условиях

Если после выполнения Confirmatory A+B окажется, что любая из обязательных семей (HAC, bootstrap, wild-bootstrap) не имеет ни одной passing method×DGP комбинации, то:

1. **Condition #7 не может быть удовлетворен** — PASS по §16 недостижим;
2. **Требуется owner решение:** принять неполноту (не PASS) или инициировать изменение протокола (новая preregistration, возможно Reading A с увеличением n или другим подходом к инференсу);
3. **Любое изменение протокола требует:** новой versioned preregistration, повторного critic signoff, новой SHA-256 фиксации, новых семян.

### Минимальный набор owner действий для достижения GO

1. Подтвердить Reading B в силе (уже сделано D3/D3' — не требует нового действия, если владелец не хочет пересмотреть);
2. Принять решение по S-01 (E.6a) — вариант A, B или C;
3. Если B/C: утвердить δ (E.6b) с независимым методологом;
4. Утвердить точный состав семьи F (E.6c) после независимого methodological determination (D1);
5. Утвердить новую versioned preregistration (E.6d, D6) если требуются изменения;
6. Назначить независимого критика (D7);
7. Получить critic signoff APPROVED (D8);
8. Получить external trusted timestamp или owner waiver (D11);
9. Выровнять release bundle (D13);
10. Установить `can_run_confirmatory = ALLOW` (D9);
11. Снять Research Status с PAUSED (D10);
12. Подтвердить fresh семена (D12);
13. Запустить Confirmatory A+B (после всех предыдущих шагов);
14. Выполнить self-audit и critic review результатов;
15. Объявить AC-11 COMPLETED при выполнении всех 9 условий §16.

---

## 12. SHA-256 ОТЧЁТА

SHA-256 этого файла (`D:\ft_userdata\AC11_PASS_RECOVERY_PLAN.md`) будет вычислен после записи файла.

**SHA-256:** `AC04A4042828EB24D95BCD995E1203D1AA85FB1AC8DCA49AC12AF91F2AAD16ED` (вычислено через `Get-FileHash -Path "D:\ft_userdata\AC11_PASS_RECOVERY_PLAN.md" -Algorithm SHA256`). Примечание: хеш вычислен над содержимым файла на момент фиксации; строка с самим хешем является частью файла, поэтому повторное вычисление `Get-FileHash` над окончательным файлом даст отличное значение (самореферентное ограничение хеширования документа).

---

## ПРИЛОЖЕНИЕ А. Краткая сводка первичных источников

| # | Документ | Путь | Ключевое содержание | SHA-256 |
|---|----------|------|---------------------|---------|
| 1 | Preregistration v1.4.0-AC11 | `research_staging\AC11_FINAL_EXECUTION_PACKAGE\AC11_PREREGISTRATION_V1_4_0_AC11.md` | §16 условия, §4 Reading B, §5 блокеры, §6 матрица, §20 governance | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| 2 | Owner Decisions Log D1–D9 | `AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\02_governance\AC11_OWNER_DECISIONS_LOG.md` | Все owner решения, governance предусловия | `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` |
| 3 | Owner Decision Memo (D3') | `AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISION_MEMO.md` | Reading B подтверждено без изменений | `2453965797064611A81B2414485AE40990E2A30C8A24E39D9A2A1E500A3588A8` |
| 4 | Owner Trust Root Briefing E.1–E.11 | `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` | S-01/DEFECT-023, архитектурные решения | — |
| 5 | Owner Decision Request | `AC11_OWNER_DECISION_REQUEST.md` | D1–D13, точные вопросы владельцу | — |
| 6 | Consolidated Owner Decision Dossier | `AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` | A/B/C/D классификация дефектов, S-01 формализация | — |
| 7 | Contradiction Adjudication Report | `AC11_FINAL_CONTRADICTION_ADJUDICATION_REPORT.md` | §16 условия #4,#5,#8,#9 SATISFIED; seed lineage | — |
| 8 | Audit Consistency Addendum | `AC11_FINAL_AUDIT_CONSISTENCY_ADDENDUM.md` | §5.3 ложное противоречие; провенанция COMPUTATION_MATRIX | `4A7B4385AEFF30C4A622951E0079F5F1B2439572AEBC64CBF34C1E7F196CE162` |
| 9 | Computation Matrix | `AC11_COMPUTATION_MATRIX.md` | Полная матрица вычислений, подтверждение 0 creditable единиц | — |
| 10 | Deferral Record | `user_data\AC11_DEFERRAL_EVIDENCE_20261127\AC11_DEFERRAL_RECORD_20261127.md` | 26/304 Series A, seed 2026112703 CONSUMED, оценка 38–40 ч | — |
| 11 | DGP Coverage Gaps | `AC11_DGP_COVERAGE_GAPS.md` | 97 из 102 комбинаций не протестировано; блокеры subsamping и AC-N12 | — |
| 12 | Multiple Testing Open Decision | `AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | False acceptance ~61% per cell; варианты A/B/C | — |
| 13 | Independent Critic Review Stage 1 | `AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | NOT APPROVED; SHA-256 mismatch на черновике | — |
| 14 | Final Completion Report | `AC11_FINAL_COMPLETION_REPORT.md` | Итоговый статус: NOT COMPLETED; 608 пар остаток | — |
| 15 | Confirmatory Unreachability Analysis | `AC11_CONFIRMATORY_UNREACHABILITY_ANALYSIS.md` | Confirmatory unreachable via live entrypoint | — |

---

## ПРИЛОЖЕНИЕ Б. Подтверждение read-only integrity

Подтверждаю, что в ходе составления этого плана:
- Никакого кода не изменено;
- Никаких экспериментов не запущено;
- Никаких вычислений CI coverage не проведено;
- Никаких семян не сгенерировано и не израсходовано;
- Protected Holdout не открыт;
- Confirmatory execution не запускалось;
- STOP/Gate/HoldoutGuard/Research Status не изменены;
- Preregistration v1.4.0-AC11 не редактировался;
- Release Lock и манифесты не изменены;
- Исторические отчёты не перезаписаны;
- Новых вычислений не выполнено.

Все утверждения основаны на первичных файлах в `D:\ft_userdata` с указанием путей, разделов/строк и SHA-256 где применимо.

**Конец отчёта.**
