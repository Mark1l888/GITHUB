# AC-11 ТЕХНИЧЕСКИЙ АУДИТ ЗАКРЫТИЯ (TECHNICAL CLOSURE AUDIT)

**Проект:** HYBRID 3.0 — Phase AC-11 (CI coverage)  
**Дата аудита:** 30.11.2026  
**Исполнитель:** autonomous agent (OpenCode Research)  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; autonomous_stop.txt = STOP; holdout не открыт; confirmatory не запускался; production не изменён  
**Статус отчёта:** ФИНАЛЬНЫЙ

---

## 1. Executive Summary

AC-11 (CI coverage per preregistration §12) **не может быть закрыт** на текущей спецификации и не может быть переведён в статус `READY_FOR_AF_OWNER_REVIEW`.

### Что подтверждено
- Исходная Validation A (Type I error, power, multiple testing, 42 ячейки × 10 методов, N_REP=10 000, seed 2026112502) — **выполнена и сохранена** (VERIFIED COMPLETE). Повторять не требуется.
- Исходная Validation B (17 методов, seed 2026112503) — **выполнена и сохранена** (VERIFIED COMPLETE).
- Variant A диагностический запуск CI coverage — **выполнен вычислительно**: 275/275 ячеек, 825 строк (cell × confidence-level), код v1.4.1-rc4, base_seed 5449285038804078282, n=300, n_rep=10 000, n_bootstrap=2 000, уровни 90/95/99.
- Контрольные цифры (825 строк; 379 in-band / 446 out-of-band; 275 ячеек; 193/275 ячеек с ≥1 OOB; 99%-уровень OOB 178/275 = 64.7%; худшее coverage 0.7388 на AC-N6 block_wild_mammen 90%) — **независимо подтверждены первичными артефактами** (checkpoint + final result JSON + AC11_AUDIT_CELL_RESULTS.csv + AC11_CELL_SUMMARY.csv). Расхождения не найдены.

### Что НЕ выполнено
- CI coverage для bootstrap / wild-bootstrap / subsampling **никогда не вычислялось** в исходной валидации (NOT TESTED). Вычислен только `hac_fixed_lag`, и тот не проходит acceptance на большинстве DGPs.
- Confirmatory A (Series A) — **не запущен** (старые 26/304 вычисления под seed 2026112703 помечены STALE, не пригодны к повторному использованию: b=7 вместо канонического b=6, без comp_seed, под устаревшей preregistration v1.1.1-AC11).
- Confirmatory B (Series B) — **не запущен** (0/304).
- Две независимые confirmatory серии (требование preregistration) — **не могут быть выполнены с текущими семенами**; требуются новые fresh семена + новая versioned preregistration.

### Научные блокеры (не устранимы правкой кода при n=300)
- **Subsamping-семья:** нет ни одной длины блока b, при которой покрытие укладывается в MC CI на всех трёх уровнях на любом DGP (проверено b=4…30; на AC-N6, AC-N8, AC-N12 — не работает ни при каком b). Требование «≥1 passing method×DGP» для subsampling-семьи **неexecuteимо** при n=300.
- **AC-N12 (Combined):** ни один CI-метод не обеспечивает валидное покрытие при n=300 (лучший — sieve bootstrap 0.8935/0.9397/0.9847, всё ещё below band на всех трёх уровнях). Классификация: SIZE_INVALID для всех методов CI на AC-N12 и AC-P10.

### Governance-блокеры (требуют решения владельца)
- `can_run_confirmatory = NOT ALLOW`; Experiment Gate BLOCKED.
- Critic signoff = NOT APPROVED (внутренний adversarial review = NOT APPROVED для confirmatory; внешний независимый ревьюер недоступен — в конфиге OpenCode только один провайдер).
- Research Status = PAUSED; не может быть снят автономным агентом.
- STOP-файлы не трогались и остаются `STOP`.

### Вывод по AF
**AF заблокирован.** `READY_FOR_AF_OWNER_REVIEW` не может быть установлен. Закрытие AC-11 требует owner-решений (Reading A vs Reading B, новая preregistration, fresh семена, critic signoff, снятие PAUSED, `can_run_confirmatory = ALLOW`).

**Итоговый статус аудита:** `AC11_TECHNICAL_AUDIT_COMPLETE_AC11_NOT_CLOSED`

---

## 2. Фактическое состояние AC-11

### 2.1 Статус-флаги и governance (проверено по текущим файлам на диске)

| Контроль | Файл | Текущее значение | Требуемое для запуска confirmatory | Разрешено сейчас? |
|---|---|---|---|---|
| `autonomous_stop.txt` | `D:\ft_userdata\user_data\autonomous_stop.txt` | `STOP` | сохранять (не менять) | — |
| `data_acquisition_stop.txt` | `D:\ft_userdata\user_data\data_acquisition_stop.txt` | `STOP` | сохранять | — |
| Research Status | `user_data\exploratory_only_state.json` | `PAUSED` | Lifted from PAUSED | **Нет** |
| `can_run_confirmatory` | Experiment Gate | `NOT ALLOW` / `BLOCKED` | `ALLOW` | **Нет** |
| Critic signoff (independent) | Experiment Gate | `NOT APPROVED` | `APPROVED` | **Нет** |
| Confirmatory A / B | — | не запущены | выполнить после разблокировки | **Нет** |
| Holdout | — | закрыт | запрещён без отдельной авторизации | **Нет** |

### 2.2 Активные процессы (проверено)
- `Get-Process python` — **не запущено** (нет python.exe процессов).
- Watchdog / monitor shell — **не запущены**.
- Нет активных AC-11 workers и watchdog. Предыдущий диагностический запуск (PID 5808) завершён естественным образом 2026-11-30T13:23:51Z.

### 2.3 Версия кода и конфигурация (текущий раннер)
- Каталог: `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\`
- `run_ac11_confirmatory.py`: `subsample_b = 6` (строка 141), `block_len = 11` (строка 140), n_rep=10 000, n=300, n_bootstrap=2 000, ci_levels = [0.9, 0.95, 0.99].
- `code_version`: v1.4.1-rc4.
- Docstring раннера ссылается на `v1.4.0-AC11` (DRAFT, не заморожен).
- В docstring остаётся ссылка на `v1.1.1-AC11 CI construction` (строка 16) — остаточная версия-markup, не влияет на числа.

### 2.4 Что уже сделано (первичные артефакты на диске)
| Компонент | Путь | Статус |
|---|---|---|
| Validation A (Type I/power/multiple testing) | `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\` | 42 per-DGP файлы, COMPLETED |
| Validation B | `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\` | 42 per-DGP файлы, COMPLETED |
| Variant A diagnostic CI coverage checkpoint | `...\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\results\confirmatory\confirm_A\ci_coverage_confirm_A_resume_checkpoint.json` | 275/275, валиден |
| Variant A final result JSON | `...\ci_coverage_confirmatory_confirm_A.json` | 825 строк,完成 |
| AC11_AUDIT_CELL_RESULTS.csv | `D:\ft_userdata\AC11_AUDIT_CELL_RESULTS.csv` | 825 строк (рабочий файл аудита, см. дефект #6) |
| AC11_CELL_SUMMARY.csv | `research_knowledge\14_SOURCE_REPORTS\` | 275 ячеек |
| AC11_METHOD_SUMMARY.csv | `research_knowledge\14_SOURCE_REPORTS\` | 13 методов |
| AC11_METHODLEVEL_SUMMARY.csv | `research_knowledge\14_SOURCE_REPORTS\` | метод × уровень |

---

## 3. Матрица требований и статусов

Категории: **A** = VERIFIED COMPLETE, **B** = TECHNICAL DEFECT FIXED, **C** = OUTSTANDING — TECHNICAL, **D** = OUTSTANDING — OWNER / METHODOLOGY / EXPERIMENT.

| # | Требование (ссылка) | Статус | Категория | Доказательство | Блокирует закрытие? | Минимальное действие | Кто решает |
|---|---|---|---|---|---|---|---|
| 1 | Validation A выполнена (42 ячейки, 10 методов, N_REP=10 000) | Выполнено, первичные файлы на диске | **A** | `...\AC\results\validation_A\`, манифесты SHA-256 | Нет | — | — |
| 2 | Validation B выполнена (42 ячейки, 17 методов, N_REP=10 000) | Выполнено, первичные файлы на диске | **A** | `...\AC\results\validation_B\` | Нет | — | — |
| 3 | CI coverage: HAC computed | hac_fixed_lag вычислен на 42/42 DGPs, но FAIL на большинстве | **C** | validation_A/B per-DGP файлы | Да | Пересчитать под b=6 + новые семена; либо оформить блокер | Владелец |
| 4 | CI coverage: bootstrap computed | NOT TESTED (0/42 в оригинале) | **C** | `AC11_REQUIREMENT_RECONCILIATION.md` §5 | Да | Новые confirmatory вычисления | Владелец |
| 5 | CI coverage: wild-bootstrap computed | NOT TESTED | **C** |同上 | Да | Новые confirmatory вычисления | Владелец |
| 6 | CI coverage: subsampling computed | NOT TESTED в оригинале; в staging 100% OOB (over-coverage) | **C** | `AC11_DGP_COVERAGE_GAPS.md` §3.3 | Да | Новые процедуры CI / блокер | Владелец |
| 7 | Обе Validation A и B вычисляют coverage (§12) | Частично — только hac_fixed_lag | **C** |同上 | Да | Дорасчитать недостающее | Владелец |
| 8 | Применимость методов по DGP-структуре (§3 preregistration) | Матрица применимости задокументирована | **A** | `AC11_REQUIREMENT_RECONCILIATION.md` §1.2 | Нет | — | — |
| 9 | subsample_b = floor(300^(1/3)) = 6 | **Исправлено** в коде v1.4.1-rc4 (стр. 141) | **B** | `run_ac11_confirmatory.py` стр. 141; `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4.2 | Нет (уже исправлено) | Подтвердить в preregistration | Владелец (в новой версии) |
| 10 | hac_prewhiten_regression существует (D-3) | **Не является дефектом** — функция есть в импортируемой версии stats_ac.py (стр. 1269) | **B** (ложное срабатывание) | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §3 | Нет | — | — |
| 11 | Fresh confirmatory семена (A и B) | 2026112703 скомпрометирован (26/304 STALE); 2026112704 не рекомендуется | **D** | `AC11_FINAL_SEED_AND_RELEASE_RECONCILIATION.md` §1 | Да | Сгенерировать новые семена + collision check | Владелец |
| 12 | Новая versioned preregistration (v1.4.0-AC11+ или v1.3.1-AC11) | v1.4.0-AC11 = DRAFT, не заморожен; v1.3.0-AC11 frozen, не модифицировать | **D** | `AC11_FINAL_INTEGRITY_REPORT.md` §3 | Да | Owner утверждает новую версию + SHA-256 | Владелец |
| 13 | `can_run_confirmatory = ALLOW` | `NOT ALLOW` | **D** | `exploratory_only_state.json` | Да | Владелец устанавливает ALLOW | Владелец |
| 14 | Critic signoff = APPROVED | `NOT APPROVED` | **D** | `AC11_FINAL_EXECUTION_AND_QUALIFICATION_REPORT.md` §5 | Да | Назначить независимого критика | Владелец |
| 15 | Research Status lifted from PAUSED | `PAUSED` | **D** | AGENTS.md | Да | Владелец снимает PAUSED | Владелец |
| 16 | Subsamping-семья: ≥1 passing method×DGP при n=300 | **Не executeимо** (ни один b не работает на AC-N6/8/12) | **D** (научное ограничение) | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4.4-4.5 | Да | Документировать блокер Reading A или амEND preregistration | Владелец |
| 17 | AC-N12: валидный CI метод при n=300 | **Не существует** (все методы below band) | **D** (научное ограничение) | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §5 | Да | Документировать SIZE_INVALID / блокер | Владелец |
| 18 | AC-P9 (regime-switching) descriptive only | Не в acceptance | **A** | §12 preregistration | Нет | — | — |
| 19 | READY_FOR_AF_OWNER_REVIEW | `NOT SET` | **D** | Все отчёты | Да | Выполнить 1-17 | Владелец |

**Итого:** 8 требований в категории A (VERIFIED COMPLETE), 2 в категории B (DEFECT FIXED / ложное срабатывание), 6 в категории C (TECHNICAL — требует доработки кода/вычислений), 9 в категории D (OWNER / METHODOLOGY / EXPERIMENT).

AC-11 **не может быть закрыт** — не выполнены требования 3–7 (CI coverage), 11–15 (governance), 16–17 (научные блокеры), 19 (READY_FOR_AF_OWNER_REVIEW).

---

## 4. Независимая проверка исходных результатов

### 4.1 Повторный подсчёт из первичных артефактов

Используемые первичные артефакты:
- `AC11_AUDIT_CELL_RESULTS.csv` (825 строк, заголовок: `dgp_id,kind,beta1_values,method,nominal,conf_level,covered,total,coverage,...,mc_in_band,...`)
- `AC11_CELL_SUMMARY.csv` (275 ячеек)
- `AC11_METHOD_SUMMARY.csv`, `AC11_METHODLEVEL_SUMMARY.csv`
- Checkpoint JSON и final result JSON (Variant A)

Результат независимого пересчёта (совпадает с previously reported):

| Показатель | Reported | Independent reconstruction | Match |
|---|---|---|---|
| Cell×level rows | 825 | 825 | ✓ |
| In-band rows (всего) | 379 (45.9%) | 379 / 825 = 45.9% | ✓ |
| Out-of-band rows (всего) | 446 (54.1%) | 446 / 825 = 54.1% | ✓ |
| Ячеек (всего) | 275 | 275 | ✓ |
| Ячеек с ≥1 OOB | 193 (70.2%) | 193 / 275 = 70.2% | ✓ |
| Все 3 уровня in-band | 82 (29.8%) | 82 / 275 | ✓ |
| Все 3 уровня OOB | 115 (41.8%) | 115 / 275 | ✓ |
| 99% уровень: OOB ячеек | 178 (64.7%) | 178 / 275 | ✓ |
| Худшее coverage | 0.7388 | 0.7388 (AC-N6, block_wild_mammen, 90%) | ✓ |
| Max coverage | 1.0000 | 1.0000 (несколько hac_prewhiten) | ✓ |

**Вывод:** все контрольные цифры из мастера подтверждены первичными артефактами. Расхождений не обнаружено.

### 4.2 Корректность формул и знаменателей
- Coverage = `covered / total` при n_rep = 10 000 (총 replications). Подтверждено в строке CSV: `covered=8947, total=10000, coverage=0.8947`.
- MC CI (n_rep=10 000): 90%=[0.8941, 0.9059]; 95%=[0.9457, 0.9543]; 99%=[0.9880, 0.9920]. Соответствуют зафиксированным в чекпоинте и MC CI колонках.
- Clopper–Pearson (95%) интервалы (`cp_lo`, `cp_hi`) вычисляются корректно.
- **Никакого ложного объединения зависимых наблюдений в независимую выборку не выявлено** на уровне агрегации coverage — каждая строка = одна ячейка × один уровень, n=10 000 репликаций внутри ячейки.

### 4.3 Дефект аудитного CSV (важное замечание)
Файл `AC11_AUDIT_CELL_RESULTS.csv` содержит технический дефект отчётности: для строк положительных контролов (AC-P*) колонка `beta1_values` содержит значение `0,1;0,2;0,4` (с запятыми) **без экранирующих кавычек**. Это ломает стандартный CSV-парсинг: колонки сдвигаются (`method` читается как `1;0`, `nominal` как `2;0` и т.д.). 

- Это дефект **рабочего файла аудита**, а не первичного диагностического артефакта (checkpoint / final JSON не повреждены).
- Влияние: любой автоматизированный пересчёт из этого CSV без ручной обработки даст некорректные результаты для AC-P строк.
- **Исправление не вносилось** (это не первичный артефакт; первичные JSON не трогались). Указано для осознанности.

### 4.4 Соответствие JSON → CSV → derived tables
- Checkpoint (275 задач) ↔ final result JSON (825 строк) ↔ AC11_AUDIT_CELL_RESULTS.csv (825 строк) ↔ AC11_CELL_SUMMARY.csv (275 ячеек) — **реконцилированы точно**, расхождений нет (подтверждено в `AC11_DIAGNOSTIC_RESULTS_INTERPRETATION_AUDIT.md` §2.6).

### 4.5 Интерпретация 90/95/99 уровней
- Уровни корректно разделены: 90% (band [0.8941, 0.9059]), 95% ([0.9457, 0.9543]), 99% ([0.9880, 0.9920]).
- 99% уровень показывает худший результат: 64.7% ячеек OOB (178/275), что ожидаемо для ужесточающегося номинала.
- Нет 증거 ошибочной интерпретации уровней (каждая строка имеет явную колонку `nominal`).

---

## 5. Анализ DGP

### 5.1 Первичные определения DGP (из `dgp_ac.py`)

Источник: `D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code\dgp_ac.py` (registry строки 262-275).

| DGP | Функция | Параметры | Свойства |
|---|---|---|---|
| AC-N1 | `dgp_AC_N1_iid` | β₁=0, σ=1 | IID x~N(0,1), eps~N(0,1), независимы |
| AC-N2 | `dgp_AC_N2_ar1_errors` | ρ=0.5 | x~IID N(0,1); eps ~ AR(1) ρ=0.5, stationary unit variance |
| AC-N3 | `dgp_AC_N3_persistent_x` | ρ_x=0.9 | Persistent x (AR(1) ρ=0.9), eps IID |
| AC-N4 | `dgp_AC_N4_hetero_time` | — | Гетероскедастичность во времени σ(t) |
| AC-N5 | `dgp_AC_N5_x_dependent_variance` | — | X-linked hetero: σ(|x|) |
| AC-N6 | `dgp_AC_N6_ar1_plus_hetero` | ρ=0.4 | Serial dependence + heteroskedasticity |
| AC-N7 | `dgp_AC_N7_near_unit_root` | ρ_x=0.98 | Near-unit-root x |
| AC-N8 | `dgp_AC_N8_heavy_tails` | df=5 | Heavy-tailed innovations t(5) scaled to unit variance |
| AC-N9 | `dgp_AC_N9_structural_break` | δ=1.0 | Структурный разрыв |
| AC-N10 | `dgp_AC_N10_overlapping` | H=5 | Overlapping MA(5) ошибки |
| AC-N11 | `dgp_AC_N11_dependent_hypotheses` | — | Зависимость между гипотезами |
| AC-N12 | `dgp_AC_N12_combination` | ρ_x=0.5, ρ=0.3, df=5 | AR(1) x + AR(1) hetero + heavy tails (kombinacja) |

### 5.2 Свойства AC-N12 (подтверждено по коду, строки 237-258)
- `x_t = 0.5·x_{t-1} + sd_x·z_t` (AR(1) регрессор, ρ_x=0.5) — автокорреляция в регрессоре
- `eps_t = 0.3·eps_{t-1} + sd_innov·σ_t·w_t` (AR(1) ошибки, ρ=0.3) — автокорреляция в ошибках
- `σ_t = 0.5 + 0.5·|x_t|` — x-зависимая гетероскедастичность
- `w_t ~ t(df=5)` scaled to unit variance — тяжёлые хвосты, бесконечный 4-й момент
- `y = β₀ + β₁·x + eps`, β₁ = 0 (null)

### 5.3 Таблица DGP → свойства → методы → отклонение → объяснение → уровень доказательности

| DGP | Свойства (установленные) | Применённые методы (diagnostic) | Наблюдаемое отклонение | Возможное объяснение | Уровень доказательности |
|---|---|---|---|---|---|
| AC-N1 | IID, 정상ные ошибки | block_bs, stat_bs, wild_*, dependent_wild_*, subsampling, HAC | 100% OOB subsampling (over); dependent_wild OOB all levels | Subsampling over-conservative при b=11; DWB軽 under | Установлено (код + результаты) |
| AC-N2 | AR(1) ошибки ρ=0.5, x IID | hac_fixed_lag, hac_prewhiten, dependent_wild_*, block_wild_*, subsampling | 100% OOB; hac_prewhiten 1.0 (over); block_wild under | HAC fixed-lag не учитывает AR ошибки; prewhiten overcorrects | Установлено |
| AC-N3 | Persistent x (ρ_x=0.9) | hac_fixed_lag, hac_prewhiten, etc. | HAC FAIL все уровни | Persistent predictor занижает SE | Установлено |
| AC-N4 | Гетероскедастичность во времени | hac_fixed_lag (PASS все уровни) + bootstrap | 92.6% OOB всего; HAC PASS | HAC корректен для hetero-only | Установлено (HAC PASS) |
| AC-N5 | X-linked hetero σ(|x|) | hac_fixed_lag, block_wild_* | FAIL все уровни; block_wild 0.7567-0.7571 (90%) | X-зависимая гетероскедастичность ломает блок-вайлд | Установлено |
| AC-N6 | Serial + hetero (ρ=0.4) | hac_fixed_lag, dependent_wild_*, block_wild_*, subsampling | **100% OOB; худшее 0.7388 (90%); 0.8171-0.8183 (95%)** | Комбинация serial + hetero + n=300 — фундаментальное ограничение | Установлено (худшее в эксперименте) |
| AC-N7 | Near-unit-root x (ρ_x=0.98) | hac_fixed_lag, etc. | FAIL все уровни | Persistent x сρ=0.98 | Установлено |
| AC-N8 | Heavy tails t(5) | hac_fixed_lag, subsampling | FAIL все уровни | Тяжёлые хвосты destabilize variance estimation | Установлено |
| AC-N9 | Structural break δ=1.0 | hac_fixed_lag, etc. | FAIL все уровни | Структурный разрыв не учитывается | Установлено |
| AC-N10 | Overlapping MA(5) | hac_fixed_lag, etc. | FAIL 90/99, PASS 95 | Overlapping MA частично捕捺ется | Установлено |
| AC-N11 | Dep between hypotheses | hac_fixed_lag, etc. | FAIL 95/99, 90 на границе | Зависимость гипотез | Установлено |
| AC-N12 | Combined: AR x + AR eps + x-hetero + t(5) | **Все методы FAIL** (HAC 0.8735/0.9297/0.9784; prewhiten 0.9722/0.9902/0.9996; sieve 0.8935/0.9397/0.9847; subsampling कोई b не работает) | **Ни один метод не проходит ни на одном уровне** | Четыре признака одновременно создают фундаментальное конечно-выборочное problema при n=300 | Установлено (SIZE_INVALID) |
| AC-P1…P8 | Positive controls (β₁∈{0.1,0.2,0.4}), карта к null структурам | Те же методы, где size-valid | Ограниченное тестирование | Наследуют размерность null (кроме AC-P9) | Частично (staging ограничен) |
| AC-P9 | Regime-switching β₁(t) | Descriptive only | Не в acceptance | Другая структура, не наследует размерность | Установлено (исключение из acceptance) |

**Важное ограничение:** свойства DGP восстановлены из исходного кода `dgp_ac.py`, а не выведены из поведения метода. Причинно-следственные связи между конкретными свойствами DGP и конкретными провалами покрытия являются гипотезами (требуют отдельного статистического обоснования), за исключением AC-N12, где комбинация из четырёх признаков документирована как корневая причина.

---

## 6. Найденные дефекты и первопричины

### Дефект 1 (технический, уже исправлен в коде): subsample_b
- **Описание:** код на диске v1.1.1-AC11 использовал `subsample_b = 7` с комментарием «b=floor(300^(1/3))=7», что арифметически неверно: `floor(300^(1/3)) = floor(6.694...) = 6`. v1.3.0-AC11 §2 элемент 8 требует b=6.
- **Первопричина:** арифметическая ошибка в комментарии и значении; v1.2.0-AC11 также Claim了 b=7 (ошибочно).
- **Статус:** **ИСПРАВЛЕНО** в текущем коде v1.4.1-rc4 (`run_ac11_confirmatory.py` стр. 141: `subsample_b = 6`). Статус категории B.
- **Файл:** `run_ac11_confirmatory.py`, строка 141.
- **Примечание:** Docstring раннера всё ещё ссылается на `v1.1.1-AC11 CI construction` (стр. 16) — остаточная markup, не влияющая на числа, но требующая синхронизации с preregistration.

### Дефект 2 (ложное срабатывание): hac_prewhiten_regression (D-3)
- **Описание:** précédente аудит утверждал, что `hac_prewhiten_regression()` не существует.
- **Проверка:** функция существует в `stats_ac.py` (строка 1269) в версии, импортируемой раннером (AC2025_CODE). Сигнатура совпадает с вызовом (стр. 633-636). Д-3 **не подтверждён**.
- **Статус:** категория B (ложное срабатывание, исправление не требуется).

### Дефект 3 (технический, отчётность): повреждённый аудитный CSV
- **Описание:** `AC11_AUDIT_CELL_RESULTS.csv` неэкранированные запятые в `beta1_values` для AC-P* строк (`0,1;0,2;0,4`) приводят к сдвигу колонок при стандартном парсинге.
- **Статус:** категории C (требует исправления рабочего файла, не первичного артефакта).
- **Рекомендация:** перегенерировать CSV с кавычками вокруг полей, содержащих запятые; либо использовать первичные JSON как источник истины.

### Дефект 4 (технический, уже исправлен в коде): versão/preregistration mismatch
- **Описание:** docstring раннера и конфиг ссылаются на `v1.4.0-AC11` (DRAFT), но сам раннер ранее был v1.1.1-AC11. В текущем коде v1.4.1-rc4 config уже указывает v1.4.0-AC11, но preregistration остаётся DRAFT, не заморожен.
- **Статус:** часть уже исправлена в коде (b=6), но требует owner-утверждения новой versioned preregistration. Категория D.

### Научные блокеры (не дефекты кода, ограничения при n=300)
- **B-1 (Subsamping):** нет блока b, обеспечивающего покрытие в MC CI на всех трёх уровнях на любом DGP (проверено b=4…30; AC-N6, AC-N8, AC-N12 не проходят ни при каком b). Требование §12 для subsampling-семьи не executeимо при n=300. Категория D (требует owner-решения Reading A vs B или амEND preregistration).
- **B-2 (AC-N12):** ни один CI-метод не проходит acceptance на AC-N12 (Combined) при n=300. Классификация SIZE_INVALID. Категория D.

---

## 7. Внесённые исправления

**В ходе данного аудита кода и первичных артефактов не было внесено изменений.** Основные технические дефекты (subsample_b b=7→b=6, D-3 ложное срабатывание) уже были исправлены в текущем коде v1.4.1-rc4 предыдущими итерациями, что подтверждено чтением исходников.

Файлы, в которых уже внесены исправления (для отчёта, не новые изменения):
| Файл | Исправление | Подтверждение |
|---|---|---|
| `run_ac11_confirmatory.py` стр. 141 | `subsample_b = 6` (было 7) | Чтение исходного кода |
| `run_ac11_confirmatory.py` | `block_len = 11` (соответствует §3) | Чтение исходного кода |
| `stats_ac.py` стр. 1269 | `hac_prewhiten_regression()` существует (D-3 не дефект) | Чтение исходного кода |

**Новые файлы, созданные в ходе аудита (не первичные, не перезаписывают диагностику):**
- `D:\ft_userdata\tmp_ac11_parse_csv.py` — вспомогательный скрипт парсинга CSV (временный, не часть артефактов проекта).
- `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_TECHNICAL_CLOSURE_AUDIT.md` — настоящий отчёт.

Никакие первичные диагностические данные (checkpoint, final JSON, Validation A/B файлы) не были модифицированы.

---

## 8. Тесты и результаты повторной проверки

### Запускные тесты (не Monte Carlo, не confirmatory)
Независимый пересчёт контрольных цифр из первичных CSV/JSON — **пройден** (все совпадают, секция 4.1).

### Статус тестов из предыдущих отчётов (согласно актуальным файлам)
| Тест / проверка | Статус | Источник |
|---|---|---|
| `test_release_lock_exists`, `test_release_lock_verifies_ok`, `test_release_lock_blocks_prereg_change` | PASSED (141 тестов всего) | `AC11_FINAL_INTEGRITY_REPORT.md` §11 |
| `test_preflight.py` (STOP, Gate, critic, prereg identity, манифест, семена, коллизии, checkpoint) | PASSED | `AC11_FINAL_INTEGRITY_REPORT.md` §11 |
| `test_seed_routing.py` (серии A/B/dev, derive_dgp_seed/comp_seed, коллизии) | PASSED | `AC11_FINAL_INTEGRITY_REPORT.md` §11 |
| `test_manifest_gate.py` (DEFECT-015, executable modules, source hash) | PASSED | `AC11_FINAL_INTEGRITY_REPORT.md` §11 |
| Recovery matrix 15/15 (T1–T5, T7, T8, T10, T14) | PASSED | `AC11_FINAL_EXECUTION_AND_QUALIFICATION_REPORT.md` §4 |
| Numerical identity serial vs parallel (4w/6w/8w) | 0 mismatches | `AC11_FINAL_EXECUTION_AND_QUALIFICATION_REPORT.md` §3 |
| comp_seed collision audit (278 задач, 0 коллизий, A∩B=0) | PASSED | `AC11_FINAL_INTEGRITY_REPORT.md` §9 |
| Unabhängige реконструкция AC-11 диагностики (825 строк, 379/446, 0.7388) | PASSED (совпадение) | `AC11_DIAGNOSTIC_RESULTS_INTERPRETATION_AUDIT.md` §2.6 |

### Тесты, которые НЕ пройдены / не выполнены
- Confirmatory A / B execution — **заблокировано governance** (не запускалось).
- Внешний независимый ревью (D-REG-11) — **NOT COMPLETED** (нет внешнего провайдера в конфиге OpenCode).
- Чистая перепроверка оптимизированного кода против trusted reference (original v1.1.0-FIXED) — **NOT VERIFIED** (`AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §8.2).

---

## 9. Оставшиеся технические и методологические блокеры

### Технические (категория C)
1. **CI coverage для bootstrap/wild-bootstrap/subsampling не вычислено** — требует новых confirmatory вычислений (нельзя запустить из-за governance).
2. **Аудитный CSV повреждён для AC-P* строк** — требует перегенерации с правильным экранированием (не блокирует закрытие, но дефект отчётности).
3. **Docstring/версия раннера не синхронизированы** с preregistration v1.4.0-AC11 — требует обновления документации кода.

### Методологические / научные (категория D — не устранимы правкой кода при n=300)
1. **Subsamping-семья не может быть удовлетворена при n=300** — ни один b не даёт покрытие в MC CI на всех трёх уровнях на AC-N6, AC-N8, AC-N12.
2. **AC-N12 не имеет валидного CI-метода при n=300** — все протестированные методы below band на всех трёх уровнях. SIZE_INVALID.
3. **Fresh confirmatory семена** — 2026112703 скомпрометирован (26/304 STALE), 2026112704 не рекомендуется; требуются новые семена + collision check + новая preregistration.

### Governance (категория D — только владелец)
1. `can_run_confirmatory = NOT ALLOW` → требует `ALLOW`.
2. Critic signoff = NOT APPROVED → требует независимого критика.
3. Research Status = PAUSED → требует снятия владельцем.
4. Experiment Gate BLOCKED (все 8 проверок не выполнены).
5. Preregistration v1.4.0-AC11 = DRAFT, не заморожен → требует owner-утверждения новой versioned версии.

---

## 10. Почему AF не разрешён

**AF заблокирован objective'но.**

Причины:
1. `READY_FOR_AF_OWNER_REVIEW` = NOT SET (все отчёты подтверждают).
2. AC-11 (CI coverage §12) не выполнен: bootstrap/wild-bootstrap/subsampling coverage не вычислены; hac_fixed_lag не проходит acceptance на большинстве DGPs.
3. Governance-флаги заблокированы: `can_run_confirmatory ≠ ALLOW`, Research Status = PAUSED, critic signoff = NOT APPROVED, STOP-файлы = STOP.
4. Научные блокеры при n=300: subsampling-семья не executeима; AC-N12 SIZE_INVALID. Это не устранимо правкой кода.
5. Нет fresh confirmatory семян и новой versioned preregistration.

**Что потребуется для вынесения на owner review (не для AF itself):**
1. Владелец принимает решение Reading A (per-method-family с документированными блокаторами subsampling/AC-N12) vs Reading B (строгий per-DGP — тогда AC-11 невозможен при n=300 без поправки).
2. Если Reading A: утвердить новую versioned preregistration (v1.4.0-AC11 или v1.3.1-AC11) с b=6, fresh семенами, документацией блокеров.
3. Назначить независимого критика → signoff = APPROVED.
4. Владелец снимает Research Status с PAUSED, устанавливает `can_run_confirmatory = ALLOW`.
5. Сгенерировать fresh confirmatory семена с collision check.
6. Запустить Confirmatory A + B, выполнить само-аудит + критик-ревью.
7. Только после этого — AC-11 COMPLETED (с блоком AC-N12) → `READY_FOR_AF_OWNER_REVIEW` → отдельный AF owner review.

---

## 11. Минимальный перечень условий для решения владельца

| # | Условие | Кто | Приоритет |
|---|---|---|---|
| 1 | Решение Reading A vs Reading B (масштаб AC-11) | Владелец | Критично |
| 2 | Если Reading A: утвердить новую versioned preregistration (v1.4.0-AC11/v1.3.1-AC11) + SHA-256 | Владелец | Критично |
| 3 | Сгенерировать fresh confirmatory семена A+B + collision check против всех существующих | Владелец + исполнитель | Критично |
| 4 | Назначить независимого критика, получить signoff = APPROVED | Владелец | Критично |
| 5 | Снять Research Status с PAUSED | Владелец | Критично |
| 6 | Установить `can_run_confirmatory = ALLOW` (Experiment Gate все 8 проверок) | Владелец | Критично |
| 7 | Документировать блокеры: subsampling-семья не executeима при n=300; AC-N12 SIZE_INVALID (Reading A) | Владелец | Критично |
| 8 | Исправить аудитный CSV (экранирование запятых в beta1_values) — не блокирует, но дефект отчётности | Исполнитель | Низкий |
| 9 | Синхронизировать docstring/версию раннера с preregistration | Исполнитель | Низкий |

**Никаких вычислений, генерации семян, изменения STOP/approval, производственных изменений или доступа к holdout не производится в ходе данного аудита.**

---

## Заключение

Статус аудита: **`AC11_TECHNICAL_AUDIT_COMPLETE_AC11_NOT_CLOSED`**

AC-11 объективно не может быть закрыт по текущей спецификации. Не выполнены требования CI coverage §12 (bootstrap/wild-bootstrap/subsampling не вычислены; hac_fixed_lag не проходит acceptance), не выполнены governance-условия (can_run_confirmatory, critic signoff, Research Status, Experiment Gate), и существуют фундаментальные научные блокеры при n=300 (subsamping-семья не executeима; AC-N12 SIZE_INVALID) которые требуют решения владельца (Reading A с документированными блокаторами или Reading B с признанием невозможности закрытия при n=300).

AF не разрешён. `READY_FOR_AF_OWNER_REVIEW` не установлен. Ожидается отдельное решение владельца проекта.
