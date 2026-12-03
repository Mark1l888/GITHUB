# HYBRID 3.0 — AC-11 PATH A: НЕЗАВИСИМЫЙ МЕТОДОЛОГИЧЕСКИЙ ОТЧЁТ РЕВЬЮ (Stage 1)

**Рецензент:** независимый методологический критик  
**Дата:** 01.12.2026  
**Объект ревью:** `AC11_PATH_A_PREREGISTRATION_DRAFT.md` (DRAFT / NOT APPROVED)  
**Статус заключения:** **NOT APPROVED**  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop-файлы = STOP  
**Техническое одобрение выпуска:** НЕ выдаётся (Stage 1 — только методологический ревью)

---

## 0. Исполнительное резюме

Новая AC-11 Path A preregistration **не прошла методологический ревью Stage 1**. Основная причина — невозможность верифицировать личность анализируемого артефакта (SHA-256 не совпадает с эталоном), что является неотъемлемым предварительным условием любого корректного ревью. Дополнительно выявлены несоответствия в определении единицы классификации computation matrix, неверифицируемый подсчёт исключений AC-P10, дефект перечисления subsampling ячеек (пропуск AC-N10) и ряд открытых нормативных вопросов (multiple testing, внешний timestamp, выравнивание версий кода).

Никакое confirmatory выполнение не авторизовано. Critic signoff не создаётся.

---

## 1. Проверка идентичности артефакта (SHA-256) — NOT VERIFIED ⛔

Это **первое и блокирующее** условие ревью. Задание требует сперва подтвердить, что анализируется именно файл `AC11_PATH_A_PREREGISTRATION_DRAFT.md` с эталонным SHA-256.

| Параметр | Ожидаемое значение | Фактическое значение | Статус |
|----------|-------------------|---------------------|--------|
| SHA-256 preregistration draft | `D59428C032D725D1A12D6EF91E4B50F86603D5A8B4AD2DBFBF6B1AEE0431FC6D` | `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` | **НЕ СОВПАДАЕТ** |
| Размер файла | 46 475 байт (per handoff) | 60 353 байт (per `Get-ChildItem`) | **НЕ СОВПАДАЕТ** |
| Путь | `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md` | тот же | — |

**Метод проверки:** `Get-FileHash -Path "D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md" -Algorithm SHA256`.

**Вывод:** Личность анализируемого файла **НЕ ПОДТВЕРЖДЕНА**. Файл на диске не является тем артефактом, который идентифицируется эталонным хешем `D59428C0…`. Разница в размере (~14 КБ) исключает説ление различием только концов строк (CRLF/LF) — это различное содержимое.

Все последующие наблюдения по содержимому относятся к **фактическому файлу на диске** (`C5E2F722…`), но его соотнесение с claim'нутым артефактом `D59428C0…` является **NOT VERIFIED**. Это само по себе блокирует методологическое одобрение.

**Обязательное действие 1 (блокирующее):** Перепроверить личность файла — повторно вычислить SHA-256, сверить с эталоном `D59428C032D725D1A12D6EF91E4B50F86603D5A8B4AD2DBFBF6B1AEE0431FC6D`, устранить расхождение (восстановить правильную версию файла или скорректировать эталонный хеш с обоснованием). Без этого ревью не может считаться проведённым над верным документом.

---

## 2. Проверка нормативной основы

### 2.1 Соответствие исходной цели AC-11 — VERIFIED

Новая preregistration позиционирует себя как Path A — завершение исходной AC-11 (CI coverage confirmatory validation) без изменения исходных критериев задним числом.

**Первичные источники:**
- `AC11_PATH_A_PREREGISTRATION_DRAFT.md` §0: "Путь: Path A — завершение исходной AC-11 (CI coverage confirmatory validation) без изменения исходных критериев задним числом"; "Она НЕ является изменением v1.4.0-AC11 задним числом: v1.4.0-AC11 остаётся FROZEN и не подлежит редактированию."
- `AC11_PREREGISTRATION_V1_4_0_AC11.md` §0 (базовая, FROZEN): "This preregistration v1.4.0-AC11 supplements the base preregistration v1.1.0-FIXED... It is FROZEN: no element may be changed after seeing confirmatory results."
- `AC11_OWNER_DECISION_PACKAGE.md` §4: рекомендуется "Принять Path A (исходная полная AC-11, v1.4.0-AC11 §16) с документированными статистическими блокерами."

**Оценка:** Соответствие исходной цели AC-11 подтверждено. Новая версия является prospective, versioned и transparent. Изменения перечислены в §18 (чangelog) с обоснованием и нормативным статусом.

### 2.2 Корректность переноса требований v1.4.0-AC11 — VERIFIED

Все §2 элементы v1.4.0-AC11 перенесены без произвольного изменения:

| Элемент v1.4.0-AC11 §2 | Значение | В новой preregistration | Статус |
|------------------------|----------|------------------------|--------|
| Полный список DGP | 12 neg + 10 pos × 3 эффекта | §2 эл.1 | Соответствует |
| n_rep, α | 10 000; 0.05 two-sided | §2 эл.3 | Соответствует |
| CI методы (12) | HAC 3 + bootstrap/wild/subsampling 9 | §2 эл.6 | Соответствует |
| n_bootstrap | 2 000 | §2 эл.7 | Соответствует |
| b (subsampling) | floor(300^(1/3)) = 6 | §2 эл.8 | Соответствует |
| block_len | 11 | §2 эл.9 | Соответствует |
| Уровни доверия | 90/95/99 | §2 эл.11 | Соответствует |
| MC CI полосы | при n_rep=10 000 | §2 эл.12-13 | Соответствует |
| Size-validity gate | [0.0457, 0.0543] | §2 эл.16 | Соответствует |
| Две серии (A+B) | обе вычисляют CI coverage | §2 эл.19 | Соответствует |
| comp_seed | формула §2 эл.20 | §2 эл.20 | Соответствует |

### 2.3 D3 / Reading B разрешает исключения AC-N12 и AC-P10 — VERIFIED

**Первичные источники:**
- `AC11_PREREGISTRATION_V1_4_0_AC11.md` §4: "Reading B is adopted. AC-N12 and AC-P10 are documented statistical limitations (blockers): ALL METHODS SIZE_INVALID or METHOD_INAPPLICABLE. No CI coverage is computed for AC-N12/AC-P10. AC-11 can complete with the blocker documented with evidence, not forced to PASS."
- `AC11_OWNER_DECISIONS_LOG.md` Entry D3 (2026-11-29, Owner): та же формулировка; вариант Reading B принят.
- `AC11_PATH_A_PREREGISTRATION_DRAFT.md` §4: Reading B принято; точный объём действия D3 зафиксирован.

**Точный объём D3 (первичные источники):**
| Объект | Охвачено D3? | Источник |
|--------|-------------|----------|
| AC-N12 CI coverage (все методы) | ДА | D3 Entry D3; v1.4.0-AC11 §4 |
| AC-P10 CI coverage (все методы) | ДА (maps к AC-N12) | D3 Entry D3; v1.4.0-AC11 §4 |
| Subsamping family | НЕТ | Entry D3 §1.3: "D3 НЕ охватывает subsampling family — отдельное решение D5" |
| Другие DGP / методы | НЕТ | D3 применяется только к AC-N12 и AC-P10 |

### 2.4 Область действия D3 не расширена — VERIFIED

D3 применяется только к AC-N12 и AC-P10. Не распространяется на subsampling, HAC/bootstrap/wild-bootstrap на других DGPs, или любую другую часть матрицы. Подтверждено в v1.4.0-AC11 §4, Owner Decisions Log D3, и новой preregistration §4.3.

### 2.5 Разделение D3 и D-5 — VERIFIED

| Аспект | D3 (Reading B) | D-5 (capability matrix) |
|--------|---------------|------------------------|
| Плоскость | CI coverage §12 | Детекция / Type I error (Validation A/B) |
| Объект | AC-N12 / AC-P10 | Применимость методов к структурам DGP |
| Решение | Owner D3, 2026-11-29 | Owner решение, Option B, 25.11.2026 |
| Статус | Документированный блокер CI coverage | Не смешивается с Reading B |

Новая preregistration §4.3 и `AC11_OWNER_DECISION_PACKAGE.md` §1.3 явно разделяют эти концепции. Смешивание объявлено недопустимым.

### 2.6 Administrative COMPLETED с документированными блокерами — VERIFIED (теоретически)

**Первичные источники:**
- `AC11_PREREGISTRATION_V1_4_0_AC11.md` §16 element 8: "Genuine failures (subsampling family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS."
- Owner Decisions Log Entry D3, consequence #2: "COMPLETED does NOT mean unconditional PASS; genuine failures documented honestly, not forced to PASS."
- Новая preregistration §16, элемент 8: та же формулировка.

**НО:** Это возможно только при условии выполнения элементов §16 №1–7 (обе серии Confirmatory A+B вычислены, каждая семейства HAC/bootstrap/wild-bootstrap имеют ≥1 passing method×DGP, SHA-256 зафиксировано, self-audit пройден и т.д.). На текущем этапе ни один из этих элементов не выполнен (confirmatory не запускалось, critic signoff = PENDING, Research Status = PAUSED).

**Вывод:** Критерий завершения допускает administrative COMPLETED с документированными блокерами, но только после выполнения всех остальных обязательных условий §16. В текущем состоянии — BLOCKED.

---

## 3. Независимая проверка computation matrix

### 3.1 Арифметика и общая полнота

| Категория (per задача) | Cells | Арифметическая проверка |
|-------------------------|-------|------------------------|
| Mandatory confirmatory | 482 | 608 − 18 − 54 − 54 = 482 ✓ |
| AC-N12 exclusions (D3) | 18 | — |
| AC-P10 exclusions (D3) | 54 | — |
| Subsamping blockers | 54 | — |
| **Итого** | **608** | **482 + 18 + 54 + 54 = 608 ✓** |

Арифметическая контрольная сумма сходится. 26 исторических некредитуемых вычислений (b=7, seed 2026112703) НЕ вычтены из 608 — верно per v1.4.0-AC11 §2 эл.6 и новой preregistration §2 эл.24.

**Однако** арифметическая сходимость не гарантирует корректность классификации. Выявлены фундаментальные несоответствия в определении единицы измерения.

### 3.2 Дефект: несоответствие определения "ячейки" (критично)

Новая preregistration Приложение A определяет:
- **Matrix cell** = method × DGP × series (без уровня доверия)
- Итого 608 ячеек = 304 (Series A) + 304 (Series B)
- Каждая ячейка оценивается на 3 уровнях (90/95/99) → 1824 оценки coverage

Но классификационная таблица задачи использует **разные единицы** для разных категорий:

| Категория | Claim'нутое значение | Derivation (с уровнями) | Derivation (без уровней, per App. A) | Расхождение |
|-----------|---------------------|------------------------|-------------------------------------|-------------|
| AC-N12 exclusions | 18 cells | 3 метода × 3 уровня × 2 серии | 3 метода × 2 серии = **6 cells** | ×3 завышено (уровни учтены как ячейки) |
| AC-P10 exclusions | 54 cells | 3 метода × 3 эффекта × 3 уровня × 2 серии | 3 метода × 3 эффекта × 2 серии = **18 cells** | ×3 завышено |
| Subsamping blockers | 54 cells | ~9 ДГП × 3 уровня × 2 серии | 9 ДГП × 2 серии = **18 cells** | ×3 завышено (и только отриц. ДГП) |
| Mandatory | 482 cells | — | 608 − 6 − 18 − 18 = **566 cells** | не сходится с 482 |

**Проблема:** Классификационная таблица смешивает две единицы измерения:
- Итого 608 — в единицах "ячеек" (без уровней) ✓
- Подкатегории AC-N12/AC-P10/Subsamping — в единицах "оценок coverage" (с уровнями) ✗

Это делает классификацию **неверифицируемой** в текущей форме. Невозможно установить, соответствует ли claim'нутое распределение (482/18/54/54) реальному распределению 608 ячеек без уровней.

**Обязательное действие 2 (блокирующее):** Привести классификацию к единой единице измерения (ячейка = method × DGP × series, без уровней) или явно пересчитать все категории в оценки coverage (all ≡ 1824). Перепроверить, что каждая из 608 исходных ячеек имеет ровно одну классификацию.

### 3.3 AC-N12 исключения (18 cells) — PARTIALLY VERIFIED

**Первичные данные (матрица §3.7, применимые DGP):**
- `hac_prewhiten`: "Serial dependence" — применим к AC-N2,N3,N6,N7,N10,N12 (включая N12)
- `dependent_wild_bootstrap_studentized_rademacher`: "Все 12 структур" — включая N12
- `dependent_wild_bootstrap_studentized_mammen`: "Все 12 структур" — включая N12
- Остальные 9 методов НЕ применимы к N12 per §3.7 (METHOD_INAPPLICABLE, не создают ячеек)

**Подсчёт ячеек AC-N12 (без уровней):**
- 3 применимых метода × 2 серии = **6 ячеек**
- Все 3 метода SIZE_INVALID на N12 per D3 → все 6 исключены
- С уровнями: 6 × 3 = **18 оценок coverage**

**Оценка:** Подсчёт 18 верен только если считать оценки coverage (с уровнями). В единицах ячеек (без уровней) должно быть 6. Классификационная таблица не указывает, какую единицу она использует. **NOT VERIFIED** в текущей форме.

### 3.4 AC-P10 исключения (54 cells) — NOT VERIFIED

**Первичные данные:**
- D3: "AC-P10, which maps to AC-N12" — AC-P10 структурно идентичен AC-N12 (только β₁ изменён)
- Новая preregistration Приложение A.2: "D3 исключение — AC-P10 (все методы × 3 эффекта) | C | C × 3 | D3 (Entry D3; AC-P10 maps к AC-N12)"
- `AC11_PATH_A_PREPARATION_REPORT.md` §3.2: "C = количество применимых методов AC-P10 × 3 эффекта (точка требует уточнения из матрицы)"

**Проблема:** Значение C **не определено** ни в preregistration, ни в computation matrix. Приложение A.2 оставляет A, B, C, D как неопределённые переменные, требующие уточнения из `AC11_COMPUTATION_MATRIX.md`. Но computation matrix §2.2 не提供т детальную разбивку положительных DGPs по методам.

**Расчёт (гипотеза):** Если применимые методы на AC-P10 те же 3 (hac_prewhiten, DWB_rad, DWB_mam), то:
- 3 метода × 3 эффекта × 2 серии = 18 ячеек (без уровней)
- С уровнями: 18 × 3 = 54 оценок coverage

Но это гипотеза, не подтверждённая первичными источниками. **NOT VERIFIED** — AC-P10 исключение не может быть независимо верифицировано без детальной матрицы положительных DGPs.

**Обязательное действие 3:** Предоставить детальную классификацию положительных DGPs (AC-P1…P10 × эффекты × методы) с точным значением C и подтвердить, что все ячейки AC-P10确实 classificerenы под D3.

### 3.5 Subsamping 54 cells — PARTIALLY VERIFIED / ДЕФЕКТ

**Первичные данные:**
- Матрица §2.1: subsampling применима к "Простые структуры только; НЕ AC-N6, AC-N8, AC-N12 при n=300" → 9 ДГП: N1,N2,N3,N4,N5,N7,N9,N10,N11
- Owner Decisions Log Entry D5: subsampling family requirement CANNOT BE MET at n=300 — documented blocker
- Новая preregistration §5.2: та же формулировка

**Подсчёт (без уровней):**
- Отрицательные ДГП: 9 ДГП × 2 серии = 18 ячеек-блокеров
- С уровнями: 18 × 3 = 54 оценок coverage

**Дефект 1 — пропуск AC-N10 в перечислении:**
Новая preregistration Приложение A.5 перечисляет только 8 ДГП для subsampling блока (N1,N2,N3,N4,N5,N7,N9,N11), **пропуская N10**, хотя матрица §2.1 явно включает N10. Это приводит к недосчёту на 1 ячейку/серию (2 ячейки всего).

**Дефект 2 — положительные ДГП не учтены:**
`AC11_PATH_A_PREPARATION_REPORT.md` §3.4 указывает "Subsamping blockers (положит. DGPs): 2×B" — то есть существуют дополнительные subsampling блоки для положительных DGPs. Классификационная таблицаclaim'ует 54 subsamping cells, что соответствует только отрицательным ДГП (9 × 3 × 2 = 54 с уровнями). Положительные ДГП не включены в этот подсчёт.

**Обязательное действие 4:** Включить AC-N10 в перечисление subsampling блокачей (Appendix A.5). Определить B (количество субсамплинг-блокеров среди положительных DGPs) и включить в общий подсчёт. Перепроверить, что итог 608 сохраняется.

### 3.6 Двойной счёт и полнота ячеек

| Вопрос | Статус | Обоснование |
|--------|--------|-------------|
| Все ли 608 исходных ячеек присутствуют? | VERIFIED (по общему числу) | 304 × 2 серии = 608 ✓ |
| Ровно одна классификация на ячейку? | NOT VERIFIED | Несоответствие единиц измерения не позволяет подтвердить |
| Совпадают ли method, DGP, series, coverage level? | PARTIALLY | Отрицательные ДГП детализированы; положительные — нет |
| Нет ли двойного счёта? | NOT VERIFIED | См. §3.2 (смешение единиц) |
| Корректно ли различены matrix cells / computation jobs / method×DGP pairs? | NOT VERIFIED | Черновик чётко различает (App. A), но классификационная таблица задачи не следует этой дисплине |

**Вывод по матрице:** Арифметическая сумма 608 верна, но классификация по категориям не может быть независимо верифицирована из-за несоответствия единиц измерения, неопределённой величины C (AC-P10), пропуска N10 и отсутствия детальной разбивки положительных DGPs.

---

## 4. Статистическая состоятельность

### 4.1 Параметры — VERIFIED

| Параметр | Значение per протокол | В preregistration | Статус |
|----------|----------------------|-------------------|--------|
| HAC методы | hac_fixed_lag, hac_andrews, hac_prewhiten | §2 эл.6 | ✓ |
| Bootstrap/wild-bootstrap | 9 методов | §2 эл.6 | ✓ |
| n_bootstrap | 2 000 | §2 эл.7 | ✓ |
| b (subsampling) | floor(300^(1/3)) = 6 | §2 эл.8 | ✓ |
| block_len | 11 | §2 эл.9 | ✓ |
| p (stationary) | 1/11 | §2 эл.10 | ✓ |
| Уровни доверия | 90/95/99 | §2 эл.11 | ✓ |
| N_REP | 10 000 | §2 эл.3 | ✓ |
| MC CI полосы | при n_rep=10 000 | §2 эл.12-13 | ✓ |
| Invalid/non-finite CI | non-covered, не исключаются из знаменателя | §8 (DEFECT-006 fix) | ✓ |
| Две подтверждающие серии | A и B, независимые | §2 эл.19 | ✓ |

### 4.2 Multiple testing — NOT VERIFIED / ОТКРЫТЫЙ ВОПРОС

**Первичные источники:**
- v1.4.0-AC11 §10: "The Holm-Bonferroni policy of v1.1.0-FIXED §13 applies to the original Validation A/B detection family; its applicability to the AC-11 CI-coverage acceptance family is not established and is not silently imported."
- Новая preregistration §10: та же формулировка; "False acceptance is not formally controlled by the fixed-band rule; an equivalence margin (TOST) is an open item for the independent critic / pre-confirmatory review."
- `AC11_DEFECT_LEDGER.md`: DEFECT-023 (MEDIUM) — Multiple testing: false acceptance not controlled; Holm-Bonferroni not applied to CI-coverage family; equivalence margin δ not selected. STATUS: OPEN.
- `AC11_MULTIPLE_TESTING_OPEN_DECISION.md`: S-01 — открытое решение.

**Оценка:** Политика множественного тестирования для famille принятия AC-11 CI coverage не установлена. Это открытый методологический вопрос, требующий решения независимого критика/владельца перед confirmatory. **NOT VERIFIED.**

### 4.3 PW-HAC Phase 9 — VERIFIED как exploratory только

**Первичные источники:**
- `AC11_PATH_A_PREREGISTRATION_DRAFT.md` Приложение B: PW-HAC классифицирован как "Development evidence = YES; Confirmatory accepted = NO; Замена исходной AC-11 CI coverage = NO"
- `AC11_OWNER_DECISION_PACKAGE.md` §2: PW-HAC результаты при n_rep=5,000 (не 10,000), seed 2026112701 (consumed dev seed), нет независимой верификации, не входит в 12-методный confirmatory набор v1.4.0-AC11 §6
- Ранняя версия PW-HAC (Phase 15): coverage 0.928/0.936 при 95% — FAIL

**Оценка:** PW-HAC корректно классифицирован как exploratory development evidence только. Не может заменять исходную CI coverage validation (§12 preregistration). **Нет признаков post-hoc relaxation** — PW-HAC не добавлен в confirmatory family, не заявлен как замена §12.

### 4.4 Post-hoc relaxation критериев — НЕ ОБНАРУЖЕНО

Новая preregistration §19 явно запрещает:
- Изменение acceptance criteria, effect sizes, DGP, семян или порогов после просмотра результатов
- Объявление CI coverage PASS без обеих Confirmatory A и B
- Post-hoc выбор метода на основе confirmatory результатов
- Переключение Reading A↔B после просмотра результатов

Переход к Reading B документирован как owner решение D3 (2026-11-29) с прозрачным changelog (§17), а не как 침묵ное изменение критериев после результатов. **Пост-хок релаксации не обнаружено.**

### 4.5 Независимость двух confirmatory серий — VERIFIED

- Confirmatory A: seed 555774268 (NEW, fresh, OS crypto)
- Confirmatory B: seed 2026112704 (RESERVED, UNUSED)
- comp_seed независимость между сериями проверена (v1.4.0-AC11 §11)
- Ни одна серия не заменяет другую (§16 эл.3)

---

## 5. Completion semantics — VERIFIED

v1.4.0-AC11 §16 и новая preregistration §16 чётко разделяют три статуса:

| Статус | Значение | Текущее состояние |
|--------|----------|-------------------|
| EXECUTION COMPLETED | Все mandatory confirmatory ячейки вычислены | **НЕ ВЫПОЛНЕНО** — confirmatory не запускалось (0/608 creditable) |
| STATISTICAL ACCEPTANCE | Все §16 COMPLETED критерии + критик signoff = APPROVED | **НЕ ВЫПОЛНЕНО** — требует выполнения + ревью критиком |
| ADMINISTRATIVE COMPLETION | Governance флаги (can_run_confirmatory=ALLOW, Research Status lifted, stop-файлы) + финальные артефакты | **НЕ ВЫПОЛНЕНО** — требует действий владельца |

**Может ли AC-11 быть административно завершена при документированных блокерах?**

ДА — per §16 element 8, genuine failures (subsamping family, AC-N12/AC-P10) документируются как блокеры с доказательствами, не принуждаются к PASS, и это не препятствует COMPLETED.

НО — только при условии выполнения элементов §16 №1–7:
1. CI coverage для HAC И bootstrap И wild-bootstrap на всех size-valid DGPs — **НЕ ВЫПОЛНЕНО**
2. Все три уровня внутри MC CI для каждого passing method×DGP — **НЕ ВЫПОЛНЕНО**
3. Обе серии Confirmatory A и B вычислены — **НЕ ВЫПОЛНЕНО**
4. Методы и параметры зафиксированы ДО расчёта — **ЧАСТИЧНО** (preregistration в статусе DRAFT, VERSION PENDING)
5. SHA-256 preregistration зафиксировано ДО расчётов — **НЕ ВЫПОЛНЕНО** (DRAFT, хеш не фиксирован)
6. Независимый self-audit — **НЕ ВЫПОЛНЕНО**
7. Семьи HAC/bootstrap/wild-bootstrap имеют ≥1 passing method×DGP — **НЕ ВЫПОЛНЕНО**

**Вывод:** Administrative COMPLETED с документированными блокерами теоретически допускается протоколом, но требует предварительного выполнения всех остальных §16 элементов. В текущем состоянии AC-11 является **BLOCKED** на всех трёх уровнях завершения. Статистический FAIL не может быть назван PASS.

---

## 6. Итоговое заключение: NOT APPROVED

### Методологическая валидность: NOT VERIFIED

Невозможно установить методическую валидность preregistration, поскольку личность анализируемого файла не подтверждена (SHA-256 mismatch). Содержание фактического файла содержит несколько существенных методических дефектов.

### D3 applicability: VERIFIED

D3 / Reading B корректно применена: покрывает только AC-N12 и AC-P10, не распространяется на subsampling (D5), COMPLETED с документированными блокаторами допускается per §16 element 8.

### Matrix completeness: NOT VERIFIED

Общее число 608 верно (304 × 2 серии), но классификация по категориям не может быть независимо верифицирована из-за:
1. Смешения единиц измерения (ячейки vs оценки coverage с уровнями)
2. Неопределённой величины C (AC-P10 исключения)
3. Пропуска AC-N10 в перечислении subsampling блокеров
4. Отсутствия детальной разбивки положительных DGPs

### Statistical criteria: VERIFIED (параметры), NOT VERIFIED (multiple testing)

Параметры (HAC, bootstrap, wild-bootstrap, subsampling b=6, block_len=11, 90/95/99, N_REP=10 000, MC CI полосы, обработка невалидных репликаций, две серии) соответствуют протоколу. Политика множественного тестирования для famille принятия CI coverage не установлена (открытый вопрос DEFECT-023/S-01).

### Completion criterion validity: VERIFIED (теоретически), BLOCKED (практически)

Критерий §16 допускает administrative COMPLETED с документированными блокерами, но требует выполнения элементов 1–7, которые в текущем состоянии не выполнены.

### Reproducibility requirements: PARTIALLY VERIFIED

- SHA-256 фиксация preregistration: НЕ ВЫПОЛНЕНО (DRAFT, VERSION PENDING)
- External timestamp (M-01): ОТСУТСТВУЕТ (только локальный)
- Версия кода: не выровнена (RC1/RC2/RC4 несовпадение)
- Fresh confirmatory семена: НЕ СГЕНЕРИРОВАНЫ (TBD)
- Critic signoff: PENDING / NOT APPROVED

---

## 7. Таблица доказательств и обязательных исправлений

| ID | Severity | Артефакт | Первичное доказательство | Почему проблема | Обязательное действие | Блокирует одобрение? |
|----|----------|----------|-------------------------|-----------------|----------------------|---------------------|
| CRIT-01 | CRITICAL | `AC11_PATH_A_PREREGISTRATION_DRAFT.md` | Фактический SHA-256 `C5E2F722…` ≠ эталон `D59428C0…`; размер 60,353 ≠ 46,475 байт | Личность артефакта не подтверждена; ревью ведётся над непроверенным файлом | Повторно вычислить SHA-256, сверить с эталоном, восстановить правильную версию или скорректировать эталон с обоснованием | **ДА** |
| METH-02 | HIGH | Классификация матрицы (задача + App. A) | Смешение единиц: итого 608 (без уровней), подкатегории с уровнями (×3) | Невозможно подтвердить ровно одну классификацию на каждую из 608 ячеек | Привести к единой единице измерения; перепроверить распределение 482/18/54/54 | **ДА** |
| METH-03 | HIGH | AC-P10 исключения (54 cells) | Величина C "требует уточнения из матрицы" (App. A.2, Preparation Report §3.2) | Подсчёт AC-P10 не может быть независимо верифицирован | Предоставить детальную матрицу положительных DGPs; определить C; подтвердить 54 или скорректировать | **ДА** |
| METH-04 | MEDIUM | Subsamping перечисление (App. A.5) | N10 отсутствует в списке (8 вместо 9 ДГП); положительные ДГП не учтены (2×B) | Недосчёт ячеек-блокеров; неполный подсчёт 54 | Включить N10; определить B для положительных DGP; перепроверить итог 608 | **ДА** |
| METH-05 | MEDIUM | Multiple testing policy (§10) | Holm-Bonferroni не применён к CI-coverage family; δ не выбран (DEFECT-023, S-01 OPEN) | False acceptance не контролируется формально | Решение独立го критика/владельца; формализовать политику для famille принятия | **ДА** |
| GOV-06 | MEDIUM | External timestamp (M-01) | Отсутствует; только локальный `AC11_TIMESTAMP_PROOF.md` | Нет external pre-results fixation (RFC3161 TSA / OpenTimestamps) | Получить external timestamp или зафиксировать owner waiver с residual risk | **ДА** |
| GOV-07 | MEDIUM | Версии кода (RC1/RC2/RC4) | Три версии кода претендуют на canonicity; хеши манифестов различаются | Нет согласованного release bundle; версия кода не выровнена с preregistration | Выбрать единственную canonical версию; выровнять version pin и хеши | **ДА** |
| GOV-08 | MEDIUM | Critic signoff | PENDING / NOT APPROVED (Owner Decisions Log D9) | Нет独立го external signoff; не может быть самовыдан | Получить независимый external critic signoff = APPROVED | **ДА** |
| GOV-09 | MEDIUM | Fresh confirmatory семена | confirm_A/confirm_B не сгенерированы (TBD, VERSION PENDING) | Нет подтверждающих семян для выполнения | Сгенерировать fresh семена per §11; зафиксировать в AC11_SEED_ALLOCATION.md | **ДА** |
| INFO-10 | LOW | PW-HAC Phase 9 | all_12_dgps_n300.json: n_rep≈5,000, dev seed, не независимо верифицировано | Корректно классифицировано как exploratory; не является дефектом, но требует осознания | Никакое действие не требуется для Stage 1; подтвердить, что PW-HAC не в confirmatory family | НЕТ |

---

## 8. Ответы на конкретные вопросы задания

**Q1. Соответствует ли новая preregistration исходной цели AC-11?**
Да. Path A завершает исходную AC-11 без изменения критериев задним числом. v1.4.0-AC11 остаётся FROZEN.

**Q2. Корректно ли перенесены требования v1.4.0-AC11?**
Да. Все §2 элементы перенесены без изменений (подтверждено первичными источниками).

**Q3. Разрешает ли D3 / Reading B исключения AC-N12 и AC-P10?**
Да. D3 покрывает AC-N12 и AC-P10 (maps к AC-N12). Reading B принята владельцем 2026-11-29.

**Q4. Не расширена ли область действия D3?**
Нет. D3 применяется только к AC-N12 и AC-P10. Subsamping — отдельное решение D5.

**Q5. Правильно ли разделены D3 и D-5?**
Да. D3 — плоскость CI coverage §12; D-5 — capability matrix для Type I error/Validation. Разделение подтверждено первичными источниками.

**Q6. Допускает ли completion criterion administrative COMPLETED с документированными блокерами?**
Да, per §16 element 8. НО только при выполнении элементов 1–7, которые в текущем состоянии не выполнены.

**Q7. Не пересекаются ли исключения AC-N12 и AC-P10?**
Нет, не пересекаются (разные DGPs: отрицательный контроль β₁=0 vs положительный контроль β₁∈{0.10,0.20,0.40}).

**Q8. Действительно ли D3 покрывает все указанные клетки?**
Частично. AC-N12: 3 применимых метода × 2 серии = 6 ячеек (или 18 оценок с уровнями). AC-P10: зависит от неопределённой величины C — не верифицируемо.

**Q9. Не исключены ли дополнительные методы без основания?**
Не установлено. Требуется детальная матрица положительных DGPs для подтверждения.

**Q10. Какой первичный документ разрешает считать 54 subsampling клетки документированными блокерами?**
D5 (Owner Decisions Log Entry D5, v1.4.0-AC11 §5.2), НЕ D-5 capability matrix и НЕ §16单独. D3 не покрывает subsampling.

**Q11. Является ли основанием D-5, отдельное owner decision или §16 preregistration?**
D5 (отдельное owner decision, зафиксировано в Owner Decisions Log Entry D5 и v1.4.0-AC11 §5.2). D-5 capability matrix — separate concept (Type I error/Validation). §16 element 8 разрешает документировать genuine failures как блокеры.

**Q12. Не перепутана ли capability matrix с CI coverage requirements?**
Нет, разделение чётко зафиксировано в preregistration §4.3 и Owner Decision Package §1.3.

**Q13. Доказано ли, что subsampling blocker распространяется на все 54 клетки?**
Частично. 54 соответствует 9 отрицательным ДГП × 3 уровня × 2 серии (с уровнями). Пропущен N10; положительные ДГП (2×B) не учтены. Доказательство неполное.

**Q14. Не требует ли протокол дополнительных вычислений или изменения дизайна?**
Не требует для документации блокеров (Reading B, D5). Но требует выполнения всех 608 ячеек заново (с b=6, fresh семенами) для confirmatory. PW-HAC не заменяет §12 без отдельного научного обоснования и изменения дизайна.

**Q15. Произошло ли post-hoc relaxation критериев?**
Нет. Reading B — документированное owner решение D3 с прозрачным changelog. §19 явно запрещает пост-хок изменения.

**Q16. PW-HAC Phase 9: development evidence не выдаётся за confirmatory acceptance?**
Подтверждено. PW-HAC классифицирован как exploratory только; не может заменять §12 CI coverage validation.

**Q17. Может ли AC-11 быть административно завершена при документированных блокерах?**
Теоретически да (per §16 el.8), но только после выполнения элементов 1–7. В текущем состоянии — BLOCKED на всех трёх уровнях.

**Q18. Не называется ли статистический FAIL результатом PASS?**
Нет. Preregistration §16 явно разграничивает PASS / FAIL / BLOCKED / COMPLETED. FAIL не принуждается к PASS.

---

## 9. Итоговый вердикт

| Критерий | Статус |
|----------|--------|
| Методологическая валидность | **NOT VERIFIED** (SHA-256 mismatch) |
| D3 applicability | **VERIFIED** |
| Matrix completeness | **NOT VERIFIED** (единица измерения, C, N10, положительные ДГП) |
| Statistical criteria | **VERIFIED** (параметры), **NOT VERIFIED** (multiple testing) |
| Completion criterion validity | **VERIFIED** (теоретически), **BLOCKED** (практически) |
| Reproducibility requirements | **PARTIALLY VERIFIED** (SHA-256, timestamp, семена, critic signoff не выполнены) |

**Итоговое заключение: NOT APPROVED**

Методический ревью Stage 1 не может быть завершён положительно до устранения всех блокирующих замечаний (CRIT-01, METH-02, METH-03, METH-04) и открытых нормативных вопросов (METH-05, GOV-06 through GOV-09).

Никакое техническое одобрение выпуска и авторизация выполнения не выдаются. Critic signoff не создаётся.

---

**Приложение: первичные источники, использованные в ревью**

1. `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md` (фактический SHA-256 `C5E2F722…`, эталон `D59428C0…` — НЕ СОВПАДАЕТ)
2. `D:\ft_userdata\AC11_COMPUTATION_MATRIX.md` (SHA-256 `716A7E13…` — совпадает с claim'нутым)
3. `D:\ft_userdata\AC11_PREREGISTRATION_V1_4_0_AC11.md` (в бандле Independent Critic Review, SHA-256 `F79AFAF6…` — FROZEN)
4. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` (SHA-256 `BA3B96BA…` — Entries D1–D9)
5. `D:\ft_userdata\AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_OWNER_DECISION_MEMO.md` (SHA-256 `24539657…` — D3′)
6. `D:\ft_userdata\AC11_OWNER_DECISION_PACKAGE.md` (SHA-256 `ECFD62A1…` — совпадает с claim'нутым)
7. `D:\ft_userdata\AC11_PATH_A_PREPARATION_REPORT.md` (SHA-256 `5991AA5D…` — совпадает с claim'нутым)
8. `D:\ft_userdata\AC11_PATH_A_RELEASE_CANDIDATE_MANIFEST.md` (SHA-256 `AE444D98…` — совпадает с claim'нутым)
9. `D:\ft_userdata\AC11_DEFECT_LEDGER.md` (в бандле, SHA-256 `5CC682DD…` — DEFECT-023 OPEN)

*Отчёт подготовлен независимым методологическим критиком. Stage 1 — только методологический ревью. Технический аудит, код, Gate, интеграционные тесты, confirmatory вычисления, изменение preregistration/Registry/Ledger/STOP/Research Status не выполнялись и не входят в этот отчёт.*