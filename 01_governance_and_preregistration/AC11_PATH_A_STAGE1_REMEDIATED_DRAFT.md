# HYBRID 3.0 — ПУТЬ A: ПРЕДРЕГИСТРАЦИЯ ЗАВЕРШЕНИЯ AC-11 (РЕМЕДИРОВАННЫЙ CHERNOVЫЙ DRAFT, ЭТАП 1)

**Проект:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Путь:** Path A — завершение исходной AC-11 (CI coverage confirmatory validation) без изменения исходных критериев задним числом  
**Версия:** VERSION PENDING (кандидат — v1.4.1-AC11; финальный номер присваивается владельцем после утверждения)  
**Идентификатор документа:** AC11_PATH_A_STAGE1_REMEDIATED_DRAFT_v1  
**Статус:** **DRAFT / VERSION PENDING / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED / NOT READY FOR INDEPENDENT CRITIC REVIEW**  
**Дата:** 01.12.2026  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop-файлы = STOP  
**Базовая preregistration:** `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED (остаётся без изменений, не замещается)  
**Основа:** owner-approved v1.4.0-AC11 (FROZEN, SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`)  
**Доказательная база:** первичные артефакты `D:\ft_userdata` (MASTER_RECONCILIATION_AC11_REPORT.md, AC11_FINAL_PATH_DECISION_CORRECTION.md, AC11_FINAL_COMPLETION_REPORT.md, AC11_COMPUTATION_MATRIX.md, AC11_DEFECT_LEDGER.md v1.4.1-RC1, preregistration v1.4.0-AC11, Owner Decision Log D1–D9).

---

## ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ (статус документа)

Этот документ — **ремедированный черновой draft после Этапа 1 ремедиации**. Он **не является** готовым протоколом, не является frozen, не кританик-апрувд, не авторизует выполнение и не может быть передан независимому критику на повторный ревью в текущем виде, потому что в нём остаются **UNRESOLVED секции**, требующие решения владельца (см. Приложение C).

Никакое confirmatory выполнение не авторизовано. Critic signoff не создаётся.

---

## 0. Назначение и соотношение с предыдущими версиями

Эта preregistration **дополняет** базовую preregistration v1.1.0-FIXED (остаётся без изменений) и **предлагается** как новая versioned версия для завершения исходного AC-11 по Пути A.

Она **НЕ является** изменением v1.4.0-AC11 задним числом: v1.4.0-AC11 остаётся FROZEN и не подлежит редактированию. Все различия по сравнению с v1.4.0-AC11 перечислены в §17 (исторический changelog) с обоснованием и нормативным статусом. Каждое изменение prospective, versioned и transparent. Никакое изменение не представляется как часть исходной preregistration, если оно таковым не было.

**Почему нужна новая версия (основано на первичных источниках):**

1. Подтверждающий объём Confirmatory A + B составляет **608 cells** (304 Series A + 304 Series B). Ни одна из 608 не выполнена creditable.
2. 26 физически выполненных вычислений Series A (seed 2026112703, b=7, код v1.1.1-AC11) **не creditable** (b≠6, семя частично израсходовано, версия кода не соответствует). Они не уменьшают новый объём.
3. Подтверждающие семена должны быть **fresh, независимые, зафиксированы до начала confirmatory execution**. Процедура получения двух независимых fresh seed series описана в §11; реальные семена на этапе подготовки не генерируются.
4. Требуется независимый критик signoff = APPROVED перед любым confirmatory запуском.
5. PW-HAC не добавляется в confirmatory family без отдельного научного обоснования и явного изменения дизайна (см. Exploratory Evidence Appendix E).
6. Д-5 capability matrix и AC-11 Reading B не перепутаны (см. §4 и §12).

---

## 1. Governing constraints (все соблюдаются, read-only)

- Read-only на AA/AB/AC/remediation/audit staging; без изменений исходного кода.
- Без изменений production; без развёртывания; без изменения STOP-файлов; `Research Status = PAUSED` остаётся до подъёма владельцем + критиком + governance.
- Без рыночных данных; только синтетический RNG (NumPy SeedSequence hierarchy).
- Без backtests, outcome tests, forward-return regressions.
- Без доступа к Protected Holdout; Phase G не открывается.
- Без реальных/demo/paper ордеров; без API-ключей.
- Python встроенная `hash()` запрещена для создания семян.
- Validation результаты НЕ используются для настройки кода или критериев (frozen validation).
- Без confirmatory research без `can_run_confirmatory = ALLOW` + independent critic signoff APPROVED.
- Stop conditions: seed collision; source hash mismatch vs recorded manifest; stop file changed; PAUSED lifted; method возвращает NaN для >50% репликаций на DGP; crash без checkpoint.
- Без post-hoc выбора метода; без оптимизации параметров после просмотра результатов.
- Не создаёт owner approvals и не симулирует critic signoff.

---

## 2. Elements fixed in advance (MUST NOT change after seeing results)

| # | Элемент | Фиксированное значение |
|---|---------|------------------------|
| 1 | Полный список DGP | 12 отрицательных контроль AC-N1…N12 (β₁=0) + 10 положительных контроль AC-P1…P10 × 3 эффекта {0.10 weak, 0.20 medium, 0.40 strong} = 42 DGP×effect ячейки |
| 2 | Точные конфигурации DGP | y = β₀ + β₁·x + ε; тестируемый индекс коэффициента = 1 (наклон); β₀=0; k=2 регрессора; n=300 наблюдений на репликацию. Структуры DGP per `dgp_ac.py` canonical registry. |
| 3 | Репликации и alpha | n_rep = 10 000; α = 0.05 two-sided |
| 4 | Estimands | Negative: Type I error = P(reject H₀ \| β₁=0). Positive: Power = P(reject H₀ \| β₁=effect). CI coverage = P(CI содержит истинный β₁) против истинного β₁ DGP |
| 5 | Null и positive controli | Null: β₁=0 ровно (12 DGPs). Positive: β₁∈{0.10, 0.20, 0.40} (10 DGPs × 3). β₁=0.10 exploratory (только отчёт) |
| 6 | CI методы (12) | **HAC (3):** hac_fixed_lag, hac_andrews, hac_prewhiten. **Bootstrap/wild-bootstrap/subsampling (9):** block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher, wild_bootstrap_studentized_mammen, dependent_wild_bootstrap_studentized_rademacher, dependent_wild_bootstrap_studentized_mammen, block_wild_bootstrap_studentized_rademacher, block_wild_bootstrap_studentized_mammen, subsampling_studentized. Sieve bootstrap NOT implemented (investigation only; FAILS AC-N12). |
| 7 | Bootstrap репликаты | n_bootstrap = 2 000 (per v1.1.0-FIXED §2 element 6) |
| 8 | Длина блока subsampling | **b = floor(300^(1/3)) = 6** при n=300, подтверждено нормативной формулой floor(n^(1/3)). Default только; результаты subsampling сообщаются честно per DGP×level. |
| 9 | Длина блока block/bootstrap | **block_len = 11** (per v1.1.0-FIXED §3) для block_bootstrap, block_wild_bootstrap, stationary_bootstrap |
| 10 | Вероятность stationary bootstrap | **p = 1/11** (= 1/block_len) |
| 11 | Уровни доверия | 90%, 95%, 99% |
| 12 | MC CI acceptance (фиксированный n_rep) | Empirical coverage ∈ [nominal − 1.96·√(nominal(1−nominal)/n_rep), nominal + 1.96·√(nominal(1−nominal)/n_rep)], evaluated at fixed n_rep = 10 000 |
| 13 | MC CI полосы при n_rep=10 000 | 90%=[0.8941, 0.9059]; 95%=[0.9457, 0.9543]; 99%=[0.9880, 0.9920] |
| 14 | Семена (AC-11) | dev=2026112701 (consumed, dev/cal only), cal=2026112702 (consumed, dev/cal only), **confirm_A=555774268 (NEW, fresh)**, **confirm_B=2026112704 (RESERVED, UNUSED)**. Семя `2026112703` (prior Series A) CONSUMED; re-use prohibited. |
| 15 | Seed-collision rule | Любая коллизия семени с существующими семенами (2026112501/02/03, AB/Phase семена, dev/cal/confirmatory семена) останавливает выполнение. Подтверждающие семена не повторяются (см. §12). |
| 16 | Size-validity gate | Method×DGP подлежит вычислению CI coverage только если size-valid (Type I error ∈ [0.0457, 0.0543]) per Validation A/B per-DGP результаты |
| 17 | Method applicability | Per §3 method × DGP маппинг и §5 классификации (SIZE_VALID / SIZE_INVALID / METHOD_INAPPLICABLE / INCONCLUSIVE) |
| 18 | AC-P9 | Regime-switching, только описательно; coverage acceptance НЕ завязана на AC-P9 |
| 19 | Две серии валидации | Confirmatory A И Confirmatory B обе вычисляют CI coverage — ни одна не заменяет другую |
| 20 | Per-computation RNG seed | comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2³¹ − 1), независимый per (series, DGP, method) |
| 21 | Поддержка resume | Checkpoint после каждого вычисления; завершённые (DGP, method) ячейки пропускаются при перезапуске; fail-closed валидация provenance (seed, source-code SHA-256, preregistration SHA-256, task-manifest hash, configuration) |

---

## 3. Процедуры построения CI (FIXED)

### 3.1 Studentized bootstrap-t CI (primary для всех bootstrap/wild-bootstrap/subsampling)

Для каждого bootstrap репликата b:
1. Нарисовать bootstrap выборку (residuals/blocks/subsample) под схемой ресемплинга метода
2. Вычислить bootstrap slope β̂_b* и bootstrap стандартную ошибку se_b*
3. Вычислить bootstrap t-статистику: t_b* = (β̂_b* − β̂_obs) / se_b*
4. (1−α) CI: [β̂_obs − q_{1−α/2}(t*)·se_obs, β̂_obs − q_{α/2}(t*)·se_obs], где q_{1−α/2}(t*) — эмпирический квантиль (1−α/2) bootstrap t-статистик

### 3.2 Sieve Bootstrap с AR Pre-whitening (только investigation, НЕ реализовано)

Описано в v1.3.0-AC11 §3.2; не реализовано, так как FAILS AC-N12 при n_rep=10 000. Не входит в 12-методный confirmatory набор.

### 3.3 Basic bootstrap CI (secondary)

CI: [2·β̂_obs − q_{1−α/2}(β̂*), 2·β̂_obs − q_{α/2}(β̂*)]

### 3.4 Test-inversion CI (secondary, где применимо)

CI = {β₀ : bootstrap гипотезный тест H₀: β₁ = β₀ не отвергается на уровне α}

### 3.5 HAC аналитическая CI (verification only)

CI: β̂ ± crit·se_HAC, где crit — критическое значение t-распределения со степенями свободы df=n−k.

### 3.6 Per-computation RNG seed

Все стохастические методы используют comp_seed per §2 элемент 20. Без unseeded RNG.

### 3.7 Mapping метод → процедура CI

| Метод | Процедура CI | Уровни | Применимые структуры DGP |
|-------|-------------|--------|--------------------------|
| hac_fixed_lag | Аналитическая | 90/95/99 | IID, hetero-only |
| hac_andrews | Аналитическая (Andrews) | 90/95/99 | IID |
| hac_prewhiten | Аналитическая (pre-whiten) | 90/95/99 | Serial dependence |
| block_bootstrap_studentized | Studentized bootstrap-t | 90/95/99 | IID, hetero-only |
| stationary_bootstrap_studentized | Studentized bootstrap-t | 90/95/99 | IID, hetero-only |
| wild_bootstrap_studentized_rademacher | Studentized bootstrap-t | 90/95/99 | IID, hetero-only, heavy tails |
| wild_bootstrap_studentized_mammen | Studentized bootstrap-t | 90/95/99 | IID, hetero-only, heavy tails |
| dependent_wild_bootstrap_studentized_rademacher | Studentized bootstrap-t | 90/95/99 | Все 12 структур |
| dependent_wild_bootstrap_studentized_mammen | Studentized bootstrap-t | 90/95/99 | Все 12 структур |
| block_wild_bootstrap_studentized_rademacher | Studentized bootstrap-t | 90/95/99 | Serial + heteroskedasticity |
| block_wild_bootstrap_studentized_mammen | Studentized bootstrap-t | 90/95/99 | Serial + heteroskedasticity |
| subsampling_studentized | Studentized subsampling (b=6) | 90/95/99 | Простые структуры только; НЕ AC-N6, AC-N8, AC-N12 при n=300 |

---

## 4. Reading A / Reading B — статус AC-N12 и AC-P10 (Решение D3)

**Принято Reading B.** AC-N12 и AC-P10 задокументированы как статистические ограничения (блокеры): ВСЕ МЕТОДЫ SIZE_INVALID или METHOD_INAPPLICABLE. CI coverage не вычисляется для AC-N12/AC-P10. AC-11 может быть завершён с документированным блоком с доказательствами, без принуждения к PASS.

### 4.1 Reading A (отклонено для этой preregistration)

AC-N12 трактуется как обязательный size-valid DGP, для которого CI coverage должна быть вычислена и должна пройти. Доказательства показывают, что ни один метод CI не достигает валидного покрытия на AC-N12 при n=300. Reading A сделала бы AC-11 невыполнимой при n=300 (требуется owner-approved redesign — вне этой preregistration). **Не принято.**

### 4.2 Reading B (принято)

AC-N12 / AC-P10 задокументированы как genuine блокеры с доказательствами (§5). Покрытие не вычисляется. Не делается утверждение о всеобщей математической невозможности для любого будущего метода без соответствующего доказательства.

**Точный объём действия Reading B (D3):**

| Объект | Охвачено D3? | Основание |
|--------|-------------|-----------|
| AC-N12 CI coverage (все методы) | **ДА** | Entry D3: "AC-N12 ... documented statistical blocker ... no CI coverage is computed"; v1.4.0-AC11 §4 |
| AC-P10 CI coverage (все методы) | **ДА** | Entry D3: "AC-P10, which maps to AC-N12"; v1.4.0-AC11 §4; AC-P10 структурно идентичен AC-N12 (только β₁ изменён) |
| Subsamping family | **НЕТ** | Entry D3 §1.3: "D3 НЕ охватывает subsamping family — отдельное решение D5" |
| HAC, bootstrap, wild-bootstrap на других DGPs | **НЕТ** | D3 не исключает; подлежат обязательному вычислению per §16 |

D3 применяется **только** к AC-N12 и AC-P10. Исключение не распространяется на другие DGP, методы или части матрицы без отдельного owner решения.

### 4.3 Применимость к subsamping (Разделение с D-5)

Reading B (D3) и D-5 capability matrix — **разные решения**:
- **D3 (Reading B):** AC-N12/AC-P10 — SIZE_INVALID / METHOD_INAPPLICABLE, нет coverage. Оперирует в плоскости CI coverage §12.
- **D-5 (capability matrix, Option B, 25.11.2026):** применимость методов к структурам DGP для детекции/Type I error (Validation A/B). Не заменяет Reading B и не смешивается с ним.

Смешивание D3 с D-5 недопустимо.

---

## 5. Классификации применимости методов и известные ограничения

### 5.1 Определения классификации

| Классификация | Значение | Действие |
|--------------|----------|----------|
| SIZE_VALID | Type I error ∈ [0.0457, 0.0543] per Validation A/B | Подлежит вычислению CI coverage |
| SIZE_INVALID | Type I error вне [0.0457, 0.0543] | НЕ подлежит вычислению CI coverage; документированный блокер |
| METHOD_INAPPLICABLE | Предположения метода нарушены для этой структуры DGP | НЕ вычисляется; документировано в матрице |
| INCONCLUSIVE | Доказательств недостаточно для классификации | Требуется дальнейшая разработка |

### 5.2 Ограничения subsamping (Блокер 1, Решение D5)

Subsamping при n=300 не может достичь согласованного покрытия на всех DGPs. Ни одно b не обеспечивает покрытие внутри MC CI на всех трёх уровнях на всех DGPs; на AC-N6, AC-N8, AC-N12 никакое b не работает ни на каком уровне (проверено b=4–30). b=6 (= floor(300^(1/3))) — теоретически обоснованный default, но subsamping работает только на простых DGPs (IID, AR, hetero-only) с DGP-appropriate b (8–15).

**Действие:** b=6 зафиксирован как default. Результаты subsamping сообщаются честно per DGP×level. Требование subsamping-семьи (≥1 passing method×DGP на всех 3 уровнях) **НЕ МОЖЕТ БЫТЬ ВЫПОЛНЕНО** при n=300 — документированный блокер, не принуждается к PASS.

**Объём действия completion criterion на subsamping:**
Per v1.4.0-AC11 §16 element 1, обязательные для COMPLETED семьи — **HAC AND bootstrap AND wild-bootstrap**. Subsamping family **НЕ входит** в обязательный перечень §16 element 1. Per element 8, subsamping family документируется как genuine failure (блокер) с доказательствами, не принуждается к PASS.

Вывод completion criterion:
- **Полностью документировать статистическую непригодность семейства** — sufficient per §16 element 8. Семейство классифицируется как документрованный блокер.
- **Отдельная обработка каждого элемента матрицы не требуется** для целей §16 COMPLETED, поскольку subsamping не является обязательной семьёй для accept.
- Каждый subsamping DGP×level элемент всё ещё clasificруется в матрице (см. Приложение A) как `BLOCKED — subsamping family (D5)`, но не блокирует COMPLETED status.

**UNRESOLVED (OWNER DECISION REQUIRED):** если owner пожелает потребовать отдельную обработку каждого subsamping элемента матрицы (включая per-cell execution waiver), — это требует OWNER DECISION REQUIRED (не покрыто D3, не покрыто §16 element 1 как обязательное). Точное число положительных subsamping-блокеров B не установлено первичными источниками (см. Приложение C).

### 5.3 Ограничения AC-N12 / AC-P10 (Блокер 2, Решение D3)

Ни один метод CI не достигает валидного покрытия на AC-N12 при n=300. Все методы классифицированы как SIZE_INVALID или METHOD_INAPPLICABLE на AC-N12 и AC-P10. CI coverage не вычисляется для этих DGP. Документированный блокер с доказательствами, не принуждается к PASS.

**UNRESOLVED (OWNER DECISION REQUIRED):** точное число ячеек AC-P10 (C) и применимые методы × эффекты не установлены первичными источниками (см. Приложение C, замечание 3 отчёта ремедиации). AC-P10 подтверждён как D3-исключение (maps к AC-N12), не пересекается с AC-N12.

### 5.4 Другие документированные ограничения

- DWB undercovers на AC-N3 (постоянный x) на 99% — сообщается честно.
- Block-wild катастрофически undercovers на AC-N12 — METHOD_INAPPLICABLE.

---

## 6. Матрица Method × DGP × Estimand × Confidence Level (FIXED)

Отрицательные controli (β₁=0): CI coverage вычисляется per §4 матрицы на size-valid DGPs с constant β₁ (кроме AC-P9 — только описательно). AC-N12/AC-P10: покрытие не вычисляется per Reading B. Положительные controli наследуют size-validность от corresponding null DGP; AC-P9 — только описательно.

Требование method family: HAC И bootstrap И wild-bootstrap должны иметь каждое ≥1 passing method×DGP комбинации. Subsamping family: НЕ МОЖЕТ БЫТЬ ВЫПОЛНЕНА при n=300 (документированный блокер).

**UNRESOLVED (OWNER DECISION REQUIRED):** детальная классификация положительных DGPs (breakdown A/B/C/D, точное число ячеек на серию = 238, метод × DGP×effect breakdown) не установлена первичными источниками computation matrix §2.2; требует уточнения и owner решения перед confirmatory execution (см. Приложение C, замечания 3–4 отчёта ремедиации).

---

## 7. Фазы Development, Calibration и Confirmatory (FIXED)

| Фаза | Цель | Данные | Семена | Может использоваться для accept/reject? |
|------|------|--------|--------|-----------------------------------------|
| Development | Исследовать процедуры CI; проверить применимость | Синтетические, независимые от confirmatory | ac11_dev_seed = 2026112701 | Нет — только exploratory |
| Calibration | Подтвердить параметры (b=6, n_bootstrap=2000) на отдельных данных | Синтетические, независимые от confirmatory | ac11_cal_seed = 2026112702 | Нет — параметры зафиксированы ДО confirmatory |
| Confirmatory A | Финальная проверка CI coverage | Синтетические, независимые | confirm_A = 555774268 (NEW, fresh) | **Да** — основа для AC-11 COMPLETED |
| Confirmatory B | Независимое подтверждение A | Синтетические, независимые | confirm_B = 2026112704 (RESERVED) | **Да** — основа для AC-11 COMPLETED |

Development и calibration результаты НЕ используются для выбора метода в confirmatory. Параметры зафиксированы в этой preregistration ДО confirmatory выполнения.

---

## 8. Coverage estimand и обработка невалидных репликаций

- Coverage estimand: P(CI содержит истинный β₁), вычисляется как **covered / total**, где total включает все репликации.
- Невалидные CI (NaN/Inf границы, lo > hi) считаются **non-covered** (консервативно, статистически корректно). Невалидные репликации никогда не исключаются из знаменателя (исправление DEFECT-006).
- NaN границы CI или lo > hi → репликация считается невалидной/non-covered.
- Метод возвращает NaN для >50% репликаций на DGP → stop condition; method×DGP помечается как FAILED.
- Отсутствующие результаты на уровне репликаты → NOT TESTED — никогда не сообщаются как PASS.

---

## 9. Monte Carlo доверительные интервалы при фиксированном n_rep

MC CI acceptance оценивается при фиксированном n_rep = 10 000 (не n_valid):
- 90%: [0.8941, 0.9059]; 95%: [0.9457, 0.9543]; 99%: [0.9880, 0.9920]
- Все три уровня должны лежать внутри MC CI от nominal для того, чтобы method×DGP считалось PASS.
- Type I error gate: ∈ [0.0457, 0.0543] при n_rep=10 000.

---

## 10. Политика множественного тестирования (§10 — UNRESOLVED, см. Приложение C)

Формализована в отдельном документе `AC11_MULTIPLE_TESTING_POLICY.md` (v1.4.0-AC11-mt), разрешено per mission §3.

**Резюме:** Политика Holm-Bonferroni из v1.1.0-FIXED §13 применяется к исходной семье детекции Validation A/B; её применимость к семье принятия AC-11 CI coverage не установлена и не импортируется молча. Cell-level coverage = covered/total против фиксированной полосы MC CI сообщается как диагностика; утверждение на уровне семьи: "HAC И bootstrap И wild-bootstrap имеют каждое ≥1 passing method×DGP (все 3 уровня)." Без произвольного допуска margin; без расширения полосы; без "not rejected ⇒ PASS" как доказательства валидности; без изменения критериев после результатов. False acceptance не контролируется формально правилом фиксированной полосы; эквивалентный маржин (TOST) — открытый вопрос для независимого критика / пред-confirmatory ревью и не изобретается здесь.

### UNRESOLVED (OWNER DECISION REQUIRED) — S-01 / DEFECT-023

Замечание независимого критика (DEFECT-023 / S-01, ОБЯЗАТЕЛЬНЫЙ МЕТОДОЛОГИЧЕСКИЙ БЛОКЕР):
- false acceptance не контролируется формально фиксированной полосой MC CI (failure-to-reject правило, не equivalence test);
- эквивалентный маржин δ не выбран (не придумывается здесь);
- Holm-Bonferroni не применяется к CI-coverage acceptance family (применимость не установлена, не импортируется молча);
- размер family F не установлен (зависит от不明 A, B, C, D).

**Три варианта решения (требуют owner decision):**
A. Сохранить критерий без изменений — только при условии принятия owner'ом остаточного риска неконтролируемого false acceptance (не claim-bearing валидность без дополнительного обоснования).
B. Перевести MC bands в descriptive diagnostic — требует изменения смысла §16 completion criterion и новой версии preregistration.
C. Ввести новый prospective family-wise/equivalence criterion через formal owner-approved amendment (TOST с δ +/или явный FWER-контроль над family F, объявленный prospektivно) — требует новой версии preregistration и повторного critic review.

**Блок:** если S-01 нерешено, итоговый draft не может получить статус READY FOR INDEPENDENT CRITIC REVIEW. Решение не принимается автономным агентом.

---

## 11. Политика семян и независимость Series A / B

### 11.1 Инвентарь семян

| Семя | Цель | Физический статус |
|------|------|-------------------|
| 2026112501/02/03 | Исходная Validation A/B | COMPLETED (исторически) |
| 2026112701 | AC-11 Development | COMPLETED (consumed; dev/cal только) |
| 2026112702 | AC-11 Calibration | COMPLETED (consumed; dev/cal только) |
| **confirm_A** | **Confirmatory Series A** | **FRESH — TBD, не сгенерировано на этом этапе** |
| **confirm_B** | **Confirmatory Series B** | **RESERVED — TBD, не сгенерировано на этом этапе** |

Семя `2026112703` (prior Series A) CONSUMED; re-use禁止.

### 11.2 Процедура получения двух независимых fresh seed series

Реальные confirmatory семена **НЕ генерируются** на этом этапе подготовки. Указывается точный этап и условия их будущей фиксации:
1. **Этап фиксации:** До начала confirmatory execution, после утверждения этой preregistration владельцем и перед любым вычислением.
2. **Источник энтропии:** Криптографический генератор ОС (`secrets` / OS cryptographic randomness), не дата/время, не `hash()`, не произвольная константа.
3. **Проверяемая история семян:** Каждое семя записывается в `AC11_FINAL_SEED_ALLOCATION.md` и `AC11_SEED_HISTORY.md` с датой генерации, источником энтропии, результатом проверки коллизий и лицом, выполнившим генерацию.
4. **Независимость от результатов:** Derivation семян не зависит от результатов предыдущих экспериментов.
5. **Проверка коллизий:** Каждое новое семя проверяется на отсутствие коллизий со всеми известными базовыми семенами.
6. **Derive_dgp_seed / comp_seed независимость:** Проверяется между Series A и Series B.
7. **Сведения о целостности:** Сохраняются сведения о seed generation и integrity.

### 11.3 Ограничения

- `2026112701`/`2026112702` — COMPLETED (dev/cal); НЕ должны использоваться для confirmatory.
- Подтверждающие семена (confirm_A, confirm_B) не повторяются между confirmatory выполнениями.
- Новые семена не генерируются после заморозки preregistration; любое будущее семя требует отдельного действия governance и новой версии preregistration.

**UNRESOLVED:** реальные confirmatory семена не сгенерированы (требуется действие владельца/governance перед confirmatory execution, не на этапе подготовки).

---

## 12. Запрет повторного использования подтверждающих семян

Подтверждающие семена (confirm_A, confirm_B) не могут использоваться повторно между confirmatory выполнениями: повторное использование regenerates идентичные comp_seed значения (детерминированно от series seed),_destroying_ гарантию независимой репликации между Series A и B. Использованное подтверждающее семя не может быть повторно представлено как fresh. Правило проверки коллизий останавливает выполнение при любой коллизии с существующими семенами.

---

## 13. Checkpoint / resume и provenance

- Checkpoint сохраняется после каждого вычисления (`ci_coverage_confirmatory_<series>_checkpoint.json`).
- При перезапуске завершённые (DGP, method) ячейки пропускаются; ningún завершённый батч не повторяется.
- Валидация resume **fail-closed**: seed, source-code SHA-256, preregistration SHA-256, task-manifest hash и configuration должны совпадать; несовместимые checkpoints ОТКЛАДЫВАЮТСЯ, никогда не принимаются молча.
- Preregistration SHA-256 проверяется при完全 новом запуске A/B (до любого вычисления) и при resume (`source_content_hash_preregistration()` вызывается в `main()`).
- Каждый результат привязан к конкретной версии кода (SHA-256), DGP, effect size, методу, семени, серии.
- Task identity — канонический 4-кортеж (dgp_id, kind, beta1_true, method_name) — не упрощённый 2-/3-кортеж.

---

## 14. SHA-256 фиксация (preregistration и код)

SHA-256 этой preregistration документа вычисляется и записывается **до** любого confirmatory расчёта, хранится в execution manifest (`AC11_PREREGISTRATION_SHA256.txt`) и в SHA-256 манифесте.

Код SHA-256 манифест (`code\SHA256_MANIFEST.json`) должен совпадать с фактическими исходными файлами RC2 кода (код RC2 designated как canonical per D1). Top-level `AC11_SOURCE_MANIFEST_SHA256.json` должен быть консистентен с `code\SHA256_MANIFEST.json`.

Proof of timestamp записывается в `AC11_TIMESTAMP_PROOF.md` (генерируется при фиксации, до любого confirmatory расчёта). External fixation не утверждается без реального подтверждения.

**M-01 статус:** Внешний pre-results timestamp (RFC3161 TSA или OpenTimestamps) **ОТСУТСТВУЕТ** — только локальный `AC11_TIMESTAMP_PROOF.md`. External trusted timestamp или документированный owner waiver с зафиксированным residual risk требуются перед confirmatory execution. Локальное время создания файла **НЕ подменяет** external timestamp.

**UNRESOLVED:** external trusted timestamp не получен (требуется перед confirmatory execution, не перед Этапом 1 ремедиации; зафиксирован как будущий prerequisite).

---

## 15. Правила независимого воспроизведения

- Полный исходный SHA-256 манифест записан; per-DGP checkpointing; независимая рекомпутация агрегатов из per-DGP файлов.
- Confirmatory B — это run подтверждения Confirmatory A (ни одна не заменяет другую).
- Clean-room независимое воспроизведение отдельным ревьюером/аудитором (другой провайдер модели); external pre-results timestamp на preregistration; независимая ре-верификация.
- Serial vs parallel эквивалентность верифицирована (точное совпадение float, rtol=1e-12, atol=1e-15).

---

## 16. Условия: PASS, FAIL, BLOCKED, COMPLETED

### PASS
- Method×DGP: покрытие внутри MC CI от nominal на всех трёх уровнях (90/95/99), на size-valid DGP.
- Series: все требуемые method×DGP ячейки вычислены и PASS per completion criterion.

### FAIL
- Method×DGP, не прошедшее покрытие на любом уровне, сообщается как FAIL, не принуждается к PASS.
- Требуемая комбинация, которая объективно не может достичь покрытия, документируется как блокер (§4, §5), не принуждается к PASS.

### BLOCKED
- Governance block: `can_run_confirmatory ≠ ALLOW`, critic signoff ≠ APPROVED, Research Status = PAUSED, stop файлы = STOP, preregistration SHA-256 не записано, seed governance не разрешено.
- Technical block: source hash mismatch, seed collision, checkpoint incompatibility, crash без checkpoint.

### COMPLETED (AC-11)
AC-11 считается COMPLETED только если:
1. CI coverage вычислена для HAC И bootstrap И wild-bootstrap на всех size-valid DGPs с constant β₁ (кроме AC-P9 описательно), per §6 матрицы;
2. Все три уровня доверия внутри MC CI от nominal для каждого passing method×DGP;
3. **Обе** Confirmatory A (seed confirm_A) и Confirmatory B (seed confirm_B) вычислены — две независимые серии;
4. Методы и параметры зафиксированы в этой preregistration ДО confirmatory расчёта;
5. SHA-256 этой preregistration зафиксировано ДО confirmatory расчётов (§14);
6. Независимый self-audit подтверждает корректность реализации;
7. Семьи HAC, bootstrap, wild-bootstrap имеют каждая ≥1 passing method×DGP комбинацию;
8. Genuine неудачи (subsamping family, AC-N12/AC-P10) документированы как блокеры с доказательствами, не принуждаются к PASS;
9. Выбор Reading B для AC-N12/AC-P10 записан и соблюдён.

Если любая требуемая комбинация объективно не может достичь покрытия внутри MC CI от nominal, точный блокер с доказательствами документируется вместо этого (§4, §5).

### Разделение статусов завершения

| Статус | Значение | Подтверждено на этой стадии? |
|--------|----------|------------------------------|
| EXECUTION COMPLETED | Все mandatory confirmatory ячейки вычислены | **Нет** — confirmatory не запускалось |
| STATISTICAL ACCEPTANCE | Все критерии §16 COMPLETED выполнены, блокеры документированы, критик signoff = APPROVED | **Нет** — требует exécutions + критик ревью |
| ADMINISTRATIVE COMPLETION | Governance флаги (`can_run_confirmatory = ALLOW`, Research Status lifted, stop-файлы адресованы) и финальные артефакты оформлены | **Нет** — требует действий владельца |

Не обещан STATISTICAL PASS там, где он не подтверждён.

---

## 17. Изменения по сравнению с v1.1.0-FIXED–v1.4.0-AC11 — исторический changelog

| Элемент | v1.1.0-FIXED → v1.3.0-AC11 | v1.4.0-AC11 | Эта preregistration (Draft) | Reason | Normative status |
|---------|---------------------------|-------------|------------------------------|--------|------------------|
| Базовая preregistration | v1.1.0-FIXED без изменений | v1.1.0-FIXED без изменений (supplemented) | v1.1.0-FIXED без изменений | — | FIXED |
| Активная AC-11 preregistration | v1.3.0-AC11 | v1.4.0-AC11 (FROZEN) | **VERSION PENDING** (кандидат v1.4.1-AC11) | Новый confirmatory цикл с fresh Series A семеном | VERSION PENDING |
| confirm_A семя | 2026112703 (consumed) | 555774268 (NEW, fresh) | **TBD — fresh семя, не сгенерировано** | 2026112703 физически израсходовано | D6 — OWNER DECISION REQUIRED |
| confirm_B семя | 2026112704 (RESERVED) | 2026112704 (RESERVED, UNUSED) | **TBD — reserved, не использовано** | Зарезервировано для Series B | D6 — OWNER DECISION REQUIRED |
| Длина блока subsamping | b=6 (floor) | b=6, подтверждено floor(n^(1/3)) | b=6 | Устранена неопределённость b=6 vs b=7 | FIXED |
| AC-N12 / AC-P10 | Reading B (блокер) | Reading B (принято) | Reading B (принято) | Owner решение D3; ни один метод не достигает покрытия при n=300 | D3 — OWNER DECISION |
| Набор методов | 12 методов | 12 методов | 12 методов | Статистически согласованный, реализованный набор | D4 — OWNER DECISION |
| Документированные блокеры | Subsamping + AC-N12 документированы | Subsamping + AC-N12/P10 документированы | Subsamping + AC-N12/P10 документированы | Честное сообщение о неудачах, не принуждение к PASS | D5 — OWNER DECISION |
| Множественное тестирование | Не указано для приёма AC-11 | Формальная политика (отдельный документ) | Формальная политика (отдельный документ) | S-01 / DEFECT-023 ОТКРЫТ (UNRESOLVED) | POLICY — OWNER DECISION REQUIRED |
| Версия кода | rc1-fixed | RC2 | RC2 (canonical per D1) | RC2 исправляет DEFECT-015 | D1 — OWNER DECISION |
| Top-level SHA-256 manifest | STALE (rc1) | Conistent (rc2) | Conistent (rc2) | REGENERATED; совпадает с code\SHA256_MANIFEST.json | D7 — TECHNICAL FIX |
| Review artifact hash (preregistration draft) | — | — | **C5E2F722…** (текущий, 60 353 байта) | `D59428C0…` — устаревшая ссылка на суперседированную версию; критик проверял C5E2 | FIXED (stale reference resolved) |

---

## 18. Versioning

В проекте используется семантическое версионирование (major.minor) для AC-11 preregistration: v1.1.0 → v1.1.1 → v1.2.0 → v1.3.0 → v1.4.0-AC11.

Следующий номер после v1.4.0-AC11 — **v1.4.1-AC11** (patch-level инкремент). Однако в workspace существуют DRAFT версии v1.4.1-RC1/RC3/RC4 (все NOT FROZEN, NOT APPROVED), и нет owner решения о канонизации какой-либо конкретной RC. Присвоение номера v1.4.1-AC11 без owner решения было бы преждевременным.

**Решение:** Версия обозначена как **VERSION PENDING**. Кандидат — v1.4.1-AC11. Финальный номер и статус присваиваются владельцем после утверждения этой preregistration и отдельно от v1.4.1-RCx DRAFT линий. Исторические версии и хеши не изменяются.

---

## 19. Запрещённые действия (в течение этой preregistration)

- Без рыночных данных; без backtests; без forward-return regressions; без Protected Holdout; без Phase G.
- Без реальных/demo/paper ордеров; без API-ключей.
- Без оптимизации параметров после просмотра результатов (длина блока, n_bootstrap зафиксированы заранее).
- Без изменения acceptance criteria, effect sizes, DGP, семян или порогов после просмотра confirmatory результатов.
- Без объявления CI coverage PASS без обеих Confirmatory A и B.
- Без post-hoc выбора метода на основе confirmatory результатов.
- Без Python встроенной `hash()` для семян.
- Без изменения stop-файлов или Research Status.
- Без отчёта NOT TESTED как PASS.
- Без принуждения FAIL к PASS где теория не поддерживает применимость.
- Без объявления блокера разрешённым без доказательств.
- Без объявления `2026112703` fresh; без повторного использования подтверждающих семян; без переключения Reading A↔B после просмотра результатов.
- Без генерации confirmatory семян на этапе подготовки.
- Без запуска каких-либо AC-11 вычислений, Confirmatory A/B, Validation A/B, Monte Carlo, bootstrap или CI расчётов.

---

## 20. Governance и критик precondition (до confirmatory)

| Предусловие | Требуется | Статус |
|-------------|-----------|--------|
| Research Status lifted с PAUSED | Да | **НЕ ВЫПОЛНЕНО** |
| `autonomous_stop.txt` адресовано per governance | Да | **НЕ ВЫПОЛНЕНО (STOP)** |
| `can_run_confirmatory = ALLOW` | Да | **НЕ ВЫПОЛНЕНО (NOT ALLOW)** |
| Independent critic signoff = APPROVED | Да | **PENDING (внешний критик)** |
| Preregistration SHA-256 записано | Да | **НЕ ВЫПОЛНЕНО (эта preregistration — DRAFT)** |
| Canonical код версия designation | Да | **DONE (RC2 per D1)** |
| Seed allocation resolved (confirm_A / confirm_B) | Да | **PENDING (fresh семена не сгенерированы)** |
| External trusted timestamp или owner waiver (M-01) | Да | **ОТСУТСТВУЕТ (только локальный timestamp)** |

Никакое confirmatory выполнение не может начаться до выполнения ВСЕХ условий. Эта preregistration НЕ авторизует, не создаёт и не симулирует никакое approval.

---

## Приложение A. Точная computation matrix: классификация всех 608 cells

Общее правило: каждая исходная ячейка (method × DGP×effect × series) имеет ровно одну классификацию. Уровни coverage (90/95/99) вычисляются для каждой включённой ячейки (атрибут, не отдельные строки). Итого: 608 ячеек = 304 (Series A) + 304 (Series B); 1824 оценки coverage (608 × 3 уровня).

Полная cell-level rekonstrukция см. в отдельном файле: `D:\ft_userdata\AC11_STAGE1_CELL_LEVEL_MATRIX.csv`.

Краткая сводка (обе серии):
- Отрицательные ДГП: 132 ячеек (66 на серию) — полностью перечислены и классифицированы (54 mandatory + 3 D3-исключения AC-N12 + 9 D5-блокера subsamping на серию, включая AC-N10).
- Положительные ДГП: 476 ячеек (238 на серию) — breakdown A/B/C/D не установлен первичными источниками; метод × DGP×effect breakdown NOT VERIFIED / OWNER DECISION REQUIRED.
- Исторические 26 некредитуемых вычислений не вычитаются из 608.

### UNRESOLVED секции матрицы (OWNER DECISION REQUIRED)

1. **AC-P10: точное C** — методы × эффекты для AC-P10 не enumerated первичными источниками; C NOT VERIFIED.
2. **Положительные DGPs P1–P8: breakdown A (mandatory) / B (subsamping блокеры)** — не enumerated первичными источниками; NOT VERIFIED / OWNER DECISION REQUIRED.
3. **AC-P9: точное D** — описательно (подтверждено), но точное число ячеек D и методы NOT VERIFIED / OWNER DECISION REQUIRED.
4. **A + B + C + D = 238 на серию** — контрольная сумма не расходится с 608, но индивидуальные значения не установлены.

---

## Приложение B. PW-HAC — Exploratory Evidence Appendix (НЕ confirmatory)

(Sм. ту же классификацию, что в исходном draft: development evidence = YES, confirmatory accepted = NO, не заменяет §12.)

---

## Приложение C. Открытые решения владельца (OWNER DECISION REQUIRED) — UNRESOLVED секции

| # | Решение | Объект | Статус | Требуется для |
|---|---------|--------|--------|---------------|
| C1 | Присвоение финальной версии preregistration (подтверждение v1.4.1-AC11 или другой номер) | Versioning | VERSION PENDING | Новая версия preregistration |
| C2 | Утверждение новой versioned preregistration | Preregistration | PENDING | Owner approval |
| C3 | Решение по S-01 / DEFECT-023 multiple testing (вариант A / B / C) | Политика множественного тестирования | **ОТКРЫТО** | READY FOR INDEPENDENT CRITIC REVIEW (блокирующее) |
| C4 | Точное C (AC-P10 методы × эффекты) | Computation matrix | NOT VERIFIED | Финальная фиксация матрицы |
| C5 | Breakdown положительных DGPs A / B / D | Computation matrix | NOT VERIFIED | Финальная фиксация матрицы |
| C6 | Positive subsamping блокеры B и per-cell execution waiver | Subsamping (D5) | NOT VERIFIED / OWNER DECISION REQUIRED | Финальная фиксация матрицы |
| C7 | Назначение независимого критика | Critic | PENDING | Critic signoff |
| C8 | Получение critic signoff = APPROVED | Critic signoff | PENDING (external critic) | Experiment Gate ALLOW; confirmatory execution |
| C9 | Установка `can_run_confirmatory = ALLOW` | Experiment Gate | NOT DONE (NOT ALLOW) | Confirmatory execution |
| C10 | Снятие Research Status с PAUSED | Research Status | NOT DONE (PAUSED) | Confirmatory execution |
| C11 | External trusted timestamp на preregistration SHA-256 (RFC3161 TSA / OpenTimestamps) или explicit owner waiver | Preregistration fixation | NOT OBTAINED | Перед confirmatory execution |
| C12 | Генерация и фиксация fresh confirmatory семян (confirm_A, confirm_B) | Seed allocation | PENDING (не на этом этапе) | Confirmatory execution |
| C13 | Выравнивание код/preregistration версий (RC1/RC2/RC4 несоответствие) | Version alignment | PENDING | Единый release bundle |

Ни одно из этих решений не может быть принято автономным агентом.

---

## Приложение D. SHA-256 и идентификация документа

| Поле | Значение |
|------|----------|
| Документ | `D:\ft_userdata\AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md` |
| Версия | VERSION PENDING (кандидат v1.4.1-AC11) |
| SHA-256 документа | **PENDING** (вычисляется после утверждения владельцем и перед любым confirmatory расчётом) |
| Базовая preregistration SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (v1.4.0-AC11) |
| Review artifact hash (исходный draft critiques) | `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` (текущий файл, 60 353 байта; `D59428C0…` — устаревшая ссылка) |
| Статус SHA-256 | Не фиксировано (документ в статусе DRAFT) |

SHA-256 будет вычислено и записано в `AC11_PREREGISTRATION_SHA256.txt` после утверждения владельцем, до любого confirmatory расчёта (§14).

---

## Приложение E. Statut отметок ремедиации Этапа 1

| Замечание критика | Статус после ремедиации |
|-------------------|-------------------------|
| 1. Artifact identity / SHA-256 (D594 vs C5E2) | РЕШЕНО — устаревшая ссылка D594; критик проверял C5E2 |
| 2. Cell-level reconstruction (единица учёта 608) | ЧАСТИЧНО — grain установлен; отрицательные ДГП верифицированы; положительные NOT VERIFIED / OWNER DECISION REQUIRED |
| 3. AC-P10 и неизвестное C | ЧАСТИЧНО — принадлежность к D3 подтверждена; точное C NOT VERIFIED / OWNER DECISION REQUIRED |
| 4. Subsamping: AC-N10 и положительные DGP | ЧАСТИЧНО — AC-N10 ∈ subsamping (VERIFIED, дефект исправлен); positive B и per-cell waiver NOT VERIFIED / OWNER DECISION REQUIRED |
| 5. DEFECT-023 / S-01 multiple testing, MC bands | НЕРЕШЕНО — ОБЯЗАТЕЛЬНЫЙ БЛОКЕР; требует owner decision (A/B/C) |

**Итоговый статус документа:** `DRAFT / VERSION PENDING / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED / NOT READY FOR INDEPENDENT CRITIC REVIEW`.

---
*Конец ремедированного чернового draft. Статус: DRAFT / VERSION PENDING / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED / NOT READY FOR INDEPENDENT CRITIC REVIEW. Никакое confirmatory выполнение не авторизовано.*
