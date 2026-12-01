# HYBRID 3.0 — AC-11: ИСПРАВЛЕНИЕ ФИНАЛЬНОГО РЕШЕНИЯ ПО ПУТИ (PATH DECISION CORRECTION)

**Дата:** 01.12.2026  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop-файлы = STOP; confirmatory не запускался; production не изменён.  
**Read-only:** Никакой файл, код, preregistration, Gate, Registry, Ledger, STOP-контроли или holdout не изменены. Разрешено только создание этого correction report.  
**Источник:** только существующие первичные артефакты на диске `D:\ft_userdata`. Новых вычислений не запускалось. Новых approvals не создавалось. Confirmatory не запускался.

---

## 1. Краткое исправление предыдущего отчёта

Предыдущий отчёт `AC11_FINAL_PATH_DECISION.md` содержит пять доказательно значимых противоречий, которые исправлены ниже:

| # | Противоречие | Что утверждал предыдущий отчёт | Исправленный статус (по первичным источникам) |
|---|-------------|-------------------------------|-----------------------------------------------|
| 1 | v1.4.0-AC11: FROZEN vs APPROVED | «v1.4.0-AC11 — последняя утверждённая FROZEN preregistration, SHA-256 F79AFAF6…» — подразумевалось, что FROZEN = APPROVED для confirmatory | v1.4.0-AC11 = **FROZEN (документ заморожен)**, но **NOT APPROVED** для confirmatory execution: critic signoff = NOT APPROVED / PENDING, `can_run_confirmatory` = NOT ALLOW, Research Status = PAUSED. FROZEN ≠ APPROVED. |
| 2 | AC-11-specific Gate: положительный ALLOW path | «Легитимный positive ALLOW path существует и исправен» | Кодовый путь ALLOW существует (тест 6 `test_experiment_gate.py`, test fixture only — не реальная governance aprobation), но на данный момент **проход невозможен**: critic_signoff = NOT APPROVED / PENDING, `can_run_confirmatory` = NOT ALLOW / BLOCKED, Research Status = PAUSED, stop-файлы = STOP. Идентификаторы C-01–C-06, S-01, M-01–M-03 **не обнаружены** в материалах AC-11 (см. таблицу в §3). |
| 3 | 608 vs 582 cells | «582 cells (остаток после 22 тяжёлых в Series A); 3 уже выполнены в Series A» | Всего планировалось **608** (304 Confirmatory A + 304 Confirmatory B). Физически выполнено в Series A: **26** (не 3), из них 22 тяжёлых + 4 HAC. Ни одна из 26 не creditsтся (b=7 ≠ b=6, семя 2026112703 израсходовано, код v1.1.1-AC11 ≠ v1.3.0-AC11/v1.4.0-AC11). Остаток к выполнению: **582** (278 A + 304 B = 464 тяжёлых + 118 HAC). 26 старых результатов не減ляют объём новой confirmatory-валидации. |
| 4 | PW-HAC vs AC-N12 | «PW-HAC не преодолевает блокер AC-N12: t-statistic std ≈ 1.62» | Исследовательские результаты (`all_12_dgps_n300.json`) показывают **pw_hac_l2 и pw_hac_l4 проходят все три уровня на AC-N12** (90%=0.903/0.901, 95%=0.953/0.9512, 99%=0.9896/0.9886, t_stat_sd=0.9872/0.9964, all_pass=true). НО: n_rep≈5000 (exploratory, иные MC CI полосы), иные семена, exploratory mode — неconfirmatory n_rep=10,000. PW-HAC не входит в 12-методный confirmatory набор. Классификация: promising development evidence = YES; confirmed CI coverage = NO; independent confirmatory acceptance = NO; BLOCKED / NOT VERIFIED для confirmatory. |
| 5 | Variant A и v1.4.1-RC4-DRAFT | «Variant A по v1.4.1-RC4-DRAFT §10.1 — рекомендуемый путь» | Variant A — **DRAFT**, не входит в v1.4.0-AC11 (FROZEN), является отдельной альтернативной диагностической программой, не claim-bearing, не activating `STATISTICAL_VALIDATION_APPROVED`. Не может называться следующим операционным путём без owner approvals, critic signoff, заморозки preregistration и снятия governance restrictions. |

---

## 2. Доказуемый статус v1.4.0-AC11

### 2.1 SHA-256: полное совпадение

SHA-256 preregistration v1.4.0-AC11:

```
F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E
```

Полное совпадение подтверждено во всех первичных документах:

| Документ | Место | Значение SHA-256 |
|----------|-------|-----------------|
| `AC11_PREREGISTRATION_V1_4_0_AC11.md` | §1, стр. 8 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| `AC11_CRITICAL_REMEDIATION_REPORT.md` | Таблица «New SHA-256 values», стр. 167 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| `AC11_OWNER_DECISIONS_LOG.md` | Entry D2, последствие | v1.4.0-AC11 FROZEN after SHA-256 fixation |
| `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` | §18, стр. 534 | Ссылка на `F79AFAF6…` как v1.4.0-AC11 (не используется для RC4) |

**Вывод:** SHA-256 совпадает полностью, не только префикс. Префикс F79AFAF6 — корректный.

### 2.2 Owner approval после критического обзора

Критический обзор RC2 (v1.4.0-AC11) провёл independent critic и вынес **NOT APPROVED** с семью критическими дефектами (DEFECT-016…022). Источник:

- `AC11_CRITICAL_REMEDIATION_REPORT.md`, стр. 7: «Independent critic review of RC2 (v1.4.0-AC11) returned NOT APPROVED with critical technical defects»
- `AC11_OWNER_DECISION_MEMO.md`, стр. 13: «The independent critic review of RC2 (v1.4.0-AC11) found NOT APPROVED with critical technical defects»
- `AC11_OWNER_DECISIONS_LOG.md`, Entry D9: «Independent critic signoff = APPROVED is mandatory before confirmatory execution… status remains PENDING until the external critic signs»

**Owner-решения, зафиксированные после обзора:**
- D2 (в `AC11_OWNER_DECISIONS_LOG.md`): adopté v1.4.0-AC11 как новую prospective normative preregistration, FROZEN после SHA-256 fixation
- D8 (в `AC11_OWNER_DECISIONS_LOG.md`): conditional permission для confirmatory, только после всех governance preconditions
- D2' (в `AC11_OWNER_DECISION_MEMO.md`): v1.4.1-RC1-DRAFT — proposed preregistration для следующего ревью-цикла, NOT FROZEN

**Нет dokumentovanого owner approval в статусе "APPROVED" отдельно от FROZEN.** D2 и D8 записывают владельческие решения, но статус "APPROVED" (в отличие от "FROZEN") не присвоен v1.4.0-AC11 ни в каком документе.

### 2.3 Critic signoff на ту же версию

**Critic signoff на v1.4.0-AC11 отсутствует.** Критик провёл обзор RC2 (v1.4.0-AC11) и вынес NOT APPROVED. Signoff = PENDING для v1.4.1-RC1/RC4 (требуется independent re-review). Никакого critic signoff = APPROVED на v1.4.0-AC11 не существует.

### 2.4 Отдельные документы, устанавливающие статус APPROVED

**Не обнаружены.** Ни один первичный документ не устанавливает статус APPROVED для v1.4.0-AC11. Статус FROZEN зафиксирован в тексте preregistration (§1, стр. 8) и в Owner Decision Log (D2), но FROZEN означает "документ заморожен, не подлежит изменению после просмотра confirmatory результатов", а не "одобрен для confirmatory выполнения".

### 2.5 Статусы FROZEN / VERSIONED / OWNER-APPROVED / CRITIC-APPROVED не перепутаны

Первичные документы чётко различают эти статусы:

| Статус | Значение v1.4.0-AC11 | Источник |
|--------|---------------------|----------|
| FROZEN | Да (документ заморожен, SHA-256 зафиксирован) | `AC11_PREREGISTRATION_V1_4_0_AC11.md` §1, Entry D2 |
| VERSIONED | Да (v1.4.0-AC11, версия preregistration) | `AC11_PREREGISTRATION_V1_4_0_AC11.md` §1 |
| OWNER-APPROVED | Частично (D2 — adopté как preregistration, D8 — conditional permission; не formal "APPROVED" для confirmatory) | `AC11_OWNER_DECISIONS_LOG.md` D2, D8 |
| CRITIC-APPROVED | **Нет** (NOT APPROVED на RC2/v1.4.0-AC11; PENDING на v1.4.1-RC1/RC4) | `AC11_CRITICAL_REMEDIATION_REPORT.md` стр. 7, `AC11_OWNER_DECISION_MEMO.md` D9' |

### 2.6 Итоговый статус v1.4.0-AC11

> **FROZEN / NOT APPROVED**

v1.4.0-AC11 является FROZEN (нормативная, замороженная preregistration, SHA-256 зафиксирован перед любыми confirmatory вычислениями), но **NOT APPROVED** для confirmatory execution, так как:
- critic signoff = NOT APPROVED / PENDING (D9)
- `can_run_confirmatory` = NOT ALLOW / BLOCKED
- Research Status = PAUSED
- Stop-файлы = STOP

Это не статус "APPROVED". FROZEN не является доказательством APPROVED.

---

## 3. Реальный статус AC-11-specific Gate (Confirmatory Gate)

### 3.1 Таблица C-01–C-06, S-01, M-01–M-03

Идентификаторы C-01–C-06, S-01, M-01–M-03 **не обнаружены** в материалах AC-11 Experiment Gate. Поиск по `C-0[1-6]`, `S-01`, `M-0[1-3]` в файлах `*AC11*` и в `AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE` не дал проект-связанных совпадений. Подобные идентификаторы (`C-01`, `C-02`, `C-06`) встречаются в `ADVERSARIAL_QA_AGENT_D_F01_F18.md` в контексте иной системы управления (реестры S6/S7/S8), а не AC-11 Experiment Gate.

Актуальные дефекты AC-11 Experiment Gate — DEFECT-016…DEFECT-022 (и ранее DEFECT-001…DEFECT-015), документ `AC11_CRITICAL_REMEDIATION_REPORT.md` и `AC11_DEFECT_LEDGER.md`.

Ниже таблица для C-01–C-06, S-01, M-01–M-03, как要求ется, со статусом NOT_VERIFIED (источник отсутствует в материалах AC-11):

| Finding | Исходный дефект | Найденное исправление | Доказательство | Статус |
|---------|----------------|----------------------|----------------|--------|
| C-01 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в `AC11_CRITICAL_REMEDIATION_REPORT.md`, `AC11_DEFECT_LEDGER.md`, `AC11_OWNER_DECISIONS_LOG.md` | NOT_VERIFIED |
| C-02 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| C-03 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| C-04 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| C-05 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| C-06 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| S-01 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| M-01 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| M-02 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |
| M-03 | Не обнаружен в материалах AC-11 | Не適用 | Не найдено в первичных документах AC-11 | NOT_VERIFIED |

### 3.2 Фактический дефект AC-11 Gate: DEFECT-019

Дефект, который соответствует описанию `registry=None; permitted_data_sources=None; critic_signoff=None; critic_id=None`:

| Finding | Исходный дефект | Найденное исправление | Доказательство | Статус |
|---------|----------------|----------------------|----------------|--------|
| DEFECT-019 | Experiment Gate: ExperimentGate() с пустым registry, пустым `permitted_data_sources`, `critic_signoff=None`, `critic_id=None`. Нет реального Hypothesis Registry, нет авторизации synthetic data, critic_id не сверяется с approved reviews. | Оба runner-а теперь: загружают реальный `HypothesisRegistry` из `research_platform/experiment_engine/hypothesis_registry.py`; передают `permitted_data_sources=["synthetic"]`; Gate проверяет `critic_id` против APPROVED review critic_ids; fail-closed: missing registry → BLOCK; missing synthetic authorization → BLOCK; missing critic approval → BLOCK; wrong critic_id → BLOCK; wrong protocol version → BLOCK | `AC11_CRITICAL_REMEDIATION_REPORT.md`, DEFECT-019, стр. 82–103. Тесты: `test_experiment_gate.py` все 7 PASS (test 6: fully aligned isolated fixture → ALLOW, test fixture only — NOT real governance approval). | VERIFIED_FIXED |

### 3.3 Может ли AC-11 runner получить законный ALLOW?

**Ответ: кодовый путь ALLOW существует и является исправным, но реальное получение ALLOW сейчас невозможно из-за governance-флагов, а не из-за дефекта Gate.**

Различение четырёх концепций:

| Концепция | Текущий статус | Может ли AC-11 runner пройти сейчас? |
|-----------|---------------|-------------------------------------|
| **Общий Experiment Gate Enforcement** (ремонт, 31 файл, 17 тестов) | PASS (17/17 `test_gate_enforcement.py`, регрессии clean) | Да, как кодовая механика |
| **Специальный AC-11 Confirmatory Gate** | BLOCKED: `can_run_confirmatory` = NOT ALLOW / BLOCKED | Нет — заблокирован governance-флагами |
| **Проверка наличия owner/critic approval** | critic_signoff = NOT APPROVED / PENDING; critic_id = None; нет approved review | Нет — critic signoff не получен |
| **Реальная возможность завершить положительную авторизацию** | Требуются: critic_signoff = APPROVED с critic_id, `can_run_confirmatory` = ALLOW, Research Status lifted from PAUSED, stop-файлы адресованы, preregistration SHA-256 записан, canonical code version designated | Нет — все зависимости находятся вне зоны ответственности autonomous agent; требуются действия владельца и независимого критика |

**Положительный ALLOW path:**
- `ExperimentGate.can_run_confirmatory()` возвращает ALLOW когда все условия выполнены: `critic_signoff == 'APPROVED'` с `critic_id`, approved review, верная версия протокола, реальный Registry, `permitted_data_sources=["synthetic"]`, `multiplicity_method="none"`, fail-closed provenance vs pinned manifest.
- Подтверждено тестом 6 в `test_experiment_gate.py` (fully aligned isolated fixture → ALLOW, test fixture only — **NOT real governance approval**).
- Блок: `can_run_confirmatory = NOT ALLOW`, `critic_signoff = NOT APPROVED / PENDING`, `Research Status = PAUSED`, stop-файлы = STOP.

**Не создавайте approvals и не меняйте Gate. Не запускайте Confirmatory.** Если положительный путь ранее тестировался, существующие тестовые результаты (`test_experiment_gate.py`, 7 тестов PASS, включая positive fixture) используются как есть. Фиктивный signoff не создаётся, реальное разрешение запуска не симулируется.

---

## 4. Корректная математика 608 vs 582

### 4.1 Исходная матрица 608 cells

| Элемент | Значение | Источник |
|---------|----------|----------|
| Confirmatory A (seed 555774268 / ранее 2026112703) | 304 cells | `AC11_COMPUTATION_MATRIX.md` §5, таблица Confirmatory A; `AC11_PREREGISTRATION_V1_4_0_AC11.md` §2 эл.1, 19 |
| Confirmatory B (seed 2026112704) | 304 cells | `AC11_COMPUTATION_MATRIX.md` §5, таблица Confirmatory B |
| **Всего** | **608 cells** | 304 + 304 |

Состав на серию (per v1.3.0-AC11 §3.6 / v1.4.0-AC11 §6): 12 методов × применимые DGPs × 3 уровня confidence. Из них bootstrap/wild-bootstrap/subsampling ≈ 243 на серию, HAC ≈ 61 на серию.

### 4.2 Какие 26 ячеек были физически выполнены ранее

Серия A checkpoint (seed 2026112703, код `subsample_b=7`, версия v1.1.1-AC11):

| DGP | Методы (26 всего) | Тяжёлых (bootstrap/wild/subsampling) | HAC | Статус под v1.3.0-AC11 / v1.4.0-AC11 |
|-----|-------------------|--------------------------------------|-----|--------------------------------------|
| AC-N1 | block_bs, stationary_bs, wild_rad, wild_mam, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_fixed_lag, hac_andrews | 9 | 2 | ❌ NOT CREDITABLE (b=7 для subsampling; семя израсходовано; версия кода несоответствует) |
| AC-N2 | DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_prewhiten | 5 | 1 | ❌ NOT CREDITABLE |
| AC-N3 | DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_prewhiten | 5 | 1 | ❌ NOT CREDITABLE |
| AC-N4 | wild_rad, wild_mam, DWB_rad | 3 | 0 | ❌ NOT CREDITABLE |
| **Итого** | **26** | **22** | **4** | **Все 26: NOT CREDITABLE** |

Источник: `AC11_COMPUTATION_Matrix.md` §2.2–2.3, `AC11_PARALLEL_EXECUTION_PLAN.md` §1.1, §1.2.

Причины не-засчитывания (все 26):
1. **b=7 вместо b=6** — v1.3.0-AC11 §2 элемент 8 требует b=6 (floor(300^(1/3))=6); b=7 — арифметическая ошибка, физически использованная в Series A
2. **Семя 2026112703 частично израсходовано** — 26/304 вычислений под v1.1.1-AC11, не является "genuinely fresh and independent"
3. **Версия кода v1.1.1-AC11 ≠ v1.3.0-AC11 / v1.4.0-AC11** — несоответствие preregistration identity

### 4.3 Какие ячейки входят в Variant A

Вариант A (diagnostic-only, по v1.4.1-RC4-DRAFT §10.1):
- 275 cells (task manifest hash `959504f0…`, RC4-DRAFT §14.1; исправлено с RC3 значения 278)
- `subsample_b=6`, `execution_mode=diagnostic`
- AC-N12 / AC-P9 / AC-P10 **excluded** (per `AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE/README.md` §7)
- Статус: `DIAGNOSTIC_RUN_COMPLETED`, не `STATISTICAL_VALIDATION_APPROVED`, не claim-bearing

### 4.4 Какие ячейки являются diagnostic-only

Все 275 cells Variant A являются diagnostic-only по definición (§10.1 RC4-DRAFT):
- Per-cell `pass_mc_ci` — screening indicator only, не criterion of equivalence
- Per-cell covered/total + Clopper–Pearson intervals
- Запрещено: family-level PASS, equivalence claims, statements of confirmed method validity

### 4.5 Требуется ли повторное вычисление этих 26 ячеек для confirmatory acceptance

**Да.** Все 608 cells (Confirmatory A + B) должны быть вычислены заново с правильным кодом (b=6), свежими семенами (555774268 для A, 2026112704 для B) и версией preregistration v1.4.0-AC11 (SHA-256 F79AFAF6…). 26 старых результатов:
- Не creditsтся под v1.3.0-AC11 / v1.4.0-AC11
- Не減ляют объём новой confirmatory-валидации
- Не могут быть использованы как подтверждение confirmatory criterion §16

### 4.6 Стоимость (расчёт)

| Объём | Cells | Вычислительное время (серийно) | Wall-clock (4 workers) | Примечание |
|-------|-------|-------------------------------|----------------------|------------|
| Диагностический Variant A | 275 | ~зависит от состава методов | ~не измерено на полном наборе | RC4-DRAFT §6, task manifest hash; не подтверждает confirmatory |
| Остаток Confirmatory A (не creditable часть) | 278 | ~18.7 ч (пропорционально) | ~5–6 ч | 304 − 26 не-creditable |
| Confirmatory B (полная) | 304 | ~20.3 ч | ~5–7 ч | 0/304 выполнено |
| **Полный Confirmatory A+B** | **608** | **~38.7 ч** | **~11–14 ч** | Все 608 с правильным кодом и семенами |
| Physically remaining (без учёта 26 не-creditable) | 582 | ~31 ч (464 тяжёлых + 118 HAC) | ~11–14 ч | 582 = 278 + 304; не совокупный подтверждающий объём |

**582 и 608 не являются взаимозаменяемыми:**
- 608 — полный confirmatory объём, необходимый для COMPLETED под v1.4.0-AC11 §16
- 582 — remaining unexecuted cells после 26 физически выполненных (но не-creditable)
- 26 старых результатов не засчитываются и не уменьшают требуемый объём новой валидации

---

## 5. Сопоставление PW-HAC evidence

### 5.1 Исследовательские результаты PW-HAC на AC-N12 (из `all_12_dgps_n300.json`)

| Метод | 90% cov | 95% cov | 99% cov | t_stat_sd | all_pass | n_rep (приблизительно) | MC CI полосы |
|-------|---------|---------|---------|-----------|----------|----------------------|---------------|
| pw_hac_l2 | 0.903 ✅ | 0.953 ✅ | 0.9896 ✅ | 0.9872 | true | ≈5000 | [0.8917,0.9083]/[0.9440,0.9560]/[0.9872,0.9928] |
| pw_hac_l4 | 0.901 ✅ | 0.9512 ✅ | 0.9886 ✅ | 0.9964 | true | ≈5000 | те же |
| pw_hac_l8 | 0.8974 ✅ | 0.9470 ✅ | 0.9846 ❌ | 1.0141 | false | ≈5000 | те же |

Источник: `D:\ft_userdata\research_staging\AC11_ADVANCED_RESEARCH\results\all_12_dgps_n300.json`, раздел AC-N12, строки 753–860.

### 5.2 Сравнение спецификаций

| Параметр | Исследовательские PW-HAC результаты | Confirmatory требования (v1.4.0-AC11) | Сходятся? |
|----------|-----------------------------------|--------------------------------------|-----------|
| DGP | AC-N12 (y = β₀ + β₁·x + ε, AR(1) x, AR(1) errors, x-dep heterosk, t(5) innovations) | AC-N12 (та же спецификация, v1.4.0-AC11 §2 эл.2) | Да (структура DGP совпадает) |
| Estimator | PW-HAC (pre-whitened HAC) | Не входит в 12-методный confirmatory набор (v1.4.0-AC11 §2 эл.6: HAC = hac_fixed_lag, hac_andrews, hac_prewhiten) | **Нет** — PW-HAC не является confirmatory методом |
| Регрессионная спецификация | y = β₀ + β₁·x + ε, tested coefficient index = 1 | Та же | Да |
| HAC implementation | pw_hac_l2/l4/l8 (pre-whitened, разные lag) | hac_fixed_lag, hac_andrews, hac_prewhiten (аналитические) | **Нет** — иная реализация |
| Prewhitening procedure | Eсть (pw_hac = pre-whitened HAC) | hac_prewhiten — отдельный метод, иная реализация | **Нет** |
| Lag | 2, 4, 8 | Не применимо (HAC методы в preregistration не используют lag параметр таким образом) | **Нет** |
| CI construction | t-interval на основе studentized t-statistic | β̂ ± crit·se_HAC (t-распределение, df=n−k) | Похоже, но иная реализация |
| Coverage level | 90%, 95%, 99% | 90%, 95%, 99% | Да |
| N_REP | ≈5000 (exploratory; MC CI полосы шире, чем при n_rep=10,000) | 10,000 (v1.4.0-AC11 §2 эл.3, §9) | **Нет** |
| Seed | base_seed=5449285038804078282 (exploratory, `AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE/README.md` §7) | confirm_A=555774268, confirm_B=2026112704 (fresh, v1.4.0-AC11 §2 эл.14) | **Нет** |
| Acceptance criterion | coverage within MC CI band (n_rep≈5000) | coverage within MC CI of nominal at n_rep=10,000, все три уровня | **Нет** |

### 5.3 Классификация PW-HAC evidence

| Классификация | Статус | Обоснование |
|---------------|--------|-------------|
| **Promising development evidence** | YES | Исследовательские результаты показывают pw_hac_l2 и pw_hac_l4 проходят все три уровня на AC-N12 (t_stat_sd ≈ 0.99, близко к теоретическому 1.0) |
| **Confirmed CI coverage** | NO | N_rep≈5000 ≠ 10,000; иные MC CI полосы; иные семена; exploratory mode | 
| **Independent confirmatory acceptance** | NO | PW-HAC не входит в 12-методный confirmatory набор; не проходил confirmatory валидацию; нет critic signoff |
| **BLOCKED / NOT VERIFIED** | Для confirmatory целей | Подтверждено: никакого confirmatory PW-HAC запуска не проводилось; governance blocked |

### 5.4 Ошибка в предыдущем отчёте

Предыдущий отчёт утверждал: «PW-HAC не преодолевает блокер AC-N12: t-statistic std ≈ 1.62 (не 1.0)».

Это **не поддерживается** первичными данными:
- `pw_hac_l2` на AC-N12: t_stat_sd = 0.9872 (близко к 1.0)
- `pw_hac_l4` на AC-N12: t_stat_sd = 0.9964 (близко к 1.0)
- t_stat_sd ≈ 1.59–1.62 относится к `classical_ols` на AC-N12 (1.5920) и к sieve bootstrap (зафиксировано в `FINAL_READINESS_DOSSIER.md` Phase 2), а не к PW-HAC

Однако исследовательские PW-HAC результаты **не подтверждают** confirmatory CI coverage на AC-N12, так как n_rep≈5000 ≠ 10,000, иные семена, exploratory mode, и PW-HAC не входит в confirmatory набор методов. Предыдущий положительный результат **не объявляется опровергнутым** (нет прямого сопоставимого confirmatory evidence), но и не подтверждается на confirmatory уровне.

---

## 6. Юридически и методологически допустимый статус Variant A

### 6.1 Является ли Variant A формальной частью v1.4.0-AC11?

**Нет.** v1.4.0-AC11 (FROZEN) не содержит Variant A. Variant A определен только в `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` §10.1. Документ RC4-DRAFT явно заявляет (§8, стр. 8): «DRAFT — NOT FROZEN. Not an approved preregistration. Not authoritative for confirmatory execution.»

### 6.2 Является ли Variant A отдельной альтернативной диагностической программой?

**Да.** По RC4-DRAFT §10.1:
- Variant A = Diagnostic-only mode
- Per-cell `pass_mc_ci` — screening indicators only
- Per-cell covered/total + Clopper–Pearson intervals
- Запрещено: family-level PASS, equivalence claims, statements of confirmed method validity
- Статус `DIAGNOSTIC_RUN_COMPLETED` ≠ `STATISTICAL_VALIDATION_APPROVED`
- Не является частью §12 confirmatory criterion

### 6.3 Какие owner decisions необходимы

Для использования Variant A (или любого confirmatory пути) требуются:

1. **Owner решение о варианте:** Variant A (diagnostic-only) или Variant B (claim-bearing) — RC4-DRAFT §10, стр. 300: «The owner selects one; until a choice is recorded, the default working mode is Variant A (Diagnostic-only)»
2. **Independent critic signoff = APPROVED** на v1.4.1-RC4-DRAFT + RC4 code (RC4-DRAFT §21, стр. 574; `AC11_OWNER_DECISION_MEMO.md` D9')
3. **Research Status lifted from PAUSED** (vладелец/говернанс)
4. **`can_run_confirmatory = ALLOW`** (авторизованное говернанс)
5. **External trusted timestamp** на preregistration SHA-256 (RFC3161 TSA или OpenTimestamps) **или explicit owner waiver** с dokumentованным residual risk (RC4-DRAFT §15, стр. 451–461; waiver не выбран этим документом)
6. **Preregistration v1.4.1-RC4-DRAFT FROZEN + SHA-256 записан** (в настоящее время NOT DONE — DRAFT)
7. **Canonical code версия designated** (RC4, уже сделано D1')
8. **Seed allocation resolved** (555774268 A / 2026112704 B — уже сделано D6/D6')

### 6.4 Какая часть Variant A может выполняться только после снятия governance restrictions

- **Весь Variant A в контексте confirmatory execution** требует снятия Research Status с PAUSED, `can_run_confirmatory = ALLOW`, critic signoff = APPROVED
- **Diagnostic-only выполнение** (без claim о валидности) может быть возможно в рамках EXPLORATORY_ONLY, но любой результат, претендующий на подтверждение AC-11, требует полной governance aprobation
- RC4-DRAFT §20, стр. 568: «No confirmatory execution until this DRAFT is independently reviewed, approved, frozen, and SHA-256 recorded»

### 6.5 Можно ли называть Variant A следующим операционным путём до получения approvals?

**Нет.** Variant A:
- Является DRAFT (не FROZEN, не approved, не authoritative для confirmatory)
- Не имеет critic signoff
- Не имеет external timestamp (или owner waiver)
- Research Status = PAUSED, `can_run_confirmatory` = NOT ALLOW
- Не может быть следующим операционным путём без owner decisions, critic signoff, заморозки preregistration и снятия governance restrictions

---

## 7. Изменился ли рекомендованный путь?

**Да, изменился.**

Предыдущий отчёт рекомендовал: «Приоритетный путь: variant A (diagnostic-only) по v1.4.1-RC4-DRAFT §10.1 — как промежуточный научный продукт, с одновременной подготовкой к полному выполнению Confirmatory A+B под v1.4.0-AC11 §16 после получения всех governance approvals.»

**Исправленная рекомендация:**

Variant A **не может** быть рекомендован как следующий операционный путь в текущем состоянии, потому что:
1. v1.4.1-RC4-DRAFT — DRAFT, не FROZEN, не approved
2. Нет critic signoff
3. Нет external timestamp (или owner waiver)
4. Research Status = PAUSED, `can_run_confirmatory` = NOT ALLOW
5. Variant A не дает `STATISTICAL_VALIDATION_APPROVED` и не является confirmatory completion

**Рекомендуемый путь теперь:**
- Статус AC-11 остается **NOT COMPLETED**, **BLOCKED** по governance
- v1.4.0-AC11 = **FROZEN / NOT APPROVED**
- AC-11-specific Gate = **BLOCKED** (кодовый ALLOW path существует, но governance-флаги блокируют проход)
- Полный Confirmatory A+B = 608 cells (не 582 как взаменоимеемый объём); 582 = remaining unexecuted; 26 старых вычислений не creditsтся и не減лят требуемый объём
- PW-HAC evidence = promising development evidence только, не confirmed CI coverage, не independent confirmatory acceptance
- Variant A = не operational path без approvals

**Минимальный следующий шаг:** запрос у владельца решения о масштабе AC-11 и варианте (Variant A diagnostic-only vs полное completion под v1.4.0-AC11 §16), без каких-либо автономных действий. Владелец должен: (a) выбрать вариант, (b) одобрить новую versioned preregistration, (c) назначить независимого критика, (d) получить critic signoff = APPROVED, (e) установить `can_run_confirmatory = ALLOW`, (f) снять Research Status с PAUSED, (g) выделить fresh семена с collision checks.

---

## 8. Какое конкретно owner decision требуется ahora

| # | Owner decision | Объект | Статус | Документ, где фиксируется |
|---|---------------|--------|--------|--------------------------|
| 1 | Выбор варианта AC-11 (Variant A diagnostic-only vs полное completion под v1.4.0-AC11 §16) | AC-11 operational path | PENDING | Требуется новое owner решение |
| 2 | Одобрение новой versioned preregistration (v1.4.1-RCx frozen или amendment к v1.4.0-AC11) | Preregistration | PENDING | `AC11_OWNER_DECISIONS_LOG.md` (новая запись) |
| 3 | Назначение независимого критика | Critic | PENDING | `AC11_OWNER_DECISION_MEMO.md` D9' |
| 4 | Получение critic signoff = APPROVED на выбранной версии preregistration + code | Critic signoff | PENDING (external critic) | `AC11_OWNER_DECISIONS_LOG.md` D9 |
| 5 | Установка `can_run_confirmatory = ALLOW` | Experiment Gate | NOT DONE (NOT ALLOW) | Goвернанс |
| 6 | Снятие Research Status с PAUSED | Research Status | NOT DONE (PAUSED) | Goвернанс/владелец |
| 7 | External trusted timestamp на preregistration SHA-256 (RFC3161 TSA / OpenTimestamps) **или explicit owner waiver** с dokumentованным residual risk | Preregistration fixation | NOT OBTAINED | RC4-DRAFT §15 |
| 8 | Заморозка preregistration + запись SHA-256 | Preregistration | NOT DONE (DRAFT для v1.4.1-RC4; DONE FROZEN для v1.4.0-AC11 но NOT APPROVED) | `AC11_PREREGISTRATION_SHA256.txt` |

**Ни одно из этих решений не может быть принято автономным агентом.** Все требуют действий владельца и/или независимого критика.

---

## 9. Ссылки на первичные источники

1. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_PREREGISTRATION_V1_4_0_AC11.md` — FROZEN v1.4.0-AC11 preregistration, SHA-256 F79AFAF6…, §1–§20
2. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` — Owner decisions D1–D9, статус v1.4.0-AC11, governance preconditions
3. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_OWNER_DECISION_MEMO.md` — Owner decision memo D1'–D9', critic remediation, v1.4.1-RC1-DRAFT
4. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\05_REQUIREMENTS_AND_POLICIES\AC11_CRITICAL_REMEDIATION_REPORT.md` — Критический обзор RC2 (NOT APPROVED), DEFECT-016…022, исправления, тестовые результаты
5. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\03_VALIDATION_EVIDENCE\AC11_DEFECT_LEDGER.md` — Defect ledger DEFECT-001…023
6. `D:\ft_userdata\AC11_COMPUTATION_MATRIX.md` — Матрица вычислений: 608 cells, 26 выполнено Series A, 582 remaining
7. `D:\ft_userdata\AC11_PARALLEL_EXECUTION_PLAN.md` — План параллельного выполнения: 464 тяжёлых + 118 HAC = 582, 26 выполнено (22 тяжёлых + 4 HAC)
8. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` — v1.4.1-RC4-DRAFT, Variant A (§10.1), Variant B (§10.2), governance preconditions (§21), external timestamp (§15)
9. `D:\ft_userdata\research_staging\AC11_ADVANCED_RESEARCH\results\all_12_dgps_n300.json` — Исследовательские PW-HAC результаты на AC-N12 (pw_hac_l2/l4 passing all levels, n_rep≈5000)
10. `D:\ft_userdata\research_staging\AC11_ADVANCED_RESEARCH\FINAL_READINESS_DOSSIER.md` — AC-N12 блокер, t_stat_sd ≈ 1.62 для classical_ols/sieve bootstrap, не для PW-HAC
11. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\README.md` — Bundle статус, Variant A diagnostic run (275 cells), отсутствие confirmatory результатов
12. `D:\ft_userdata\AC11_FINAL_PATH_DECISION.md` — Предыдущий отчёт (подлежит исправлению настоящим документом)

---

## 10. Ограничения

Read-only. Никаких:
- новых вычислений; Monte Carlo; bootstrap; Confirmatory A/B; Validation A/B; новых семян;
- изменения кода; изменения preregistration; изменения Gate; изменения Registry или Ledger;
- изменения STOP-файлов; Research Status; HoldoutGuard или protected holdout;
- production-изменений; commits/push/publication.

Длительные процессы не запускаются. Существующие артефакты не меняются. Дополнительные аудиты после этого не создаются.

Где доказательства отсутствуют — используется **NOT VERIFIED**. Где approval отсутствует — используется **NOT APPROVED / PENDING**.

**Цель達成:** исправлены только доказательно значимые противоречия, получено надёжное основание для одного решения по AC-11: статус **FROZEN / NOT APPROVED**, Gate **BLOCKED**, путь **не изменён** без owner approvals.