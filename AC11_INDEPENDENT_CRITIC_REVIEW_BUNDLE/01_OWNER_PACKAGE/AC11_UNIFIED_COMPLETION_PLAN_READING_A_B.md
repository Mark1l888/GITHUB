# AC-11 — ЕДИНЫЙ ПЛАН ЗАВЕРШЕНИЯ (Reading A + Reading B)

**Проект:** HYBRID 3.0 — Phase AC-11 (CI coverage confirmatory validation)  
**Статус документа:** ПЛАН (не приговор, не заморозка preregistration)  
**Дата:** 30.11.2026  
**Исполнитель:** autonomous agent (OpenCode Research) — только чтение, анализ, документирование  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; `autonomous_stop.txt` = STOP; `data_acquisition_stop.txt` = STOP; защищённый holdout закрыт; confirmatory не запускался; production не изменён  
**Целевой путь:** `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_UNIFIED_COMPLETION_PLAN_READING_A_B.md`

---

## 0. Исполнительное резюме

AC-11 (CI coverage по preregistration §12) **не может быть закрыт** и не может быть переведён в `READY_FOR_AF_OWNER_REVIEW` при текущей спецификации и текущих governance-флагах.

Установлено и подтверждено первичными артефактами:
- Validation A (seed 2026112502) и Validation B (seed 2026112503) **выполнены** (Type I error, power, multiple testing). Повторять не требуется.
- CI coverage в исходной валидации вычислен **только для `hac_fixed_lag`**; bootstrap / wild-bootstrap / subsampling — **NOT TESTED** (0/42 DGPs в оригинале).
- Отдельный диагностический Variant A (825 строк / 275 ячеек, `subsample_b=6`, `execution_mode=diagnostic`) — **не валидация**, не claim-bearing, не часть §12; не может использоваться для закрытия.
- Научные блокеры при n=300: (1) subsampling-семья не executeима (ни одного b не проходит все 3 уровня на любом DGP; AC-N6/8/12 — ни при каком b); (2) AC-N12 — ни один CI-метод не обеспечивает валидное покрытие (SIZE_INVALID для всех методов).
- Governance-блокеры: `can_run_confirmatory = NOT ALLOW`, Experiment Gate BLOCKED, critic signoff = NOT APPROVED/PENDING, Research Status = PAUSED, preregistration не заморожена для нового запуска, fresh confirmatory семена не сгенерированы.

**AF заблокирован.** `READY_FOR_AF_OWNER_REVIEW` = NOT SET. Закрытие AC-11 требует решений владельца (Reading A vs Reading B / PATH C toolkit, новая versioned preregistration, fresh семена, critic signoff, снятие PAUSED, `can_run_confirmatory = ALLOW`).

Никаких вычислений, генерации семян, изменения STOP/approval, производственных изменений или доступа к holdout не производится в ходе этой задачи. Документ подготавливает Grundlage для владельца и независимого критика.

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
- Canonical версия кода обозначена по-разному в разных артефактах (Owner Decision Log D1 — RC2; Owner Decision Memo v1.4.1-RC1 — RC1; выполненный Variant A — v1.4.1-rc4). Документационное несоответствие, подлежит устранению при новой versioned preregistration.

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

## 2. Различие Validation A/B и Reading A/B (четыре понятия не смешиваются)

| Понятие | Содержание | Статус | Может ли закрыть AC-11? |
|---|---|---|---|
| **Validation A** | Экспериментальная проверка Type I error, power, multiple testing (42 ячейки × 10 методов, N_REP=10 000, seed 2026112502). | Выполнена, пригодна к переиспользованию. | Нет — это detection, не coverage. |
| **Validation B** | Подтверждение Validation A (seed 2026112503). | Выполнена, пригодна к переиспользованию. | Нет — то же. |
| **Reading A** | Оценка применимости семейств методов с документированием блокаторов и ограничений. AC-N12/AC-P10 документируются как genuine блокеры; AC-11 может完成ться с блоком (per-method-family: HAC ∧ bootstrap ∧ wild-bootstrap — каждый ≥1 passing method×DGP). | Требует оформления новой versioned preregistration + owner-решение. | Условно (с документированными блокаторами). |
| **Reading B** | Строгая проверка требований per-DGP, включая обязательность AC-N12. Ни один метод не проходит AC-N12 при n=300 → AC-11 невозможен при n=300 без поправки. | Принят в v1.4.0-AC11 (Solution D3), но confirma­tory не выполнен. | Нет при n=300 без поправки preregistration. |

**Правило:** успешный Reading A не используется для объявления Reading B пройденным. Оба заключения существуют отдельно. Диагностические результаты (Variant A) не считаются подтверждающей валидацией.

---

## 3. Интегрированная структура двух Reading

План поддерживает оба Reading параллельно, с отдельными заключениями:

### 3.1 Reading A (per-method-family, документированные блокаторы)

**Цель:** оценить применимость каждого семейства методов (HAC, bootstrap, wild-bootstrap, subsampling) на каждом DGP и условиях; зафиксировать over-coverage / under-coverage; определить ограничения и недопустимые области применения; рекомендовать методы для последующих исследований HYBRID.

**Критерии завершения Reading A:**
- Для каждого семейства методов определено, на каких DGP и условиях оно работает / не работает.
- Зафиксировано over-coverage (subsampling 100% OOB на простых DGPs) и under-coverage (block_wild на AC-N5/N6/P5, hac_fixed_lag на большинстве DGPs).
- Определены недопустимые области применения (subsampling на AC-N6/8/12 при n=300; любой CI на AC-N12).
- Сформулированы рекомендуемые методы для HYBRID (на основе size-valid DGPs, где coverage валиден).
- Явно зафиксировано: диагностические результаты ≠ подтверждающая валидация.

### 3.2 Reading B (строгий per-DGP, обязательность AC-N12)

**Цель:** проверить все обязательные требования per-DGP, включая AC-N12 как обязательный DGP (если новая preregistration не утверждена научно обоснованно).

**Критерии завершения Reading B:**
- Все обязательные требования per-DGP проверены.
- AC-N12 сохранён как обязательный DGP (если новая preregistration не одобрена).
- Acceptance criteria проверены.
- Зафиксирован каждый PASS и FAIL.
- Семейный PASS не объявляется, если отдельные обязательные DGP не проходят критерии.

### 3.3 Взаимное отношение

- Reading A ≠ Reading B. Успех Reading A не компенсирует неудачу Reading B.
- Оба заключения существуют отдельно и документируются отдельно.
- При чтении B (строгое) AC-11 при n=300 невозможен без поправки preregistration (AC-N12 SIZE_INVALID, subsampling не executeима).
- При чтении A (с блоками) AC-11 может быть закрыт с документированными блокаторами, но требует owner-одобрения новой versioned preregistration.

---

## 4. Матрица требований AC-11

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

**Итого:** 8 требований VERIFIED COMPLETE, 2 частично (R3, R7), 6 NOT COMPLETE (R4–R7 частично, R11, R12), 9 BLOCKED BY GOVERNANCE (R13–R17, R16, R17), 2 SCIENTIFICALLY UNSUPPORTED (R19, R20), 2 исправленные дефекты (R9, R10), 1 защита holdout (R18).

---

## 5. Список уже выполненных работ (пригодно к переиспользованию)

1. **Validation A** (seed 2026112502): Type I error, power, multiple testing — 42 per-DGP файлы, COMPLETED, первичные файлы на диске с манифестами SHA-256.
2. **Validation B** (seed 2026112503): воспроизводит статус обнаружения A — 42 per-DGP файлы, COMPLETED.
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

## 6. Список недостающих проверок (требуют решения владельца и/или новых вычислений)

1. CI coverage bootstrap/wild-bootstrap/subsampling на size-valid DGPs (обе валидации A и B) — **не вычислено в оригинале**.
2. HAC (hac_andrews, hac_prewhiten) CI coverage — не вычислено (только hac_fixed_lag).
3. Confirmatory Series A + Series B с fresh семенами — не запущены (governance BLOCKED).
4. Fresh confirmatory семена + collision check — не сгенерированы (§8 запрещает генерацию в этой задаче).
5. Новая versioned preregistration (v1.4.0-AC11+ или v1.3.1-AC11) с SHA-256 — не заморожена для нового запуска.
6. Документация блокаторов: subsampling-семья не executeима при n=300; AC-N12 SIZE_INVALID — требует owner-утверждения.
7. Исправление аудитного CSV (`AC11_AUDIT_CELL_RESULTS.csv`: неэкранированные запятые в `beta1_values` для AC-P*) — дефект отчётности, не блокирует закрытие.
8. Синхронизация docstring/версии раннера с preregistration — техническая доработка документации.

---

## 7. Научные блокеры (не устранимы правкой кода при n=300)

### 7.1 Subsampling-семья

**Суть блока:** при n=300 не существует ни одной длины блока b, при которой покрытие subsampling укладывается в MC CI на всех трёх уровнях (90/95/99) на любом из сложных DGPs. Проверено b = 4–30 (разработка, n_rep=2 000). На AC-N6, AC-N8, AC-N12 не работает ни при каком b на любом уровне.

**Лучшие b по DGPs (разработка):** AC-N1 b=10 (PASS), AC-N2 b=9–11 (PASS), AC-N3 b=12 (PASS), AC-N4 b=10–12 (PASS), AC-N5 b=10 (PASS), AC-N6 b=8 (99% FAIL), AC-N7 b=12–15 (PASS), AC-N8 b=15 (99% FAIL), AC-N9 b=8–9 (PASS), AC-N10 b=8–10 (PASS), AC-N11 b=15 (PASS), AC-N12 — **NONE** (при b=4: 0.9400/0.9845/1.0000; при b=30: 0.8258/0.8760/0.9190 — большие блоки делают покрытие хуже).

**Корневая причина:** фундаментальное конечно-выборочное ограничение при n=300 (b слишком мал для зависимых DGPs, слишком велик для IID DGPs), не дефект реализации.

**Последствия:** требование §12 / v1.4.0-AC11 §5.2 "subsamping method-family requirement (≥1 passing method×DGP at all 3 levels) CANNOT BE MET при n=300". Подходит только для Reading A (документированный блокер). Для Reading B — формальное принятие несостоятельно.

**Научно допустимые решения:**
1. Принять блокер (Reading A) — документировать с доказательствами, не forcing к PASS.
2. Поправить preregistration (убрать subsampling из обязательного покрытия или изменить n) — требует owner-одобрения, запрещено менять критерии ради PASS.
3. Увеличить n или сменить подход — вне текущей preregistration, требует новой версии.

### 7.2 AC-N12 (Combined)

**Точная причина SIZE_INVALID:** ни один CI-метод не обеспечивает валидное покрытие при n=300. Все методыclassified SIZE_INVALID или METHOD_INAPPLICABLE на AC-N12 и AC-P10.

**Спецификация DGP (подтверждена по коду `dgp_ac.py` стр. 237–258):**
- x_t = 0.5·x_{t-1} + sd_x·z_t (AR(1) регрессор, ρ_x=0.5)
- ε_t = 0.3·ε_{t-1} + sd_innov·σ_t·w_t (AR(1) ошибки, ρ=0.3)
- σ_t = 0.5 + 0.5·‖x_t‖ (x-зависимая гетероскедастичность)
- w_t ~ t(df=5), scaled to unit variance (тяжёлые хвосты, бесконечный 4-й момент)
- y = β₀ + β₁·x + ε, β₁ = 0 (true null)

**Методы, проверенные на AC-N12 (n_rep=10 000):** HAC fixed-lag (0.8735/0.9297/0.9784 — under), HAC Andrews (0.8754/0.9302/0.9802 — under), HAC prewhiten (0.9722/0.9902/0.9996 — over), block bootstrap (~0.77/0.84/0.93), block-wild (0.7008/0.7856/0.8908 — catastrophic), subsampling (любой b — FAIL), sieve bootstrap AR(1) (0.8935/0.9397/0.9847 — closest, но все below band), self-normalized CI (0.8330/0.8982/0.9712). **Все FAIL на всех трёх уровнях.**

**Корневая причина:** комбинация четырёх признаков при n=300 — serial dependence в x, serial dependence в ошибках, x-зависимая гетероскедастичность, тяжёлые хвосты. Studentized t-статистика имеет std ≈ 1.62 vs номинал 1.0. Код корректен, дефекта реализации нет.

**Научно допустимые решения:**
1. Принять блокер (Reading A) — AC-N12/AC-P10 SIZE_INVALID, покрытие не вычисляется, AC-11 завершается с блоком.
2. Поправить preregistration (убрать AC-N12 из scope CI coverage) — требует owner-одобрения, запрещено менять critères ради PASS.
3. Увеличить n или сменить подход к инференсу — вне текущей preregistration.
4. **PATH C (рекомендация PHASE15):** включить C06 (Student-t QMLE + sandwich SE) как валидный метод для AC-N12 через поправку preregistration; C06 проходит все acceptance criteria при n=300 на development precision (N_REP=5000), но требует confirmatory при N_REP=10 000.

**Запрещено:** менять acceptance criteria ради PASS; объявлять метод непригодным на одном DGP; использовать 1–4 DGP staging-данные для общих выводов; исключать неудобные DGP без научного обоснования.

---

## 8. Минимальный план новых вычислений (не запускать в этой задаче)

Принцип: вычислять только недостающее, не повторять достоверно подтвержденное. Сравнивается три варианта: полный повтор, минимальный набор, последовательный дизайн с чекпоинтами. Предпочитается минимальный вариант.

### 8.1 Научный вопрос, обоснование, параметры (минимальный набор)

| Запуск | Научный вопрос | Зачем | Методы и DGPs | Параметры | Репликации | Стоимость (оценка) | Решение |
|---|---|---|---|---|---|---|---|
| S1 | Какие bootstrap/wild/bootstrap CI procédure проходят §12 на size-valid DGPs? | Заполнить пробел 0/42 в оригинале | block_bootstrap, stationary_bootstrap, wild_bootstrap_rademacher/mammen, dependent_wild_bootstrap_*, block_wild_bootstrap_* на DGPs где size-valid (матрица §2 DGP_COVERAGE_GAPS) | n=300, n_rep=10 000, n_bootstrap=2 000, уровни 90/95/99, b=6 для subsampling, block_len=11 | 10 000 на ячейку | ~300–420 method×DGP×уровень × 2 валидации = ~600–840 вычислений | Пригодность семейств bootstrap/wild-bootstrap для §12 |
| S2 | subsampling при b=6: проходит ли ≥1 DGP все 3 уровня? | Подтвердить/опровергнуть блокер при каноническом b=6 | subsampling_studentized на всех 12 DGPs | n=300, n_rep=10 000, b=6, 3 уровня | 10 000 на ячейку | ~36 вычислений × 2 валидации = ~72 | Подтверждение不可executeимости при n=300 |
| S3 | HAC andrews/prewhiten: есть ли passing combination? | Доп. покрытие HAC семьи | hac_andrews, hac_prewhiten на применимых DGPs | n=300, n_rep=10 000, 3 уровня | 10 000 на ячейку | ~24 вычислений × 2 = ~48 | Семейство HAC ≥1 passing |
| S4 | Positive controls: coverage на AC-P1…P8 (кроме P9) | Наследование size-validity | Те же методы, где null size-valid, β₁∈{0.10,0.20,0.40} | n=300, n_rep=10 000, 3 уровня | 10 000 на ячейку | ~27 DGPs × методы × 3 × 2 | Расширение evidence базы |
| S5 (PATH C опционально) | C06 (Student-t QMLE + sandwich SE) на AC-N12 при N_REP=10 000 | Подтвердить решение блока AC-N12 | C06 на AC-N12 (и AC-P10) | n=300, n_rep=10 000 | 10 000 | ~2–4 вычисления × 2 | Устранение блока AC-N12 |

### 8.2 Сравнение вариантов

| Вариант | Состав | Научная ценность | Стоимость | Рекомендация |
|---|---|---|---|---|
| Полный repeat | Все 84 ячейки Validation A/B × все методы × 3 уровня × 2 валидации | Избыточна; Type I/power/multiple testing уже verified | Очень высокая (~20+ часов) | Не рекомендуется |
| Минимальный набор (S1–S4) | Только недостающее CI coverage, size-valid DGPs | Обеспечивает те же выводы о применимости семейств | Умеренная (~4–15 часов) | **Рекомендуется** |
| Последовательный с чекпоинтами | S1→S2→S3→S4 с промежуточными чекпоинтами и остановкой при блоке | Позволяет остановиться при подтверждении научного блока без лишних вычислений | Адаптивная | Применять к минимальному набору |

**Критерии остановки:** если S2 подтверждает不可executeимость subsampling при b=6 на AC-N6/8/12, дальнейшие вычисления subsampling на этих DGPs не требуются (блокер документирован). Если S1 показывает, что ни один bootstrap/wild метод не проходит ≥1 DGP все 3 уровня, семейство считается неудовлетворяющим §12 без дополнительных вычислений.

**Не запускать в этой задаче:** все вычисления заблокированы governance (Research Status = PAUSED, can_run_confirmatory = NOT ALLOW, Experiment Gate BLOCKED, §8 задания).

---

## 9. Проект новой preregistration (структура, не заморозка)

Текущая v1.4.0-AC11 принимает Reading B. Любое изменение/расширение дизайна должно быть оформлено новой versioned preregistration **до** confirmatory runs. Замораживать preregistration самостоятельно — не разрешено (только владелец).

### 9.1 Структура новой версии (v1.4.1-AC11 или v1.3.1-AC11)

**Раздел 1 — Цели и Reading**
- Цель A: Reading A (per-method-family с документированными блокаторами subsampling и AC-N12).
- Цель B: Reading B (строгий per-DGP, AC-N12 обязателен) — остаётся вариантом только при поправке preregistration или PATH C.
- Явное разделение заключений: Reading A ≠ Reading B; успех A не делает B пройденным.

**Раздел 2 — Гипотезы**
- H_A1: Каждое из семейств HAC, bootstrap, wild-bootstrap имеет ≥1 passing method×DGP combination на size-valid DGPs (все 3 уровня в MC CI).
- H_A2: subsampling-семья не может удовлетворить §12 при n=300 (документированный блокер).
- H_B1: Каждый обязательный DGP (включая AC-N12) имеет валидный CI coverage при n=300 (Reading B) — научно Unsupported при текущих методах.
- H_C (PATH C): C06 (Student-t QMLE + sandwich SE) обеспечивает валидное покрытие на AC-N12 при n=300 (требует confirmatory N_REP=10 000).

**Раздел 3 — DGP**
- Полный список: 12 null (AC-N1…N12) + 10 positive (AC-P1…P10 × 3 эффекта) = 42 ячейки.
- AC-N12: обязателен для Reading B; документированный блокер для Reading A; решается через C06 для PATH C.
- AC-P9: descriptive only, не gating.

**Раздел 4 — Методы**
- 12 методов (3 HAC + 9 bootstrap/wild/subsampling), studentized CI, b=6, block_len=11, p=1/11, n_bootstrap=2 000.
- subsampling: b=6 канонический; результаты честно по DGP×уровню; блокер документирован.
- Sieve bootstrap: не в.confirmatory наборе (FAILS AC-N12).
- PATH C опционально: C06 как валидный метод для AC-N12.

**Раздел 5 — Параметры**
- n=300, n_rep=10 000, α=0.05, уровни 90/95/99, MC CI band фиксировано.
- comp_seed на (series, DGP, method); fresh confirmatory семена A и B.

**Раздел 6 — Acceptance criteria**
- Cell PASS: coverage ∈ MC CI band на всех 3 уровнях.
- Family claim: HAC ∧ bootstrap ∧ wild-bootstrap ≥1 passing method×DGP.
- Subsampling: CANNOT BE MET при n=300 (Reading A блокер).
- AC-N12: SIZE_INVALID для всех CI методов (Reading A); валидный метод требуется (Reading B) или C06 (PATH C).
- Семейный PASS не объявляется, если отдельные обязательные DGP не проходят.

**Раздел 7 — Multiplicity control**
- Cell-level: не корректируется (fixed MC band).
- Семейное утверждение: ≥1 правило, явная оговорка оmultiplicity (см. AC11_MULTIPLE_TESTING_POLICY.md).
- ТОСТ/эквивалентность: открытый пункт, не изобретать маржу.

**Раздел 8 — Seed allocation policy**
- confirm_A = fresh (не 555774268/2026112704 без повторного owner-одобрения; эти зарезервированы), confirm_B = fresh.
- Collision check против всех существующих семян.
- comp_seed indépendant; hash() запрещён.

**Раздел 9 — Stopping rules**
- Seed collision; source hash mismatch vs manifest; stop file изменён; PAUSED lifted; метод NaN >50% репликаций на DGP; crash без чекпоинта.

**Раздел 10 — Критерии исключения**
- AC-N12, AC-P10: SIZE_INVALID (Reading A) / обязательны (Reading B).
- AC-P9: descriptive only.
- Методы SIZE_INVALID / METHOD_INAPPLICABLE для DGP: не вычисляются.

**Раздел 11 — План независимой проверки**
- Unabhängige критик: APPROVED signoff до confirmatory.
- Внешний аудитор (другой провайдер, не OpenCode) для подтверждения кода, семян, статистической логики.
- Self-audit после выполнения.

**Раздел 12 — Правила интерпретации**
- Диагностика ≠ валидация.
- Блокеры документируются с доказательствами, не forcing к PASS.
- Чтение A и чтение B существуют отдельно.

### 9.2 Что должно одобрить владелец и независимый критик

| Пункт | Одобряет владелец | Одобряет критик |
|---|---|---|
| Выбор Reading A vs Reading B vs PATH C | Да | Консультация |
| Новая versioned preregistration + SHA-256 | Да | Review |
| Fresh confirmatory семена + collision check | Да | Review |
| can_run_confirmatory = ALLOW | Да | Проверка |
| Research Status lifted from PAUSED | Да | — |
| Critic signoff = APPROVED | — | Да (independent) |
| Принятие блокаторов subsampling / AC-N12 | Да | Review |
| PATH C (C06 для AC-N12) + поправка preregistration | Да | Да |

---

## 10. Governance-зависимости

Текущие состояния сохраняются и не могут быть изменены агентом:
- Research Status = PAUSED
- `can_run_confirmatory = NOT ALLOW`; Experiment Gate = BLOCKED
- critic signoff = NOT APPROVED / PENDING
- `autonomous_stop.txt` = STOP; `data_acquisition_stop.txt` = STOP
- Protected holdout закрыт

**Конъюнкция для confirmatory A+B (из AF_DEPENDENCY_AND_AUTHORIZATION_MATRIX.md):**
Требуются ВСЕ: (1) выбор Reading A vs B, (2) одобрение v1.4.0-AC11/поправка, (3) critic signoff APPROVED, (4) снятие PAUSED, (5) fresh семена + collision check, (6) выравнивание кода/preregistration b=6, (7) новая versioned preregistration SHA-256, (8) `can_run_confirmatory = ALLOW`.

Item 8 (`can_run_confirmatory = ALLOW`) необходим, но НЕ достаточен — не перекрывает Research Status = PAUSED или stop files = STOP.

**Запрещено агенту:** запускать Monte Carlo; повторный запуск Validation A/B; запуск Variant A/B; генерация/выделение семян; запуск confirmatory A/B; доступ к protected holdout; изменение STOP, Research Status, Confirmatory Gate, `can_run_confirmatory`, critic signoff; замораживание новой preregistration; переход к AF. Не использовать confirmatory семена 555774268 и 2026112704.

Разрешено: чтение, анализ, проверка существующих артефактов, подготовка документов.

---

## 11. Критерии перехода к AF (READY_FOR_AF_OWNER_REVIEW)

### 11.1 Фактические требования AF (по документации, не придуманы)

Источник: `PHASE15_AC_N12_RESOLUTION\docs\AF_DEPENDENCY_AND_AUTHORIZATION_MATRIX.md`, `AC11_AF_ARCHITECTURE_COMPARISON.md`, `AC11_FINAL_OWNER_DECISION_PACKAGE.md`.

- AC-11 НЕ является жёсткой технической зависимостью в коде. `READY_FOR_AF_OWNER_REVIEW` — отдельная governance gate.
- AC-11 completion является административным prerequisite для `READY_FOR_AF_OWNER_REVIEW`.
- AF owner review — отдельная, последующая gate (не автоматически запускается AC-11).
- Альтернативная квалификационная gate (двухуровневый Statistical Toolkit GATE_4) потенциально может обеспечить эквивалентную или лучшую статистическую защиту — требует поправки preregistration.
- AF может продолжаться с ограниченной статистической применимостью только если AF requirements это permitting.

### 11.2 Что требуется для READY_FOR_AF_OWNER_REVIEW

| # | Условие | Источник | Статус |
|---|---|---|---|
| 1 | Owner決定 Reading A vs Reading B vs PATH C | AF matrix item 1 | Undecided |
| 2 | Новая versioned preregistration одобрена + SHA-256 | AF matrix item 2, 7 | DRAFT / не approuvée |
| 3 | Critic signoff APPROVED | AF matrix item 3 | NOT APPROVED |
| 4 | Research Status lifted from PAUSED | AF matrix item 4 | PAUSED |
| 5 | Fresh confirmatory семена + collision check | AF matrix item 5 | NOT GENERATED |
| 6 | Код/preregistration выровнены b=6 | AF matrix item 6 | MISMATCH (код b=6, но документация/версии разнятся) |
| 7 | `can_run_confirmatory = ALLOW` | AF matrix item 8 | NOT ALLOW |
| 8 | Confirmatory A + B выполнены | AF matrix item 9 | NOT executed |
| 9 | Independent self-audit + critic review | AF matrix item 10 | Not done |
| 10 | AC-11 COMPLETED declaration | AF matrix item 11 | NOT COMPLETED |
| 11 | `READY_FOR_AF_OWNER_REVIEW` SET | AF matrix item 12 | NOT SET |

### 11.3 Допускает ли AF методы с ограниченной областью применимости?

- Под Reading A (PATH B): да — AC-N12 документирован как блокер, исключён из CI coverage; claims ограничены size-valid method×DGP cells.
- Под Reading B (PATH A): нет — AC-N12 блокирует принятие AC-11.
- Под PATH C: да — через toolkit с statistical abstention, но требует поправки preregistration.
- Под PATH D (decouple): только если AF requirements permitting restricted progression; AC-N12 limitation должна раскрываться в AF reporting.

### 11.4 Что произойдёт, если Reading A завершён, а Reading B не пройден

- Reading A завершён с документированными блокаторами (subsampling不可executeима; AC-N12 SIZE_INVALID) → AC-11 может быть объявлен COMPLETED (Reading A scope) → `READY_FOR_AF_OWNER_REVIEW` может быть установлен → AF owner review отдельная gate.
- Reading B не пройден при n=300 (AC-N12 SIZE_INVALID, subsampling不可executeима) → это НЕ блокирует Reading A, если владелец явно принял Reading A scope.
- Важно: successful Reading A не используется для объявления Reading B пройденным. Если владелец требует Reading B, AC-11 при n=300 невозможен без поправки preregistration или PATH C.

### 11.5 Точные критерии READY_FOR_AF_OWNER_REVIEW (не устанавливать агентом)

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

## 12. Рекомендуемый порядок выполнения

Этапы строго последовательны там, где есть зависимости; параллельно — только независимые подготовительные работы (документирование).

### Этап 0 — Подготовка (выполнено в рамках этой задачи)
- Восстановлено актуальное состояние по первичным артефактам.
- Подтверждено различие Validation A/B и Reading A/B.
- Сформирована интегрированная структура, матрица требований, списки выполненного/недостающего, научные блокеры.
- Подготовлен проект структуры новой preregistration.
- Определены criteria READY_FOR_AF_OWNER_REVIEW.

### Этап 1 — Owner-решение поscope (критично, блокирует всё остальное)
- Владелец выбирает: Reading A (per-method-family с документированными блокаторами), Reading B (строгий per-DGP, требует поправки preregistration при n=300), или PATH C (toolkit с C06 для AC-N12, требует поправки preregistration).
- Результат: задокументированное решение, согласованное с независимым критиком.

### Этап 2 — Новая versioned preregistration (владелец)
- На основе проекта §9, с отдельными целями A и B, гипотезами, DGP, методами, параметрами, acceptance criteria, multiplicity control, seed allocation, stopping rules, критериями исключения, планом независимой проверки, правилами интерпретации.
- Владелец утверждает; SHA-256 фиксируется до любых вычислений.
- Критик ревьюирует.

### Этап 3 — Governance-разблокировка (владелец, только после Этапа 2)
- Назначить независимогоcritika → signoff = APPROVED.
- Владелец снимает Research Status с PAUSED.
- Владелец устанавливает `can_run_confirmatory = ALLOW`.
- Experiment Gate все 8 проверок pass.

### Этап 4 — Семена (владелец + исполнитель, после Этапа 3)
- Сгенерировать fresh confirmatory семена A и B с collision check против всех существующих семян.
- Не использовать 555774268 / 2026112704 без повторного owner-одобрения (зарезервированы).

### Этап 5 — Confirmatory A + B (исполнитель, только после Этапов 1–4)
- Минимальный набор вычислений (S1–S4, §8.1) по size-valid DGPs, уровни 90/95/99, n_rep=10 000.
- Обе валидации A и B; nessuna substitutes another.
- Чекпоинты после каждого вычисления; resume с последнего корректного чекпоинта.

### Этап 6 — Само-аудит + независимая критик-проверка
- Independent self-audit реализации CI, cobertura, MC CI, применимости DGP, семян.
- Критик-ревью первичных данных, кода, формул, доказательств.

### Этап 7 — Декларация AC-11 COMPLETED + READY_FOR_AF_OWNER_REVIEW
- Владелец объявляет AC-11 COMPLETED (с блоками для Reading A, без для Reading B/PATH C).
- Устанавливается `READY_FOR_AF_OWNER_REVIEW` (решение владельца).

### Этап 8 — AF owner review (отдельная gate, после Этапа 7)
- Не является частью этой задачи.

**Количество отдельных экспериментальных этапов:** минимально 4 экспериментальных этапа (S1 bootstrap/wild-bootstrap, S2 subsampling, S3 HAC, S4 positive controls) × 2 валидации (A, B), плюс опциональный S5 (C06 на AC-N12) при PATH C. Все требуют разблокировки governance и не запускаются в этой задаче.

**Что можно переиспользовать:** Validation A и B (Type I/power/multiple testing, D-5 coverage, power), hac_fixed_lag результаты (как FAIL evidence), subsample_b=6 (исправлено в коде), Variant A диагностика (только для планирования), seed allocation (555774268/2026112704 как резерв, не для использования без одобрения), SHA-256 манифесты, тесты не-Monte Carlo.

**Вопросы для владельца и критика:**
1. Принять Reading A, Reading B или PATH C?
2. Если Reading A: утвердить новую versioned preregistration с документированными блокаторами subsampling и AC-N12.
3. Признать AC-N12 SIZE_INVALID для всех CI методов и subsampling-семью不可executeимой при n=300 — без изменения acceptance criteria.
4. Назначить независимогоcritika (внешнего, не OpenCode-провайдера) и получить signoff = APPROVED.
5. Достаточно ли AC-11 COMPLETED с блоками (Reading A) для перехода к AF, или требуется полный per-DGP проход (Reading B) — что при n=300 невозможно без поправки.
6. Оценить риск преждевременного перехода к AF при нерешённом AC-11 (§7.9 AF matrix).
7. Если PATH C: утвердить поправку preregistration с включением C06 для AC-N12.

---

## ФИНАЛЬНАЯ ОДНОЗНАЧНАЯ РЕКОМЕНДАЦИЯ

### Какой дизайн следует принять

**Принять гибридный дизайн: Reading A как основу завершения AC-11 с документированными научными блокаторами (subsampling-семья不可executeима при n=300; AC-N12 SIZE_INVALID для всех CI методов), с параллельным сохранением Reading B как отдельного, не пройденного при n=300 заключения. Рассмотреть PATH C (включение C06 для AC-N12 через поправку preregistration) как наиболее статистически обоснованный путь устранения блока AC-N12, если владелец готов к поправке preregistration.**

### Почему это соответствует цели HYBRID

- Цель HYBRID — корректно закрыть AC-11 и перейти к AF, не ослабляя статистические требования ради формального PASS.
- Reading A позволяет честно завершить AC-11 с документированными ограничениями, не forcing к PASS на невыполнимых при n=300 комбинациях.
- Reading B сохранён как строгое замеряемое заключение; успех Reading A не выдаётся за успех Reading B.
- PATH C (C06) предлагает реальное статистическое решение блока AC-N12, а не формальное обходное решение.
- Минимизированы повторные вычисления: только недостающее CI coverage, без повторения Validation A/B.

### Какие работы действительно обязательны

1. Owner-решение поscope (Reading A / Reading B / PATH C).
2. Новая versioned preregistration + SHA-256 (до любых вычислений).
3. Independent critic signoff = APPROVED.
4. Снятие Research Status с PAUSED; `can_run_confirmatory = ALLOW`.
5. Fresh confirmatory семена A + B с collision check.
6. Confirmatory A + B (минимальный набор S1–S4, опционально S5 при PATH C).
7. Independent self-audit + критик-ревью.
8. Декларация AC-11 COMPLETED + `READY_FOR_AF_OWNER_REVIEW` (решение владельца).

### Сколько отдельных экспериментальных этапов потребуется

Минимум **4 экспериментальных этапа** (S1 bootstrap/wild-bootstrap, S2 subsampling b=6, S3 HAC andrews/prewhiten, S4 positive controls) × **2 валидации** (A и B), плюс опциональный **S5 (C06 на AC-N12)** при выборе PATH C. Все экспериментальные этапы требуют предварительной разблокировки governance и **не запускаются в этой задаче**.

### Какие результаты можно переиспользовать

Validation A и B (в полном объёме для Type I error, power, multiple testing, D-5 coverage, power), hac_fixed_lag результаты (как документация FAIL), subsample_b=6 (исправлено в коде), Variant A диагностика (только для планирования, не для закрытия §12), seed allocation резерв, SHA-256 манифесты, тесты не-Monte Carlo.

### Какие вопросы должен решить владелец и критик

См. перечень в §12 (пункты 1–7) и §9.2. Ключевые: выбор scope, утверждение новой preregistration, назначение независимого критика, достаточность AC-11 с блоками для AF, PATH C vs Reading A.

---

**Статус задачи:** `TASK_COMPLETE` — план подготовлен. Эксперименты не запускались. Ожидается ручное решение владельца.

*Все утверждения сверены с первичными артефактами: `AC11_TECHNICAL_CLOSURE_AUDIT.md`, `AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md`, `AC11_PREREGISTRATION_V1_4_0_AC11.md` (v1.4.0-AC11), `AC11_OWNER_DECISIONS_LOG.md` (D1–D9), `AC11_OWNER_DECISION_MEMO.md` (v1.4.1-RC1), `AC11_MULTIPLE_TESTING_POLICY.md`, `AC11_DEFECT_LEDGER.md`, `AC11_DGP_COVERAGE_GAPS.md`, `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md`, `AC11_OWNER_DECISION_BRIEF.md`, `AC11_REQUIREMENT_RECONCILIATION.md`, `PHASE15_AC_N12_RESOLUTION\docs\AC11_AF_ARCHITECTURE_COMPARISON.md`, `PHASE15_AC_N12_RESOLUTION\docs\AF_DEPENDENCY_AND_AUTHORIZATION_MATRIX.md`, `PHASE15_AC_N12_RESOLUTION\docs\FINAL_RECOMMENDATION.md`. Гипотезы не выдаются за факты.*
