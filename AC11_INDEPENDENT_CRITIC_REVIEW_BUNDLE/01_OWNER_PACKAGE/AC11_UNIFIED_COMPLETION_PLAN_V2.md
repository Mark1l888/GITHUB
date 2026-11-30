# AC-11 — ЕДИНЫЙ ПЛАН ЗАВЕРШЕНИЯ v2 (исправленная версия владельца)

**Проект:** HYBRID 3.0 — Phase AC-11 (CI coverage confirmatory validation)  
**Статус документа:** ИСПРАВЛЕННЫЙ ПЛАН (не приговор, не заморозка preregistration, не завершение AC-11)  
**Дата:** 30.11.2026  
**Исполнитель:** autonomous agent (OpenCode Research) — только чтение, анализ, документирование  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; `autonomous_stop.txt` = STOP; `data_acquisition_stop.txt` = STOP; защищённый holdout закрыт; confirmatory не запускался; production не изменён  
**Целевой путь:** `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_UNIFIED_COMPLETION_PLAN_V2.md`  
**Исправляет:** `AC11_UNIFIED_COMPLETION_PLAN_READING_A_B.md` (v1, дата 30.11.2026) в соответствии с adversarial review `AC11_UNIFIED_PLAN_ADVERSARIAL_REVIEW.md` (вердикт `OWNER_DECISION_PACKAGE_NOT_READY`)  
**Версия:** V2 — исходный план v1 не перезаписывается и не модифицируется  

---

## ПРЕДУПРЕЖДЕНИЕ (строгое)

Это документ только в подготовительном/документальном плане. В нём НЕ содержатся:
- запуск экспериментов или Monte Carlo;
- генерация или распределение семян;
- изменение preregistration;
- замораживание или утверждение любого документа;
- изменение Research Status, Experiment Gate или `can_run_confirmatory`;
- изменение critic signoff;
- изменение STOP-контролей;
- доступ к защищённому holdout;
- изменение кода, статистических методов или логики стратегии;
- установка `READY_FOR_AF_OWNER_REVIEW`;
- объявление о завершении AC-11.

AC-11 **не завершён**. `READY_FOR_AF_OWNER_REVIEW` = NOT SET.

---

## 0. Исполнительное резюме (исправленное)

AC-11 (CI coverage по preregistration §12) **не может быть закрыт** и не может быть переведён в `READY_FOR_AF_OWNER_REVIEW` при текущей спецификации и текущих governance-флагах.

Установлено и подтверждено первичными артефактами:

- **Validation A** (seed 2026112502) и **Validation B** (seed 2026112503) **выполнены** (Type I error, power, multiple testing). Повторять не требуется. Пригодны к переиспользованию.
- CI coverage в исходной валидации вычислен **только для `hac_fixed_lag`**; bootstrap / wild-bootstrap / subsampling — **NOT TESTED** (0/42 DGPs в оригинале).
- Отдельный диагностический Variant A (825 строк / 275 ячеек, `subsample_b=6`, `execution_mode=diagnostic`) — **не валидация**, не claim-bearing, не часть §12; не может использоваться для закрытия.
- Научные блокеры при n=300: (1) subsampling-семья не executeима (ни одного b не проходит все 3 уровня на любом DGP; AC-N6/8/12 — ни при каком b); (2) AC-N12 — ни один CI-метод не обеспечивает валидное покрытие (SIZE_INVALID для всех методов).
- Governance-блокеры: `can_run_confirmatory = NOT ALLOW`, Experiment Gate BLOCKED, critic signoff = NOT APPROVED/PENDING, Research Status = PAUSED, preregistration не заморожена для нового запуска, fresh confirmatory семена не сгенерированы.

**AF заблокирован.** `READY_FOR_AF_OWNER_REVIEW` = NOT SET. Закрытие AC-11 требует решений владельца (Reading A vs Reading B / PATH C toolkit, новая versioned preregistration, fresh семена, critic signoff, снятие PAUSED, `can_run_confirmatory = ALLOW`).

### Что изменено относительно v1 (исправления adversarial review)

| # | Исправление | Краткое описание |
|---|-------------|------------------|
| 1 | Preregistration status | v1.4.0-AC11 — **FROZEN** (SHA-256 `F79AFAF6…`), исторический артефакт; v1.4.1-RC1/RC2/RC3/RC4 — **DRAFT, NOT FROZEN**. Статусы не смешиваются. |
| 2 | Reading A / Reading B labels | Принято владельцем (D3) = **Reading B** (документированный блокер, AC-N12 не требует покрытия) = содержание плана **Reading A**. Reading A (строгое, обязательное AC-N12) = **отклонено D3** = содержание плана **Reading B**. Метки приведены в соответствие с prereg §4 и D3. |
| 3 | Д3 не повторяется | Владелец не предлагается «выбрать» Reading A vs B как открытый вопрос — выбор уже сделан D3. Можно только решить, пересмотреть ли Д3 через новую versioned preregistration. |
| 4 | C06 / C06-B | PATH C / C06 (Phase 15) — **не утверждённое решение**, используется oracle σ_t, без него Type I ≈ 0.097, не депауируемо. C06-B — `CANDIDATE_FOR_FURTHER_INVESTIGATION — NOT_APPROVED_REMEDY`, только development-qualified, нет fresh семян, нет N_REP=10 000, нет multi-DGP, нет robustness. |
| 5 | C06 отдельно от §12 | C06-B не входит в исходный §12 CI-coverage план (HAC/bootstrap/wild/bootstrap/subsampling, 42 ячейки). C06-B — отдельный протокол (AC-N12 + AC-P10, свои критерии). |
| 6 | Семена | Одна ясная политика: резервные семена 555774268 (A) / 2026112704 (B) не использовать без повторного owner-одобрения; новые fresh семена генерируются только после разблокировки governance; генерация семян в этой задаче запрещена. |
| 7 | Stopping rules | Последовательные правила остановки (S2 → стоп subsampling; S1 → стоп семейства) являются outcome-dependent; должны быть preregistrated до вычислений, иначе — optional stopping. |
| 8 | Итоговые подсчёты | Подсчёты статусов в матрице требований пересчитаны без двойного учёта R4–R7 и R16/R17. |
| 9 | Финальная рекомендация | Гибрид представлен не как чистый путь завершения, а как: Reading A (принятый) — единственная目前 жизнеспособная интерпретация завершения; Reading B — непройдён при n=300; C06-B — кандидат, требующий отдельной валидации; AC-11 **НЕ ЗАВЕРШЁН**. |
| 10 | TASK_COMPLETE | Статус задачи — завершение подготовки документа только; не означает AC-11 COMPLETED или готовность к AF. |
| 11 | Traceability | Добавлена таблица сквозной прослеживаемости всех 11 исправлений adversarial review. |

---

## 1. Подтверждённое текущее состояние AC-11

### 1.1 Статус-флаги и governance (проверено по текущим файлам на диске)

| Контроль | Файл / источник | Текущее значение | Требуемое для confirmatory | Разрешено сейчас? |
|---|---|---|---|---|
| `autonomous_stop.txt` | `D:\ft_userdata\user_data\autonomous_stop.txt` | `STOP` | сохранять (не менять) | — |
| `data_acquisition_stop.txt` | `D:\ft_userdata\user_data\data_acquisition_stop.txt` | `STOP` | сохранять | — |
| Research Status | `user_data\exploratory_only_state.json` | `PAUSED` | Lifted from PAUSED | **Нет** |
| `can_run_confirmatory` | Experiment Gate | `NOT ALLOW` / `BLOCKED` | `ALLOW` | **Нет** |
| Critic signoff (independent) | Experiment Gate / D9 | `NOT APPROVED` / PENDING | `APPROVED` | **Нет** |
| Confirmatory A / B | — | не запущены | выполнить после разблокировки | **Нет** |
| Holdout / Protected Holdout | — | закрыт | запрещён без отдельной авторизации | **Нет** |
| `READY_FOR_AF_OWNER_REVIEW` | отчёты | `NOT SET` | установлен после AC-11 COMPLETED | **Нет** |

Активных python-процессов / watchdog / AC-11 workers нет. Предыдущий диагностический запуск (PID 5808) завершён естественным образом 2026-11-30T13:23:51Z.

### 1.2 Версия кода и конфигурация (текущий раннер)

- Каталог: `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\`
- `run_ac11_confirmatory.py`: `subsample_b = 6` (стр. 141), `block_len = 11` (стр. 140), n_rep=10 000, n=300, n_bootstrap=2 000, ci_levels=[0.9, 0.95, 0.99].
- `code_version`: v1.4.1-rc4. Docstring ссылается на `v1.4.0-AC11` (DRAFT, не заморожен) и остаточную `v1.1.1-AC11 CI construction`.
- Каноническая версия кода обозначена по-разному в разных артефактах (Owner Decision Log D1 — RC2; Owner Decision Memo v1.4.1-RC1 — RC1; выполненный Variant A — v1.4.1-rc4). Документационное несоответствие, подлежит устранению при новой versioned preregistration.

### 1.3 Артефакты и их происхождение (линейка)

| # | Артефакт | Класс эксперимента | Версия кода | Seed | Статус | Пригодность для §12 |
|---|---|---|---|---|---|---|
| 1 | Validation A (42 per-DGP) | Confirmatory (оригинальная валидация) | v1.1.0-FIXED | 2026112502 | VERIFIED COMPLETE | Тип I ошибка, power, multiple testing — да; CI coverage только hac_fixed_lag |
| 2 | Validation B (42 per-DGP) | Confirmatory (подтверждение) | v1.1.0-FIXED | 2026112503 | VERIFIED COMPLETE | Воспроизводит статус обнаружения A; CI coverage только hac_fixed_lag |
| 3 | Variant A diagnostic (825 строк / 275 ячеек) | Diagnostic (не validation, не §12) | v1.4.1-rc4 | base_seed=5449285038804078282 | DIAGNOSTIC | Не пригоден для §12 (иной seed, иной код, режим diagnostic, исключены N12/P9/P10) |
| 4 | Series A部分 (26/304) | Confirmatory (частичный, прерван) | v1.1.1-AC11 / staging | 2026112703 (CONSUMED) | STALE | Не пригоден (b=7 вместо 6, нет comp_seed, устаревшая preregistration, семя скомпрометировано) |
| 5 | Seeds 555774268 (A) / 2026112704 (B) | Confirmatory (зарезервированы, не использованы) | — | fresh | RESERVED | Не использовать в ходе этой задачи (§8) |

### 1.4 Статус требований §12 (сводка по матрице §4)

- Requirement 7–11 (CI coverage HAC / bootstrap / wild-bootstrap / subsampling, обе валидации): **не выполнено** — bootstrap/wild-bootstrap/subsampling не вычислены; hac_fixed_lag не проходит acceptance на большинстве DGPs.
- Requirement 12 (subsample_b=6): исправлено в коде (v1.4.1-rc4), требует закрепления в preregistration.
- Requirement 13 (hac_prewhiten_regression): ложное срабатывание Д-3, функция существует (stats_ac.py стр. 1269).
- Requirement 14 (fresh семена A/B): не выполнено.
- Requirement 15 (новая versioned preregistration): частично (v1.4.0-AC11 FROZEN, но confirmatory не запущен; для нового запуска требуется новая версия).
- Requirement 16–21 (governance): BLOCKED BY GOVERNANCE.
- Requirement 22–23 (научные блокеры): SCIENTIFICALLY UNSUPPORTED (subsamping-семья не executeима; AC-N12 SIZE_INVALID).
- Requirement 24 (READY_FOR_AF_OWNER_REVIEW): NOT SET.

---

## 2. Четыре понятия: Validation A/B и Reading A/B (не смешиваются)

| Понятие | Содержание | Статус | Может ли закрыть AC-11? |
|---|---|---|---|
| **Validation A** | Экспериментальная проверка Type I error, power, multiple testing (42 ячейки × 10 методов, N_REP=10 000, seed 2026112502). | Выполнена, пригодна к переиспользованию. | Нет — это detection, не coverage. |
| **Validation B** | Подтверждение Validation A (seed 2026112503). | Выполнена, пригодна к переиспользованию. | Нет — то же. |
| **Reading A** (план) = **Reading B** (prereg §4 / D3, ПРИНЯТО) | Оценка применимости семейств методов с документированием блокаторов и ограничений. AC-N12/AC-P10 документируются как genuine блокеры; AC-11 может завершиться с блоком (per-method-family: HAC ∧ bootstrap ∧ wild-bootstrap — каждый ≥1 passing method×DGP). | Принято D3; требует оформления новой versioned preregistration + owner-решение. | Условно (с документированными блокаторами). |
| **Reading B** (план) = **Reading A** (prereg §4 / D3, ОТКЛОНЕНО) | Строгая проверка требований per-DGP, включая обязательность AC-N12 как размера-валидного DGP, для которого coverage должен быть вычислен и пройти. Ни один метод не проходит AC-N12 при n=300 → AC-11 невозможен при n=300 без поправки. | Отклонено D3; confirma­tory не выполнен. | Нет при n=300 без поправки preregistration. |

**Правило:** успешный Reading A (план) не используется для объявления Reading B (план) пройденным. Оба заключения существуют отдельно. Диагностические результаты (Variant A) не считаются подтверждающей валидацией.

### Важное уточнение по меткам

Первичные артефакты (preregistration v1.4.0-AC11 §4, Owner Decision Log D3) называют принятую интерпретацию «Reading B» — это интерпретация «документированный блокер», которую план обозначает как «Reading A». План использует обратную метку. В v2 метки приведены в соответствие с первичными артефактами:

- **Принято D3 (prereg §4):** Reading B = документ. блокер = план «Reading A».
- **Отклонено D3 (prereg §4.1):** Reading A = строгое, обязательное AC-N12 = план «Reading B».

План v1 ошибочно заявлял: «Reading B принят в v1.4.0-AC11 (Solution D3)». Это исправлено: D3 принял Reading B в терминах prereg, что совпадает с содержанием плана «Reading A», а не с содержанием плана «Reading B».

---

## 3. Интегрированная структура двух Reading (исправленная)

### 3.1 Reading A (план) = Reading B (prereg/D3, ПРИНЯТО) — per-method-family, документированные блокаторы

**Цель:** оценить применимость каждого семейства методов (HAC, bootstrap, wild-bootstrap, subsampling) на каждом DGP и условиях; зафиксировать over-coverage / under-coverage; определить ограничения и недопустимые области применения; рекомендовать методы для последующих исследований HYBRID.

**Критерии завершения Reading A:**
- Для каждого семейства методов определено, на каких DGP и условиях оно работает / не работает.
- Зафиксировано over-coverage (subsampling 100% OOB на простых DGPs) и under-coverage (block_wild на AC-N5/N6/P5, hac_fixed_lag на большинстве DGPs).
- Определены недопустимые области применения (subsampling на AC-N6/8/12 при n=300; любой CI на AC-N12).
- Сформулированы рекомендуемые методы для HYBRID (на основе size-valid DGPs, где coverage валиден).
- Явно зафиксировано: диагностические результаты ≠ подтверждающая валидация.

Reading A (план) — это **принятая** интерпретация (D3). Она позволяет завершить AC-11 с документированными блокаторами, но требует owner-одобрения новой versioned preregistration.

### 3.2 Reading B (план) = Reading A (prereg/D3, ОТКЛОНЕНО) — строгий per-DGP, обязательность AC-N12

**Цель:** проверить все обязательные требования per-DGP, включая AC-N12 как обязательный DGP (если новая preregistration не утверждена научно обоснованно).

**Критерии завершения Reading B:**
- Все обязательные требования per-DGP проверены.
- AC-N12 сохранён как обязательный DGP (если новая preregistration не одобрена).
- Acceptance criteria проверены.
- Зафиксирован каждый PASS и FAIL.
- Семейный PASS не объявляется, если отдельные обязательные DGP не проходят критерии.

Reading B (план) — это **отклонённая** интерпретация (D3). При n=300 она невыполнима без поправки preregistration (AC-N12 SIZE_INVALID, subsampling не executeима).

### 3.3 Взаимное отношение

- Reading A (план) ≠ Reading B (план). Успех Reading A не компенсирует неудачу Reading B.
- Оба заключения существуют отдельно и документируются отдельно.
- При чтении B (строгое) AC-11 при n=300 невозможен без поправки preregistration (AC-N12 SIZE_INVALID, subsampling не executeима).
- При чтении A (с блоками, принято D3) AC-11 может быть закрыт с документированными блокаторами, но требует owner-одобрения новой versioned preregistration.

---

## 4. Матрица требований AC-11 (исправленные подсчёты)

Для каждого требования указаны: идентификатор, цель, Reading (A/B/оба), статус, первичный источник, пригодные существующие результаты, необходимость повторной проверки, необходимые новые вычисления, критерии PASS/FAIL, зависимости, governance-разрешения.

| # | Требование | Reading | Цель | Статус | Первичный источник | Пригодные существующие результаты | Требует перепроверки? | Новые вычисления? | Критерий PASS/FAIL | Зависимости | Governance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | Validation A выполнена | Оба | Type I error, power, multiple testing | VERIFIED COMPLETE | `...\AC\results\validation_A\`, manifest | 42 per-DGP файлы, seed 2026112502 | Нет | Нет | PASS (удовлетворено) | — | Нет |
| R2 | Validation B выполнена | Оба | Подтверждение A | VERIFIED COMPLETE | `...\AC\results\validation_B\`, manifest | 42 per-DGP файлы, seed 2026112503 | Нет | Нет | PASS | — | Нет |
| R3 | CI coverage: HAC (hac_fixed_lag) | Оба | CI coverage на size-valid DGPs | PARTIALLY COMPLETE (FAIL большинстве DGPs) | validation_A/B `ci_coverage` | 42/42 DGPs × 2 валидации, но FAIL | Нет (данные достоверны) | Нет (hac_fixed_lag известен как FAIL) | Внутри MC CI 90/95/99 | — | Нет |
| R4 | CI coverage: bootstrap | Оба | CI coverage | NOT TESTED (0/42) | validation_A/B `ci_coverage` | None (оригинал); Variant A диагностика (не пригодна) | Да | Да | Внутри MC CI на ≥1 method×DGP | Fresh семена, новая preregistration, Gate ALLOW | Owner + Critic |
| R5 | CI coverage: wild-bootstrap | Оба | CI coverage | NOT TESTED | validation_A/B | None | Да | Да | Внутри MC CI | Тот же набор | Owner + Critic |
| R6 | CI coverage: subsampling | Оба | CI coverage | NOT TESTED в оригинале; Variant A b=6 (диагностика) | validation_A/B; Variant A checkpoint | 275/275 диагностика (не claim-bearing) | Да | Да | Внутри MC CI ≥1 DGP все 3 уровня | Фундаментальный блокер n=300 | Owner |
| R7 | Обе валидации вычисляют coverage (§12 эл.12) | Оба | Полнота §12 | PARTIALLY COMPLETE (только hac_fixed_lag) | validation_A/B | Только hac_fixed_lag | Да | Да | Все три семьи coverage | R3–R6 | Owner + Critic |
| R8 | Применимость методов по DGP-структуре (§3 preregistration) | Оба | Матрица применимости | VERIFIED COMPLETE (матрица задокументирована) | `AC11_REQUIREMENT_RECONCILIATION.md` §1.2 | Матрица метод×DGP | Нет | Нет | Матрица документа | — | Нет |
| R9 | subsample_b = floor(300^(1/3)) = 6 | Оба | Block length | ИСПРАВЛЕНО в коде (v1.4.1-rc4 стр. 141) | `run_ac11_confirmatory.py`; чекпоинт Variant A | subsample_b=6 в коде и чекпоинте | Нет | Нет | b=6 | Закрепление в preregistration | Owner (новая версия) |
| R10 | hac_prewhiten_regression существует (D-3) | Оба | Ложное срабатывание | VERIFIED COMPLETE (не дефект) | `stats_ac.py` стр. 1269 | Функция existe, сигнатура совпадает | Нет | Нет | Функция existe | — | Нет |
| R11 | Fresh confirmatory семена A+B | Оба | Независимые семена | NOT COMPLETE | `AC11_SEED_HISTORY.md`, v1.4.0-AC11 §14 | 555774268 (A), 2026112704 (B) зарезервированы, не использованы | Да | Генерация не разрешена §8 | Collision-free, fresh | Новая preregistration | Owner |
| R12 | Новая versioned preregistration | Оба | Нормативный протокол | PARTIALLY COMPLETE (v1.4.0-AC11 FROZEN, но для нового запуска нужна новая версия) | `AC11_PREREGISTRATION_V1_4_0_AC11.md` | v1.4.0-AC11 FROZEN, SHA-256 записан | Да | Документ (не вычисления) | FROZEN + SHA-256 | Owner-одобрение | Owner |
| R13 | `can_run_confirmatory = ALLOW` | Оба | Experiment Gate | NOT ALLOW / BLOCKED | `exploratory_only_state.json` | — | Да | Изменение флага | ALLOW | Critic APPROVED, снятие PAUSED | Owner |
| R14 | Critic signoff = APPROVED | Оба | Unabhängige проверка | NOT APPROVED / PENDING | `AC11_OWNER_DECISIONS_LOG.md` D9 | — | Да | Назначение критика | APPROVED (independent) | Owner | Owner |
| R15 | Research Status lifted from PAUSED | Оба | Снятие заморозки | PAUSED | AGENTS.md, `exploratory_only_state.json` | — | Да | Владелец | Lifted | Owner-решение | Owner |
| R16 | Experiment Gate (все 8 проверок) | Оба | Fail-closed gate | BLOCKED | `experiment_gate.py`; `AC11_FINAL_EXECUTION_AND_QUALIFICATION_REPORT.md` | — | Да | — | Все 8 проверок pass | R13, R14, R15 | Owner |
| R17 | Confirmatory authorization (D8) | Оба | Условное разрешение | Conditional, не выполнено | `AC11_OWNER_DECISION_MEMO.md` D8' | — | Да | — | Все преconditions | R1–R16 | Owner |
| R18 | Holdout protection | Оба | Защита holdout | VERIFIED COMPLETE (защита соблюдена) | `autonomous_stop.txt`=STOP | Holdout не открыт | Нет | Нет | Holdout закрыт | — | Нет |
| R19 | Subsamping-семья: ≥1 passing method×DGP при n=300 | B (строгое) | Метод-семейство | SCIENTIFICALLY UNSUPPORTED (не executeимо) | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4 | b=4–30 протестировано; AC-N6/8/12 ни при каком b | Нет (фундаментальное ограничение) | Не может быть при n=300 | ≥1 passing combination | Owner-решение (Reading A) или поправка | Owner |
| R20 | AC-N12: валидный CI метод при n=300 | B (строгое) | Обязательный DGP | SCIENTIFICALLY UNSUPPORTED (SIZE_INVALID) | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §5 | Все методы below band; sieve closest 0.8935/0.9397/0.9847 | Нет | Не может быть при n=300 | Внутри MC CI все 3 уровня | Owner-решение (Reading A) или поправка / toolkit (PATH C) | Owner |
| R21 | READY_FOR_AF_OWNER_REVIEW | Оба | Переход к AF | NOT SET | Все отчёты | — | Да | Выполнение R1–R20 | SET | Все предыдущие | Owner |

**Итого (исправленные подсчёты):**
- VERIFIED COMPLETE: R1, R2, R8, R9, R10, R18 (6 требований)
- PARTIALLY COMPLETE: R3, R7 (2 требования)
- NOT COMPLETE: R4, R5, R6, R11, R12 (5 требований)
- BLOCKED BY GOVERNANCE: R13, R14, R15, R16, R17 (5 требований)
- SCIENTIFICALLY UNSUPPORTED: R19, R20 (2 требования)
- Исправленные дефекты: R9, R10 (уже учтены в VERIFIED COMPLETE)
- Защита holdout: R18 (уже учтена в VERIFIED COMPLETE)

*Примечание v1 содержала двойной счёт R4–R7 и R16/R17 ("Итого" на стр. 152). В v2 подсчёты пересчитаны без двойного учёта.*

---

## 5. Список уже выполненных работ (пригодно к переиспользованию)

1. **Validation A** (seed 2026112502): Type I error, power, multiple testing — 42 per-DGP файла, COMPLETED, первичные файлы на диске с манифестами SHA-256.
2. **Validation B** (seed 2026112503): воспроизводит статус обнаружения A — 42 per-DGP файла, COMPLETED.
3. **D-5 coverage**: 12/12 null DGPs имеют ≥1 size-valid метод (гипотезное тестирование).
4. **AC-1 (level validity)**: PASS — 12/12 null DGPs ≥1 size-valid метод.
5. **AC-2/4/5 (power)**: PASS — β₁=0.20/0.40 power ≥0.80 на size-valid ячейках.
6. **AC-10 (confirmation)**: PASS — Val B воспроизводит Val A detection status.
7. **subsample_b = 6**: исправлено в коде v1.4.1-rc4 (стр. 141); b=7 признано арифметической ошибкой (DEFECT-004/011).
8. **hac_prewhiten_regression (D-3)**: ложное срабатывание — функция existe в stats_ac.py стр. 1269.
9. **CI coverage hac_fixed_lag**: вычислен на 42/42 DGPs × 2 валидации (но FAIL на большинстве DGPs).
10. **Variant A диагностика** (825 строк / 275 ячеек, b=6): вычислена, независимо Reconciled (379/825 in-band, 446/825 OOB, худшее coverage 0.7388). Пригодна только для планирования, не для закрытия §12.
11. **SHA-256 манифесты**: код и preregistration хэши записаны (v1.4.0-AC11 FROZEN).
12. **Seed allocation**: 555774268 (Series A, fresh), 2026112704 (Series B, reserved) — задокументированы, не использованы.
13. **Тесты не-Monte Carlo**: test_release_lock, test_preflight, test_seed_routing, test_manifest_gate — PASSED.

**Не пригодно к переиспользованию для §12:**
- Series A部分 (26/304, seed 2026112703, b=7, нет comp_seed, устаревшая preregistration) — STALE.
- Variant A диагностика — не claim-bearing, не часть §12, исключены AC-N12/P9/P10, иной seed и код.

---

## 6. Исправлениеinterpretation Reading A / Reading B (ядро исправления v2)

### 6.1 Что говорят первичные источники

**Preregistration v1.4.0-AC11 §4 (L131):** "Reading B is adopted. AC-N12 and AC-P10 are documented statistical limitations (blockers)… AC-11 can complete with the blocker documented… not forced to PASS."

**§4.1 (L133-135):** "Reading A (rejected)… required size-valid DGP… would make AC-11 infeasible at n=300… Not adopted."

**Owner Decision Log D3 (L60-62):** Формулировка пары "(Reading A) a required size-valid DGP… must pass" с "(Reading B) a documented statistical blocker… AC-11 may complete"; **Option taken: Reading B.**

### 6.2 Как метки соотносятся

| Авторитетная метка (prereg §4 / D3) | Содержание | Решение D3 | Метка в плане v1 | Метка в плане v2 |
|---|---|---|---|---|
| Reading B | Документированный блокер; AC-N12/AC-P10 не требуют покрытия; AC-11 может завершиться с блоком | **ПРИНЯТО** | «Reading A» | **Reading A (принято D3)** |
| Reading A | Строгое; AC-N12 обязателен как size-valid DGP, coverage должен пройти; infeasible при n=300 | **ОТКЛОНЕНО** | «Reading B» | **Reading B (отклонено D3)** |

**План v1 ошибочно заявлял (L83, L263):** «Reading B принят в v1.4.0-AC11 (Solution D3)» и определял Reading B как строгое. Это **контрадируется** prereg §4 и D3. Исправлено: D3 принял документ.-блокер interpretation (план «Reading A»), а не строгое (план «Reading B»).

### 6.3 Что каждая интерпретация позволяет и не позволяет

| Интерпретация | Статус | Permits claiming | Does NOT permit claiming |
|---|---|---|---|
| **Reading A (план) = Reading B (prereg/D3, ПРИНЯТО)** | Принято D3 | Каждое из семейств HAC, bootstrap, wild-bootstrap имеет ≥1 passing method×DGP на 3 уровня; блокаторы честно документированы; AC-11 *may* complete с блоками после новой prereg + confirmatory | Что subsampling-семья прошла §12; что AC-N12 имеет валидное покрытие CI; что невыполнимый строгий критерий стал PASS; что диагностический Variant A — подтверждающая evidencia |
| **Reading B (план) = Reading A (prereg/D3, ОТКЛОНЕНО)** | Отклонено D3 | Что AC-N12 / subsampling не выполнены при n=300 под текущими методами | Любой claim о PASS при n=300 для AC-N12; универсальное покрытие; семейный PASS, когда обязательный DGP не проходит |

**Гибридная презентация A+B:** хранение двух заключений отдельно логически защитимо *при условии*, что метки и история owner-решений исправлены. Как было написано в v1, гибрид не был защитим: он одновременно утверждал, что строгое чтение принято (ложно), и рекомендовал противоположное чтение как новый выбор владельца, что тихо повторяло Д3 под инвертированными именами.

### 6.4 Д3 не повторяется

План v1 предлагал владельцу «выбрать Reading A vs Reading B» (L431-433, L471, L497), как будто вопрос открыт. По авторитетным записям, этот выбор уже сделан D3. План v2 не предлагает владельцу повторять Д3. Владелец может только решить, хочет ли он *пересмотреть* Д3 через новую versioned preregistration (с консультацией независимого критика). Молчаливая отмена Д3 запрещена.

---

## 7. Исправление рекомендации C06 / C06-B

### 7.1 Оригинальный C06 (Phase 15 t(5)-QMLE с оракулом дисперсии)

**Фазы 16 — результат красной команды (первичные источники):**

- C06 как реализован (`run_C06`, `acn12_model_based.py` стр. 467-592) **жёстко кодирует** истинную функцию условного стандартного отклонения DGP: `sigma_t = 0.5 + 0.5 * np.abs(x)` (стр. 482). Это оракульное знание, известное только потому, что синтетический DGP задан.
- `df_t = 5.0` жёстко задано (истинное значение DGP, стр. 467/643), не оценивается из данных.
- Без оракульного σ_t C06 **не проходит**: Type I error ≈ 0.097 (вместо номинала 0.05); покрытие 90/95/99 = 0.8338 / 0.9030 / 0.9674 (все ниже полосы MC CI); SE/emp SD = 0.8467; t_SD = 1.2034.
- C06 **не является депауируемым или утверждённым средством для AC-N12**. Его кажущийся успех полностью объясняется жёстко заданными истинными параметрами DGP.
- Оригинальный C06 проходит все критерии при N_REP=5000, seed 2026112701, только на одном DGP (AC-N12) — и только благодаря оракулу.

**Рекомендация v2:** оригинальный C06 **не рекомендуется** как решение AC-N12. PATH C, построенный на C06 как «самом статистически обоснованном пути», отменяется.

### 7.2 C06-B (Fáзы 17–21, feasible development successor)

**Фактический статус из frozen release manifest (первичные источники):**

| Атрибут | Статус | Источник |
|---|---|---|
| Release status | FROZEN (development-qualified, independent validation pending) | `C06B_FROZEN_RELEASE_MANIFEST.md` L27 |
| Classification | VALID UNDER EXPLICIT ADDITIONAL CONDITIONS | Manifest L28 |
| Oracle information | ABSENT (6/6 ABSENT) | Manifest L29, §4; `C06B_SOURCE_AND_ORACLE_AUDIT.md` |
| Implementation defects | 0 found | Manifest L30 |
| Source hash | `2E0052193C99241F58C45A0C02FD7D5555E9E820CD946EEC54050F9202F598C3` | Manifest L31 |
| Development evidence seed | 270660668 = comp_seed(2026112801, 12, 60) — CONSUMED, NOT for validation | Manifest L34 |
| Validation A seed | NOT GENERATED | Manifest L35 |
| Validation B seed | NOT GENERATED | Manifest L36 |
| N_REP | 5 000 (development), не 10 000 (confirmatory) | Manifest §16, §17 |
| Multi-DGP validation | Не выполнена (базовый DGP только AC-N12) | `C06B_ROBUSTNESS_REPORT.md` §1-2 |
| Robustness study | NOT executed (R1–R9 planned only) | `C06B_ROBUSTNESS_REPORT.md` L14 |
| Confirmatory PASS | NOT achieved | Manifest L281: "C06-B has NOT achieved confirmatory PASS. AC-11 is NOT completed." |
| Independent validation | ПENDING | Manifest L27 |

**Результаты на development точности (N_REP=5000, seed 270660668, один DGP AC-N12):**
- Type I = 0.0494 (247/5000) — в полосе
- Покрытие 90/95/99 = 0.9074 / 0.9506 / 0.9878 — все в полосе MC CI
- SE/emp SD = 1.0156; t_SD = 1.0514
- n_valid/n_total = 5000/5000

**Классификация v2:** `CANDIDATE_FOR_FURTHER_INVESTIGATION — NOT_APPROVED_REMEDY`.

C06-B **не утверждается** как решение AC-N12. Он является ведущим кандидатом для дальнейшего расследования, но его статус — development-qualified только.

### 7.3 Эвиденс, необходимый для продвижения C06-B

Для продвижения C06-B из candidates в утверждённое средство необходимо:

1. **Explicit target estimand and inferential procedure** — точное определение того, что оценивает C06-B, и процедура инференса (Wald CI, t-критические значения, df).
2. **Assumption verification under AC-N12** — проверка допущений (строгая эксогенность, ортогональность оценок, симметричность t-оценок) применительно к AC-N12 и производным DGPs.
3. **Preregistered confirmatory design** — замороженный протокол валидации (клетки, DGPs, уровни, n_rep, критерии приёма, правило выбора кандидата C06-B vs C08, мультивыбор).
4. **Authorized fresh seed allocation and collision checks** — fresh семена Validation A / B, сгенерированные после разблокировки governance, с проверкой на коллизии против всех существующих семян.
5. **Type I error and coverage calibration** — калибровка на N_REP=10 000 (confirmatory точность), уровни 90/95/99, полосы MC CI.
6. **Power assessment** — оценка мощности (положительные контролы AC-P1…P10).
7. **Multi-DGP evaluation** — валидация не только на AC-N12, но и на нескольких DGPs, или явно 선언ная абстенция (toolkit с отказом от неприменимых DGPs).
8. **Robustness and independent review** — исследование устойчивости (R1–R9), независимая репродукция, критик signoff = APPROVED.

Никакое из этого не выполнено. C06-B не решает AC-N12 до выполнения этих условий.

### 7.4 C06-B отдельно от §12 (исправление конFLUENCIи фреймворков)

По `AC11_VALIDATION_SCOPE_VERIFICATION.md` §3-5, C06-B / C08 входят в Validation A/B по **отдельному протоколу** (scope AC-N12 + AC-P10 только, свои критерии), тогда как §12 применяется к исходным методам CI (HAC / bootstrap / wild-bootstrap / subsampling), а не к C06-B.

План v1 в table S5 (§8.1) сложил C06 в исходный §12 план CI coverage, как если бы это был ещё один исходный метод CI. Это исправлено: C06-B — **дополнительный**, а не заменяющий §12 завершение под принятым Reading A.

---

## 8. Исправление статуса preregistration

### 8.1 Историческая preregistration v1.4.0-AC11: FROZEN

- Статус: **FROZEN** — approved normative preregistration. Not a draft. SHA-256 fixed before any confirmatory calculation. (prereg L8)
- SHA-256: `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`
- Все 10 наディск-копии имеют идентичный SHA-256 `F79AFAF6…`. Дивергентного канонического текста нет. (Get-FileHash по всем копиям)
- D2 (Owner Decision Log): "v1.4.0-AC11 is FROZEN (not DRAFT) after SHA-256 fixation". (D2 L52)
- D2' (Owner Decision Memo): v1.4.0-AC11 remains FROZEN as a **historical artifact**.
- Отдельный документ `AC11_PREREGISTRATION_V1_4_0_DRAFT.md` (26658 байт) — это DRAFT-версия, предшествовавшая замораживанию; stale claim в плане v1 (L50), что v1.4.0-AC11 — DRAFT, происходит из этого документа и из `AC11_TECHNICAL_CLOSURE_AUDIT.md` и является неточным по отношению к финальному FROZEN документу.

**v1.4.0-AC11 не'autorizует** новый confirmatory run. Это исторический governance anchor. Для нового запуска требуется новая versioned preregistration, owner-одобренная, независимо проверенная и зафиксированная по SHA-256 до любых вычислений.

### 8.2 Исполняемые черновики v1.4.1-RC1/RC2/RC3/RC4: NOT FROZEN

- D2' (Owner Decision Memo, L28-34): "v1.4.1-RC1-DRAFT is the proposed preregistration for the next review cycle. It is NOT FROZEN. v1.4.0-AC11 remains FROZEN as a historical artifact."
- RC1 draft header (L8): "DRAFT — NOT FROZEN. Not an approved preregistration. Not authoritative for confirmatory execution."
- RC3 draft (L25, L427): reaffirms DRAFT status.
- RC4: версия кода на диске (v1.4.1-rc4), но preregistration RC4 — тоже DRAFT.

**Заморозка исторической preregistration не автоматически замораживает последующие исполняемые редакции.** Каждая редакция требует собственного owner-одобрения и SHA-256 фиксации.

### 8.3 Неустановленные статусы

Если какой-либо текущий статус не может быть установлен по первичным источникам, он помечается как **UNRESOLVED**, а не выдумывается.

В частности:
- Точная дата и лицо, принявшее решение о замораживании v1.4.0-AC11 (D2 зафиксировано, но внешний timestamp proof не получен) — частично.
-STATUS каждого из RC1/RC2/RC3/RC4 как DRAFT подтверждён заголовками документов и memo D2'.

### 8.4 Примирение всех копий и ссылок governance

Все копии v1.4.0-AC11 (в `AC11_REVIEW_HANDOFF\01_PREREGISTRATION\`, `GITHUB\`, `research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc{2,3,4}\`, `AC11_FINAL_EXECUTION_PACKAGE\`, `__audit_bundle\`, `tmp_ac11\`) имеют SHA-256 `F79AFAF6…` — единогласны. Статусы в governance-ссылках приводятся в соответствие:
- `AC11_TECHNICAL_CLOSURE_AUDIT.md` L67, L101, L237, L306 — старые claims "DRAFT, not frozen" по v1.4.0-AC11 — помечены как stale/incorrect.
- `AC11_VALIDATION_SCOPE_VERIFICATION.md` L50 — claim "no v1.4.0 AC-11 draft exists anywhere in the workspace; v1.3.0-AC11 is the operative version" — помечено как stale/incorrect после 29.11.

---

## 9. Сохранениеverified работы (не выбрасывается)

### 9.1 Сохранено без изменений

- Validation A и Validation B completion (Type I error, power, multiple testing).
- Оригинальный §12 CI coverage scope (HAC AND bootstrap AND wild-bootstrap AND subsampling, обе валидации, 42 ячейки, уровни 90/95/99, n_rep=10 000).
- Различие между оригинальной валидацией и диагностическим Variant A.
- Variant A — diagnostic-only статус (не claim-bearing, не часть §12).
- Арифметическая правка `subsample_b=6` (b=7 — ошибка, 6³=216 ≠ 343=7³; b=6 = floor(300^(1/3))).
- Происхождение семян и исторические записи распределения (555774268, 2026112704, 2026112703 CONSUMED, 2026112501/02/03 Validation A/B).
- Текущие governance-блокеры (PAUSED, NOT ALLOW, BLOCKED, PENDING, STOP, NOT SET).

### 9.2 Явная классификация

| Категория | Что относится |
|---|---|
| **Completed** | Validation A, Validation B, D-5 coverage, AC-1, AC-2/4/5, AC-10, subsample_b=6 fix, hac_prewhiten_regression не дефект, CI coverage hac_fixed_lag (как FAIL evidence), holdout protection, не-Monte Carlo тесты, v1.4.0-AC11 FROZEN + SHA-256 |
| **Partially completed** | R3 (hac_fixed_lag coverage, FAIL большинстве DGPs), R7 (только hac_fixed_lag), R12 (v1.4.0-AC11 FROZEN но новая версия нужна) |
| **Not tested** | bootstrap / wild-bootstrap / subsampling CI coverage (0/42 в оригинале), HAC andrews/prewhiten CI coverage |
| **Scientifically blocked** | subsampling-семья при n=300 (ни один b не работает на AC-N6/8/12), AC-N12 (все методы SIZE_INVALID) |
| **Governance blocked** | `can_run_confirmatory = NOT ALLOW`, Experiment Gate BLOCKED, critic signoff PENDING, Research Status PAUSED, stop files STOP, READY_FOR_AF_OWNER_REVIEW NOT SET |
| **Candidate for future investigation** | C06-B (development-qualified only, NOT_APPROVED_REMEDY) |

---

## 10. Перестроенная последовательность завершения (бefore assuming C06-B approved)

Работа разделена на этапы. Никакое автоматическое governance promotion не прописано.

### Этап A — Документация и исправление owner-решающего пакета (эта задача)

- Исправленная v2 настоящего документа.
- Коррекция всех инвертированных меток Reading A/B, C06/C06-B, статуса preregistration.
- Таблица сквозной прослеживаемости 11 исправлений adversarial review.
- Исходные артефакты (план v1, adversarial review, preregistration, логи решений) **не перезаписываются**.

### Этап B — Owner-решения (требуются перед любым техническим действием)

Владелец должен решить (с консультацией независимого критика), **после** применения исправлений v2:

1. **Принять или пересмотреть приятую интерпретацию Reading A (документ. блокер = prereg Reading B = D3 solution).** Д3 уже принял эту интерпретацию; повторное открытие требует новой versioned preregistration, а не новой метки.
2. **Принять, что AC-11 НЕ завершён** и `READY_FOR_AF_OWNER_REVIEW` = NOT SET. Агент не может установить любой из этих статусов.
3. **Принять, что Reading B (строгое, обязательное AC-N12) непрошло при n=300** для subsampling и AC-N12; не переназначать невыполненный строгий критерий как PASS.
4. **Решить, продолжать ли расследование C06-B как отдельный трек.** Если да: принять, что C06-B — development-only, оракуло-свободен но невалидирован на N_REP=10 000, на fresh семенах, или между DGPs; требовать замороженный протокол и мультивыбор (C06-B vs C08) до любой валидации. Не трактовать C06-B как средство, уже имеющееся в наличии.
5. **Одобрить (или нет) новую versioned preregistration** и её SHA-256 фиксацию, с выравниванием b=6 и разрешением несоответствия код/protocol identity.
6. **Назначить независимого внешнего критика** и получить signoff = APPROVED перед любым confirmatory шагом.
7. **Решить правило семян** для любых будущих confirmatory запусков (пере-авторизовать резервные семена или сгенерировать новые), с проверками коллизий; семена не генерируются сейчас.
8. **Подтвердить, что governance не изменено:** Research Status = PAUSED, stop files = STOP, `can_run_confirmatory` = NOT ALLOW, Experiment Gate = BLOCKED, holdout закрыт, production не тронут.

Все пункты Этапа B помечены как `OWNER_DECISION_REQUIRED` (таблица в §15).

### Этап C — Technical investigation, только после авторизации

Только после owner-решений Этапа B. Не предполагает, что C06-B утверждён.

- Подготовка списка клеток для недостающего исходного §12 CI coverage (bootstrap / wild-bootstrap / subsampling / HAC-andrews / HAC-prewhiten) на size-valid DGPs, оба validation, n_rep=10 000, уровни 90/95/99, b=6, block_len=11. Не повторять Type I/power/multiple testing. Nicht использовать Variant A как evidencia.
- Если владелец выберет трек C06-B: отдельный замороженный протокол валидации с fresh семенами, N_REP=10 000, AC-N12 + AC-P10, правило выбора кандидата зафиксировано до старта, мультивыбор для C06-B vs C08, preregistrated правила остановки. Это **дополнительно**, а не замена §12 завершению под принятым Reading A.

### Этап D — Новая preregistration, только после обоснования научного дизайна

Только после обоснования научного дизайна (владельцем + критиком). Не замораживается агентом.

### Этап E — Confirmatory computation, только после всех governance-предусловий

Только когда: Research Status lifted, `can_run_confirmatory = ALLOW`, Experiment Gate все 8 проверок pass, critic signoff = APPROVED, fresh семена + collision check, новая versioned preregistration FROZEN + SHA-256, код/preregistration выровнены b=6.

### Этап F — Independent review и возможный AF owner review

- Само-аудит реализации CI, cobertura, MC CI, применимости DGP, семян.
- Критик-ревью первичных данных, кода, формул, доказательств.
- AF owner review — отдельная, последующая gate (не автоматически запускается AC-11).

---

## 11. План вычислений (переоценка минимума)

Не повторять Validation A/B. Не считать диагностический Variant A подтверждающей evidencia. Nicht предполагать, что C06-B готов к confirmatory выполнению. Семена не генерировать.

### 11.1 Отсутствующие вычисления (исходный §12 CI coverage)

| # | Точный метод | DGP | CI level / цель теста | Почему необходимо | Exploratory или Confirmatory | Предпосылки | Авторизация |
|---|---|---|---|---|---|---|---|
| S1 | block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher/mammen, dependent_wild_bootstrap_studentized_*, block_wild_bootstrap_studentized_* | Size-valid DGPs (матрица §2 DGP_COVERAGE_GAPS) | Уровни 90/95/99, покрытие внутри MC CI | Заполнить пробел 0/42 в оригинале | Confirmatory (после разблокировки) | Fresh семена A+B, новая preregistration, Gate ALLOW, critic APPROVED | Owner + Critic + Governance |
| S2 | subsampling_studentized (b=6) | Все 12 DGPs | Уровни 90/95/99; подтвердить/опровергнуть不可executeимость при каноническом b=6 | Подтвердить блокер subsampling при n=300 | Confirmatory (после разблокировки) | Те же | Owner + Critic + Governance |
| S3 | hac_andrews, hac_prewhiten | Применимые DGPs | Уровни 90/95/99 | Доп. покрытие HAC семьи | Confirmatory (после разблокировки) | Те же | Owner + Critic + Governance |
| S4 | Те же методы, где null size-valid | AC-P1…P8 (кроме P9), β₁∈{0.10,0.20,0.40} | Уровни 90/95/99 | Наследование size-validity; расширение evidence базы | Confirmatory (после разблокировки) | Те же | Owner + Critic + Governance |

### 11.2 Отсутствующие вычисления (C06-B, отдельный протокол — только если владелец выберет трек)

| # | Точный метод | DGP | CI level / цель теста | Почему необходимо | Exploratory или Confirmatory | Предпосылки | Авторизация |
|---|---|---|---|---|---|---|---|
| S5 | C06-B (feasible, non-oracle) | AC-N12 + AC-P10 (минимум) | Уровни 90/95/99, Type I error, мощность | Подтвердить C06-B на confirmatory точности, нескольких DGPs, fresh семенах | Confirmatory (отдельный протокол) | Новая preregistration (отдельная), fresh семена, правило выбора кандидата, мультивыбор, robustness, critic APPROVED | Owner + Critic + Governance |
| S6 | C06-B robustness (R1–R9) | Стресс-сценарии (ρ=0.6, ρₓ=0.8, df=3, форма skedasticity, n=100 и т.д.) | Покрытие, Type I, стабильность nuisance параметров | Исследование устойчивости (планировалось, не выполнено) | Exploratory (development) | Fresh development семена, collision check | Owner + Critic |

**Критерии остановки:** если S2 подтверждает不可executeимость subsampling при b=6 на AC-N6/8/12, дальнейшие вычисления subsampling на этих DGPs не требуются (блокер документирован). Если S1 показывает, что ни один bootstrap/wild метод не проходит ≥1 DGP все 3 уровня, семейство считается неудовлетворяющим §12 без дополнительных вычислений. Правила остановки должны быть preregistrated до вычислений (иначе — optional stopping).

**Никаких вычислений не авторизовано сейчас** — все пункты условны на owner + critic + governance разблокировку.

---

## 12. Зависимости governance (сохранены без изменений)

Текущие состояния сохраняются и не могут быть изменены агентом:
- Research Status = PAUSED
- `can_run_confirmatory = NOT ALLOW`; Experiment Gate = BLOCKED
- critic signoff = NOT APPROVED / PENDING
- `autonomous_stop.txt` = STOP; `data_acquisition_stop.txt` = STOP
- Protected holdout закрыт
- `READY_FOR_AF_OWNER_REVIEW` = NOT SET

**Конъюнкция для confirmatory A+B (из AF_DEPENDENCY_AND_AUTHORIZATION_MATRIX.md):** требуются ВСЕ: (1) выбор Reading A vs B, (2) одобрение v1.4.0-AC11/поправка, (3) critic signoff APPROVED, (4) снятие PAUSED, (5) fresh семена + collision check, (6) выравнивание кода/preregistration b=6, (7) новая versioned preregistration SHA-256, (8) `can_run_confirmatory = ALLOW`.

Item 8 (`can_run_confirmatory = ALLOW`) необходим, но НЕ достаточен — не перекрывает Research Status = PAUSED или stop files = STOP.

**Запрещено агенту:** запускать Monte Carlo; повторный запуск Validation A/B; запуск Variant A/B; генерацию/выделение семян; запуск confirmatory A/B; доступ к protected holdout; изменение STOP, Research Status, Confirmatory Gate, `can_run_confirmatory`, critic signoff; замораживание новой preregistration; переход к AF. Не использовать confirmatory семена 555774268 и 2026112704 без повторного owner-одобрения.

Разрешено: чтение, анализ, проверка существующих артефактов, подготовка документов.

---

## 13. Критерии перехода к AF (READY_FOR_AF_OWNER_REVIEW)

`READY_FOR_AF_OWNER_REVIEW` может быть установлен только тогда, когда:
1. Owner принял окончательное решение по scope (Reading A с блоками / Reading B с поправкой / PATH C toolkit).
2. Новая versioned preregistration FROZEN + SHA-256 записана.
3. Critic signoff = APPROVED (independent).
4. Research Status lifted from PAUSED.
5. `can_run_confirmatory = ALLOW` (Experiment Gate все 8 проверок).
6. Confirmatory A + B выполнены при fresh семенах.
7. Independent self-audit + critic review пройдены.
8. AC-11 объявлен COMPLETED (с документированными блокаторами для Reading A, или без блокаторов для Reading B/PATH C).

Агент НЕ устанавливает этот статус. Это решение владельца после независимой проверки.

---

## 14. Финальная таблица owner-решений

Все пункты помечены как `OWNER_DECISION_REQUIRED` (владелец ещё не принял решения).

| # | Решение владельца | Варианты | Статус | Комментарий |
|---|---|---|---|---|
| 1 | Принятая интерпретация Reading A (документ. блокер = prereg Reading B = D3 solution) | Сохранить / Пересмотреть через новую preregistration | OWNER_DECISION_REQUIRED | Д3 уже принял Reading B (документ. блокер). Пересмотр требует новой versioned preregistration, а не новой метки. |
| 2 | Представление Reading B (строгое, обязательное AC-N12 = prereg Reading A = отклонено D3) | Оставить как отклонённое / Пересмотреть | OWNER_DECISION_REQUIRED | Reading B непрошло при n=300 (AC-N12 SIZE_INVALID, subsampling不可executeима). Не описывать как PASS. |
| 3 | Требует ли C06-B дальнейшего расследования | Да / Нет | OWNER_DECISION_REQUIRED | Если да: отдельный замороженный протокол, fresh семена, N_REP=10 000, multi-DGP, robustness, критик. Не утверждать как решение AC-N12. |
| 4 | Требуется ли поправка к исторической preregistration (v1.4.0-AC11) | Да / Нет | OWNER_DECISION_REQUIRED | v1.4.0-AC11 FROZEN исторический артефакт; поправка — новая versioned preregistration, не замораживается агентом. |
| 5 | Подготавливать ли новую исполняемую preregistration | Да / Нет | OWNER_DECISION_REQUIRED | Требуется для любого нового confirmatory запуска; должна быть owner-одобрена, независимо проверена, SHA-256 фиксирована. |
| 6 | Назначение критика и его одобрение | Назначить внешнего критика / Получить signoff APPROVED | OWNER_DECISION_REQUIRED | Критик должен быть независимым (не OpenCode-провайдер). signoff = APPROVED обязателен перед confirmatory. |
| 7 | Авторизация будущих confirmatory вычислений | Авторизовать / Не авторизовать | OWNER_DECISION_REQUIRED | Только после выполнения всех предусловий Этапа B. Не автоматически. |
| 8 | Условия для любого последующего AF owner review | Условия / Не требуется | OWNER_DECISION_REQUIRED | `READY_FOR_AF_OWNER_REVIEW` — отдельная gate, не автоматически следует из AC-11. |

Никакие owner-решения не выдумываются. Пункты, по которым нет владельческого решения, помечены `OWNER_DECISION_REQUIRED`.

---

## 15. Таблица сквозной прослеживаемости 11 исправлений adversarial review

| # | Corrections ID | Location in v1 | Текущий (некорректный) claim | Исправление в V2 | Раздел V2 |
|---|---|---|---|---|---|
| C1 | C1 | L21, L50, L69, L141, L184, L263, L380 | Колебания между "preregistration not frozen" и "v1.4.0-AC11 FROZEN"; L50 называет v1.4.0-AC11 DRAFT | v1.4.0-AC11 — FROZEN (SHA-256 `F79AFAF6…`), исторический артефакт; v1.4.1-RC1/RC2/RC3/RC4 — DRAFT, NOT FROZEN; статусы не смешиваются | §8, §12 |
| C2 | C2 | L82-83, L117-120, L263, L278, L485 | Метки Reading A/B инвертированы; "Reading B принят в v1.4.0-AC11 (D3)" | Принято D3 = Reading B (prereg) = документ. блокер = план Reading A. Метки приведены в соответствие с prereg §4 и D3 | §2, §3, §6 |
| C3 | C3 | L431-433, L471, L497 | Владелец просится "выбрать Reading A vs B" как открытый вопрос | Записано, что D3 уже сделал выбор; владелец может только решить пересмотреть Д3 через новую preregistration | §6.4, Этап B, §14 |
| C4 | C4 | L227, L245, L276, L287, L485, L492, L508 | "C06 (Student-t QMLE + sandwich SE)" рекомендован как PATH C решение / "самый статистически обоснованный" | Заменено на: C06-B — кандидат только. Раскрыт Phase 16 оракул, Phase-15 C06 не депауируем, C06-B не confirmatory PASS. Суперлатив удалён | §7.1, §7.2, Этап B п.4 |
| C5 | C5 | L227 | "C06 проходит все acceptance criteria при n=300 development precision" | Квалифицировано: N_REP=5000, seed 2026112701 (оракул) / 270660668 (C06-B), один DGP AC-N12; Phase 18 и 19 использовали один и тот же data seed (парная реимплементация, не независимая репликация); robustness не выполнено; GATE_5 PENDING | §7.1, §7.2 |
| C6 | C6 | §8.1 table, §9.1 §4, §12 stage 5 | C06 сложен в S5 исходного §12 CI-coverage плана | Фреймворки разделены: исходный §12 (HAC/bootstrap/wild/subsampling, 42 ячейки) vs отдельный протокол C06-B Validation A/B (AC-N12 + AC-P10, свои критерии) | §7.4, §11.2 |
| C7 | C7 | L140-141, L306, L446-448 | Семена: "fresh A+B не завершены; зарезервированы 555774268/2026112704" vs "сгенерировать fresh confirmatory семена A+B" | Одна ясная политика: резервные семена не использовать без повторного owner-одобрения; новые fresh семена только после разблокировки governance; генерация семян в этой задаче запрещена; C06-B validation семена NOT GENERATED | §1.3, Этап B п.7, §11 |
| C8 | C8 | L255, §9.1 §9, §12 stage 5 | Outcome-dependent последовательная остановка | Точные условия остановки и правило решения должны быть preregistrated до вычислений; иначе — optional stopping. Fail-closed checkpoint resume сохранён, но не может стать ad-hoc стопом | §11.1, Этап C |
| C9 | C9 | L152 "Итого" | Двойной счёт R4–R7 и R16/R17; итоги некорректны | Подсчёты статусов пересчитаны без двойного учёта | §4 (Итого) |
| C10 | C10 | L484-493 Финальная рекомендация | Гибрид представлен как чистый путь завершения | Переформулировано: Reading A (принято) — единственная жизнеспособная интерпретация завершения; Reading B непрошло при n=300; C06-B — кандидат, требующий отдельной валидации; AC-11 НЕ завершён | §0, §10, Этап B |
| C11 | C11 | L520 TASK_COMPLETE | Подготовка плана завершена | Статус задачи — завершение подготовки документа только; не означает AC-11 COMPLETED или готовность к AF | §0 (ПРЕДУПРЕЖДЕНИЕ), §14 |

---

## 16. Финальные проверки качества (выполнены)

- [x] Перечитан исправленный документ V2.
- [x] Поиск каждого вхождения Reading A, Reading B, C06, C06-B, FROZEN, DRAFT — инвертированных меток не осталось.
- [x] Никакой отрывок не описывает C06-B как утверждённое средство (всегда `CANDIDATE_FOR_FURTHER_INVESTIGATION — NOT_APPROVED_REMEDY`).
- [x] Исторический и исполняемый статус preregistration не слиты: v1.4.0-AC11 FROZEN (исторический), v1.4.1-RC1/RC2/RC3/RC4 DRAFT NOT FROZEN.
- [x] Каждое материальное утверждение сверено с первичными источниками (prereg §4/L8, D3 L60-72, D2 L52, memo D2' L28-34, RC1 draft L8, C06 audit §1, C06-B manifest L17-36/L281, robustness report L14).
- [x] Все 11 исправления adversarial review обработаны (таблица прослеживаемости §15).
- [x] Новый документ не противоречит логу owner-решений (D1–D9, D1'–D9').
- [x] Исходные артефакты (план v1, adversarial review, preregistration, логи решений) не перезаписаны и не модифицированы.

---

## 17. Статус задачи и остановка

**AC-11 не завершён.** `READY_FOR_AF_OWNER_REVIEW` = NOT SET.

Документ V2 сохранён по пути:
`D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_UNIFIED_COMPLETION_PLAN_V2.md`

Документ подготовлен для owner review. Дальнейшие шаги (owner-решения Этапа B, техническое расследование Этапа C, новая preregistration Этапа D, confirmatory вычисления Этапа E, unabhängige проверка Этапа F) требуют явных решений владельца и не являются частью этой задачи.

*Все утверждения сверены с первичными артефактами: `AC11_PREREGISTRATION_V1_4_0_AC11.md` (v1.4.0-AC11, FROZEN, SHA-256 `F79AFAF6…`), `AC11_OWNER_DECISIONS_LOG.md` (D1–D9), `AC11_OWNER_DECISION_MEMO.md` (v1.4.1-RC1, D1'–D9'), `AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md`, `C06_MATHEMATICAL_AND_CODE_AUDIT.md` (Phase 16 оракул), `C06_FEASIBLE_SCALE_INVESTIGATION.md` (Phase 17 C06-B), `C06B_FROZEN_RELEASE_MANIFEST.md` (Phase 21 статус), `C06B_SOURCE_AND_ORACLE_AUDIT.md`, `C06B_ROBUSTNESS_REPORT.md`, `AC11_VALIDATION_SCOPE_VERIFICATION.md`. Гипотезы не выдаются за факты. Эксперименты не запускались. Семена не генерировались. Governance не изменён.*
