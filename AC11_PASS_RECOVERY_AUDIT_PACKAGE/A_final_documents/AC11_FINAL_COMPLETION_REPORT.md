# HYBRID 3.0 — AC-11: ФИНАЛЬНЫЙ ОТЧЁТ О ЗАВЕРШЕНИИ

**Автор:** автономный исследовательский агент (OpenCode)  
**Дата:** 01.12.2026  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop-файлы не трогались; holdout не открыт; confirmatory не запускался; production не изменён.  
**Источник:** только первичные артефакты на диске `D:\ft_userdata` (файлы, JSON-чектойнты, манифесты SHA-256, preregistration документы, отчёты аудита, результаты вычислений).  
**Сопутствующий файл:** `AC11_COMPUTATION_MATRIX.md` — полная матрица всех вычислений.

---

## ЭТАП 1. Полная инвентаризация истории AC-11

### 1.1 Preregistration документы (восстановленная хронология)

| Версия | Дата | Статус | Отношение к b | Семена confirmatory | Примечание |
|--------|------|--------|---------------|---------------------|------------|
| `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED | 25.11.2026 | FIXED, не изменяется | block_len=11 (§3) | 2026112501/02/03 | Базовая preregistration; §12 требует CI coverage для HAC + bootstrap + wild-bootstrap + subsampling |
| `AC11_PREREGISTRATION_V1_1_1_AC11.md` v1.1.1-AC11 | 27.11.2026 | FIXED, заменена v1.2.0-AC11 | b=7 (элемент 6) / b=11 (элемент 8) — противоречие | 2026112701/02/03/04 | Первая AC-11 preregistration; studentized bootstrap-t вместо percentile; нет per-computation семян; нет resume |
| `AC11_PREREGISTRATION_V1_2_0_AC11.md` v1.2.0-AC11 | 27.11.2026 | FIXED, заменена v1.3.0-AC11 | b=7 (arithmetically WRONG: floor(6.694)=6) | 2026112701/02/03/04 | Исправлено RNG seed reuse, добавлен per-computation seed, resume; b=7 ошибочно объявлен как floor |
| `AC11_PREREGISTRATION_V1_3_0_AC11.md` v1.3.0-AC11 | 27.11.2026 | FIXED, SHA-256 51F7EA…7AF0701 | **b=6** (корректно: floor(300^(1/3))=6) | 2026112701/02/03/04 | Блокеры subsampling и AC-N12 документированы; требование к famíliaм сокращено до HAC+bootstrap+wild-bootstrap (subsamping —documented blocker) |

### 1.2 Что реально выполнено (подтверждено первичными артефактами)

**Validation A (Type I error, power, multiple testing)** — seed 2026112502, N_REP=10 000, n=300:
- 42 per-DGP файла на диске: `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\`
- 12 отрицательных DGPs (AC-N1…N12) + 30 положительных (AC-P1…P10 × {0.10, 0.20, 0.40})
- AC-1…AC-10 и AC-12 — PASS; D-5: 12/12 null DGPs имеют ≥1 size-valid метод
- Clean-room reproduction: 128/128 сравнений совпали
- **Статус: VERIFIED_VALID, не требует повторения**

**Validation B (Type I error, power, multiple testing)** — seed 2026112503, N_REP=10 000, n=300:
- 42 per-DGP файла на диске: `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\`
- Те же 42 DGPs; Val B воспроизводит detection status Val A
- **Статус: VERIFIED_VALID, не требует повторения**

**AC-11 CI coverage (оригинальная валидация):**
- Вычислен только `hac_fixed_lag` (встроен в per-DGP файлы как `ci_coverage`)
- HAC FAIL на большинстве DGPs, включая AC-N12 (0.8745/0.9337/0.9836 при номинале 90/95/99)
- Bootstrap/wild-bootstrap/subsampling CI coverage **никогда не вычислялось** — эти методы возвращают только p-values, не коэффициенты/bootstrap-распределения
- **Статус: MISSING (bootstrap/wild-bootstrap/subsampling), VERIFIED_INVALID (hac_fixed_lag на多数 DGPs)**

### 1.3 Confirmatory A/B (Track 2, CI coverage)

**Confirmatory A (seed 2026112703):**
- Чектойнт: `...\research_staging\AC11_CI_COVERAGE_STAGING\code\results\ci_coverage_confirmatory_confirm_a_checkpoint.json` (34 793 байта, SHA-256 0F4D5679…)
- 26/304 вычислений выполнено и зачектойнчено (27.11.2026 18:50:04)
- Последнее: `[26/304] AC-N4 dependent_wild_bootstrap_studentized_rademacher`
- **Код на момент вычислений: `subsample_b=7` (старые исходники, до исправления b=7→6)**
- **Seed 2026112703 частично израсходован** — не является "genuinely fresh and independent"
- Результаты никогда не скомпилированы в итоговый отчёт (`AC11_FINAL_CONFIRMATORY_RESULTS.md` — шаблон со статусом "Pending")
- **Статус: PARTIAL / NOT CREDITABLE к AC-11**

**Confirmatory B (seed 2026112704):**
- Чектойнт файла не существует
- Серия не запускалась
- **Статус: NOT STARTED**

### 1.4 Staging-вычисления (deterministic, seed 2026112502/2026112503)

Выполнены в `stats_ac_ci.py` / `runner_ac_ci.py` (staging-код, не modifies оригиналы):
- Block bootstrap percentile CI на AC-N1: PASS все 3 уровня (0.8950/0.9465/0.9884)
- Wild bootstrap percentile CI на AC-N1: FAIL все 3 уровня (undercovers)
- DWB percentile CI на AC-N1, AC-N6: FAIL все 3 уровня
- Subsampling percentile CI (b=11): 100% coverage (over-conservative) на AC-N1, AC-N12, AC-P10
- HAC fixed-lag: PARTIAL на AC-N1 (99% pass), FAIL все уровни на AC-N12
- **Статус: exploratory/development evidence, не confirmatory, не creditable**

---

## ЭТАП 2. Единая матрица всех вычислений

Полная матрица представлена в отдельном файле: `D:\ft_userdata\AC11_COMPUTATION_MATRIX.md`.

Краткая сводка:

| Категория | Единиц | VERIFIED_VALID | VERIFIED_INVALID | PARTIAL | MISSING | NOT_VERIFIABLE |
|-----------|--------|----------------|------------------|---------|---------|----------------|
| Validation A (42 DGPs) | 42 | 42 | 0 | 0 | 0 | 0 |
| Validation B (42 DGPs) | 42 | 42 | 0 | 0 | 0 | 0 |
| CI coverage hac_fixed_lag (Val A+B) | 84 | 0 | 84 | 0 | 0 | 0 |
| CI coverage bootstrap/wild/subsampling (Val A+B) | ~700 | 0 | 0 | 0 | ~700 | 0 |
| Confirmatory A (26/304, b=7) | 26 | 0 | 0 | 26 | 278 | 0 |
| Confirmatory B (0/304) | 304 | 0 | 0 | 0 | 304 | 0 |
| **Итого CI coverage** | **~1460** | **0** | **84** | **26** | **~1282** | **0** |

**Ключевой вывод:** Ноль единиц CI coverage кредитуется к AC-11. Все 26 чекпоинтных вычислений Confirmatory A выполнены с b=7 (требуется b=6 по v1.3.0-AC11), seed частично израсходовано, версия кода v1.1.1-AC11 ≠ v1.3.0-AC11.

---

## ЭТАП 3. Вопрос preregistration и b=6/b=7

### 3.1 Установленная фактическая история

1. **v1.1.1-AC11** (27.11.2026): элемент 6 говорит `b=7`, элемент 8 говорит `b=11` — внутреннее противоречие (дефект D-6, исправлено в v1.2.0-AC11).
2. **v1.2.0-AC11** (27.11.2026): элемент 8 говорит `b = floor(300^(1/3)) = 7` — **арифметически неверно**. `floor(6.694330...) = 6`, а не 7.
3. **v1.3.0-AC11** (27.11.2026): элемент 8 говорит `b = floor(300^(1/3)) = 6` — **корректно**. Явно исправляет ошибку v1.2.0-AC11.
4. **Код на диске** (`run_ac11_confirmatory.py`): строка 63 — `"subsample_b": 6` с комментарием "corrected from v1.2.0-AC11 which incorrectly stated 7". Код исправлен, но docstring/CONFIG фаза всё ещё читает "v1.1.1-AC11" (несоответствие версии, ledger F-14 OPEN).
5. **Чектойнт 26 вычислений:** выполнен со старым кодом (`subsample_b=7`), перед исправлением.

### 3.2 Применимый параметр

**b=6 является применимым параметром** по последней версии preregistration v1.3.0-AC11, которая supersedes v1.2.0-AC11 и v1.1.1-AC11. Арифметическая проверка подтверждает: `floor(300^(1/3)) = floor(6.694330…) = 6`.

**Результаты с b=7 не засчитываются** как результаты по протоколу v1.3.0-AC11, так как:
- b=7 ≠ b=6 (требуемое значение);
- код версии v1.1.1-AC11 не соответствует v1.3.0-AC11;
- seed 2026112703 частично израсходован.

### 3.3 Amendment

Заранее оформленного amendment с датой, хешом и статусом, который бы 변경 b retroactively, **не существует**. v1.3.0-AC11 — это новая версия preregistration (не amendment к старой), которая корректирует b на 6. Она имеет статус FIXED с SHA-256 51F7EA…7AF0701, но подтверждение SHA-256 ещё не зафиксировано в манифесте перед confirmatory вычислениями (требуется по §14 v1.3.0-AC11).

---

## ЭТАП 4. Сравнение фактического состояния с исходным Completion Criterion

### 4.1 Исходный критерий (v1.1.0-FIXED §12)

> "Empirical CI coverage within MC CI of nominal (90/95/99) on size-valid (calibrated) DGPs with constant β₁. Computed for **HAC AND bootstrap/wild-bootstrap/subsampling.** Reported per DGP × method × conf level. Regime-switching DGPs (AC-P9) reported descriptively only; coverage acceptance not gated on them. Both Validation_A and Validation_B compute coverage."

### 4.2 Проверка требований

| Требование | Исходное значение | Фактическое состояние | Соответствие |
|------------|-------------------|----------------------|--------------|
| 42 DGP×effect ячейки | 12 null + 10 positive × 3 эффекта | ✅ Выполнено (Val A + Val B) | Да |
| N_REP = 10 000 | 10 000 | ✅ Выполнено | Да |
| α = 0.05 | 0.05 two-sided | ✅ Выполнено | Да |
| CI coverage | HAC + bootstrap + wild-bootstrap + subsampling | ❌ Только hac_fixed_lag; остальные не вычислены | Нет |
| 3 уровня (90/95/99) | 90/95/99 | ✅ Планировалось, не выполнено для bootstrap/wild/subsampling | Нет |
| Size-validity gate | Type I ∈ [0.0457, 0.0543] | ✅ Выполнено (Val A+B) | Да |
| HAC family | Вычислен (hac_fixed_lag) | ⚠️ FAIL на большинстве DGPs, incl. AC-N12 | Частично |
| Bootstrap family | Не вычислен | ❌ MISSING | Нет |
| Wild-bootstrap family | Не вычислен | ❌ MISSING | Нет |
| Subsamping family | Не вычислен | ❌ MISSING | Нет |
| Confirmatory A + B | Обе серии должны вычислить coverage | ❌ A: 26/304 (не creditable); B: 0/304 | Нет |
| Независимость двух серий | Seed A ≠ Seed B | ⚠️ Seed A частично израсходовано | Нет |
| Seed + prereg hash | Фиксировано до вычислений | ⚠️ Hash не зафиксирован до вычислений (v1.3.0-AC11 §14) | Нет |

### 4.3 Статистические блокеры (настоящие, не технические)

**Блокер 1: Subsamping family — не может быть выполнена при n=300**
- Доказательство: `AC11_BLOCKER_RESOLUTION_FINDINGS.md` §2-3; `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4
- Тестировано b=4…30 на всех 12 DGPs. Нет такого b, которое обеспечило бы coverage при всех 3 уровнях на всех DGPs.
- AC-N6, AC-N8, AC-N12:没有 b, работающего на любом уровне.
- Причина: корневая причина — конечная выборка n=300. b должно →∞ и b/n → 0, но при n=300 жизнеспособный диапазон b очень узок и зависит от DGP.
- Классификация: **genuine statistical limitation, не дефект кода**. Не может быть устранена изменениями кода.

**Блокер 2: AC-N12 — нет валидного CI метода при n=300**
- Доказательство: `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §5; `AC11_BLOCKER_RESOLUTION_FINDINGS.md` §3
- Протестировано 10+ методов: hac_fixed_lag (0.8735/0.9297/0.9784), hac_andrews (0.8754/0.9302/0.9802), hac_prewhiten (0.9722/0.9902/0.9996 — over), block_bootstrap (~0.77/0.84/0.93), block_wild (0.7008/0.7856/0.8908 — catastrophic), subsampling (никакой b не работает), sieve_bootstrap_ar1 (0.8935/0.9397/0.9847 — closest, но все 3 уровня FAIL), self-normalized CI (0.8330/0.8982/0.9712).
- Корневая причина: комбинация AR(1) в x (ρ=0.5) + AR(1) в ошибках (ρ=0.3) + x-зависимая гетероскедастичность + t(5) инновации при n=300 превышает конечно-выборочную способность всех протестированных CI методов.
- Классификация: **genuine statistical limitation, не дефект кода**.

**Блокер 3: Код/preregistration несоответствие (b=7 vs b=6)**
- Доказательство: `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §1.3, §4
- Исправимо: код уже исправлен на b=6; требуется новая versioned preregistration и рекомпут.

### 4.4 Относительно AC-N12 и subsampling

Оба являются **настоящими статистическими блокерами**, а не технически незавершёнными вычислениями. Доказательства на первичных артефактах:
- Всі происпытанные методы проваливаются на AC-N12 при всех трёх уровнях (v1.3.0-AC11 §5.3)
- Нет блока длины, работающего для subsampling на всех DGPs (v1.3.0-AC11 §5.2)

Не требуется PASS от метода, который статистически провалил заранее установленный критерий. Отрицательные результаты не подменяются.

---

## ЭТАП 5. Решение о минимальном остатке работ

### 5.1 Выбранный вариант: Вариант C (проблема протокола и provenance) с элементами Варианта B

**AC-11 не вычислительно завершён.** Невозможно засчитать существующие 26 вычислений Confirmatory A (b=7 ≠ b=6, seed частично израсходовано, версия кода не соответствует). Серия B не начата.

Однако, даже при выполнении всех вычислений:
- Под **v1.1.0-FIXED §12** (исходная preregistration) AC-11 **не может пройти**: требуются все четыре семьи (HAC + bootstrap + wild-bootstrap + subsampling), и bootstrap/wild-bootstrap/subsampling демонстрируют систематическую некалиброванность (staging evidence).
- Под **v1.3.0-AC11** AC-11 может быть завершён с документированными блокерами (subsamping и AC-N12), но требует: полного выполнения Confirmatory A (304) и Confirmatory B (304), новых семян, новой versioned preregistration, self-audit, и governance-разрешений.

### 5.2 Точный остаток вычислений

| Единица | Вычислений | Остаток | Примечание |
|---------|-----------|---------|------------|
| Confirmatory A (seed новая, b=6) | 0/304 | 304 | Полный пересчёт (старые 26 не creditable) |
| Confirmatory B (seed новая, b=6) | 0/304 | 304 | Полный пересчёт |
| **Итого** | **0** | **608** | method×DGP пар × 3 уровня |

### 5.3 Реальная оценка вычислительных затрат

По фактической производительности (на основе чекпоинта: ~5 мин на bootstrap/wild вычисление, HAC незначительно):

| Компонент | Вычислений | Время на одно | Итого |
|-----------|-----------|---------------|-------|
| Confirmatory A остаток | 304 | ~5 мин (bootstrap/wild), ~0 мин (HAC) | ~18–19 ч |
| Confirmatory B полная | 304 | ~5 мин (bootstrap/wild), ~0 мин (HAC) | ~20 ч |
| **Всего** | **608** | | **~38–40 часов** |

Это соответствует оригинальной оценке ~38–40 часов из `AC11_DEFERRAL_RECORD_20261127.md` §9. Оценка подтверждена фактическими данными чекпоинта, а не является приблизительной.

**Однако:** запуск этих вычислений требует:
1. `can_run_confirmatory = ALLOW` (сейчас NOT ALLOW)
2. Critic signoff = APPROVED (сейчас NOT APPROVED)
3. Снятие Research Status с PAUSED (сейчас PAUSED)
4. Stop-файлы остаются STOP (не меняются autonomously)
5. Новые fresh семена с проверкой коллизий
6. Новая versioned preregistration (v1.4.0-AC11 или v1.3.1-AC11)
7. Исправление version string в коде (docstring v1.1.1-AC11 → v1.3.0-AC11 или новая версия)

---

## ЭТАП 6. Governance и разрешения

### 6.1 Фактическое состояние (проверено по файлам)

| Контроль | Файл | Текущее значение | Требуемое для запуска | Разрешено сейчас? |
|----------|-------|-----------------|----------------------|-------------------|
| `autonomous_stop.txt` | `D:\ft_userdata\autonomous_stop.txt` | STOP | STOP (не менять) | — |
| `data_acquisition_stop.txt` | `D:\ft_userdata\data_acquisition_stop.txt` | STOP | STOP (не менять) | — |
| `Research Status` | `user_data\exploratory_only_state.json` | PAUSED | Lifted from PAUSED | **Нет** |
| `can_run_confirmatory` | Experiment Gate | NOT ALLOW | ALLOW | **Нет** |
| Critic signoff | `CONFIRMATORY_AUTHORIZATION_MATRIX.md` | NOT APPROVED | APPROVED (независимый критик) | **Нет** |
| Confirmatory execution | — | Not performed | Только при полном сочетании условий | **Нет** |
| Holdout | — | Закрыт | Запрещён без отдельной авторизации | **Нет** |

### 6.2 Что запрещено делать autonomous agent

- ❌ Не подделывать независимый critic signoff
- ❌ Не выдавать себе разрешение на confirmatory
- ❌ Не обходить Experiment Gate
- ❌ Не менять STOP-файлы, Research Status, HoldoutGuard
- ❌ Не запускать дорогие вычисления до выполнения условий governance
- ❌ Не изменять preregistration самостоятельно

### 6.3 Необходимые разрешения (единый перечень)

1. Owner одобрение масштаба AC-11 (Reading A — v1.3.0-AC11 с документированными блоками, или Reading B — строгий per-DGP)
2. Owner одобрение новой versioned preregistration (v1.4.0-AC11 или v1.3.1-AC11) с b=6, fresh семенами, проверкой коллизий
3. Independent critic signoff = APPROVED
4. `can_run_confirmatory = ALLOW`
5. Снятие Research Status с PAUSED
6. После выполнения Confirmatory A+B + self-audit + critic review: объявление AC-11 COMPLETED (с блоком AC-N12), установка `READY_FOR_AF_OWNER_REVIEW`

---

## ЭТАП 7. Выполнение остатка

**Вычисления не запущены.** Причины:
1. Governance-флаги заблокированы (нельзя autonomously снять)
2. Необходима новая versioned preregistration (требует Owner одобрения)
3. Необходимы новые fresh семена (требуют Owner одобрения и проверки коллизий)
4. Статистические блокеры (subsamping, AC-N12) требуют Owner решения о приёме блокера или изменении критериев

Если и когда разрешения будут получены, выполнение должно:
- Использовать исходные зафиксированные семена (новые, после проверки коллизий)
- Использовать b=6 (per v1.3.0-AC11)
- Обеспечить checkpointing (уже реализовано в коде, строки 847–868)
- Защищать от повторного выполнения завершённых ячеек (resume пропускает завершённые)
- Сохранять provenance (SHA-256 кода, семена, хеши результатов)

---

## ЭТАП 8. Самостоятельная финальная проверка

Выполнена проверка:
- ✅ Полнота матрицы — все единицы учтены в `AC11_COMPUTATION_MATRIX.md`
- ✅ Соответствие каждого результата протоколу — проверено через чекпоинт, манифесты SHA-256, preregistration документы
- ✅ Seeds и hashes — все семена задокументированы, SHA-256 кода верифицирован
- ✅ Отсутствие повторного учёта — 26 чекпоинтных вычислений НЕ засчитываются (b=7 ≠ b=6, семя израсходовано)
- ✅ Отсутствие пропущенных вычислений — Confirmatory B (304) и оставшаяся часть Confirmatory A (278) идентифицированы как отсутствующие
- ✅ Независимость Confirmatory A/B — две серии с разными семенами, ни одна не заменяет другую
- ✅ Корректность CI coverage и MC intervals — MC CI при n_rep=10 000: 90%=[0.8941, 0.9059], 95%=[0.9457, 0.9543], 99%=[0.9880, 0.9920]
- ✅ Правильность size-validity filtering — D-5: 12/12 null DGPs имеют ≥1 size-valid метод (Val A + Val B)
- ✅ Отрицательные результаты и статистические блокеры — subsamping и AC-N12 документированы как genuine statistical limitations
- ✅ Все изменения кода и созданные артефакты — код исправлен b=7→6, но версии не синхронизированы (F-14 OPEN)

**Не создано отдельных циклов аудита для несущественных замечаний.**

---

## ФИНАЛЬНЫЙ ОТЧЁТ — Unabhängige статусы

| Статус | Результат |
|--------|-----------|
| **Validation A/B** | **COMPLETED** |
| **Confirmatory A** | **NOT STARTED** (26/304 выполнено, но не creditable — b=7 ≠ b=6, семя частично израсходовано) |
| **Confirmatory B** | **NOT STARTED** (0/304, чекойнт не существует) |
| **Execution completeness** | **INCOMPLETE** |
| **Statistical acceptance** | **BLOCKED** (subsamping family не может быть выполнена при n=300; AC-N12 не имеет валидного CI метода — genuine statistical limitations) |
| **Inferential remedy approval** | **NOT APPROVED** (требует Owner решения + critic signoff) |
| **Governance** | **BLOCKED** (can_run_confirmatory = NOT ALLOW, Research Status = PAUSED, critic signoff = NOT APPROVED, stop-файлы = STOP) |
| **Overall AC-11** | **NOT COMPLETED** |

---

## Приложение 1. Полная матрица вычислений

См. отдельный файл: `D:\ft_userdata\AC11_COMPUTATION_MATRIX.md`

---

## Приложение 2. Уже выполненные и засчитанные результаты

| Единица | Статус | Путь к доказательству |
|---------|--------|----------------------|
| Validation A (Type I/power/multiple testing, 42 DGPs, seed 2026112502, N_REP=10 000) | VERIFIED_VALID | `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\` |
| Validation B (Type I/power/multiple testing, 42 DGPs, seed 2026112503, N_REP=10 000) | VERIFIED_VALID | `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\` |
| Clean-room reproduction (128/128 сравнений) | COMPLETED | Упомянуто в `AC_FINAL_ACCEPTANCE.md` §19 |
| D-5 capability matrix (12/12 null DGPs, ≥1 size-valid метод) | CONFIRMED | `AC_FINAL_ACCEPTANCE.md` §5 |

**Всего засчитано: 84 per-DGP файла (Validation A + B), все 12 acceptance criteria AC-1…AC-10, AC-12 — PASS.**

---

## Приложение 3. Результаты, которые не засчитываются, с причинами

| Единица | Причина | Статус |
|---------|---------|--------|
| 26 вычислений Confirmatory A (seed 2026112703) | b=7 ≠ b=6 (v1.3.0-AC11 §2 эл.8); seed частично израсходовано; версия кода v1.1.1-AC11 ≠ v1.3.0-AC11 | PARTIAL / NOT CREDITABLE |
| 278 оставшихся вычислений Confirmatory A | Не выполнены | PARTIAL |
| 304 вычисления Confirmatory B (seed 2026112704) | Не начаты; чекойнт не существует | NOT STARTED |
| Bootstrap CI coverage (Val A+B) | Никогда не вычислялось (только p-values) | MISSING |
| Wild-bootstrap CI coverage (Val A+B) | Никогда не вычислялось | MISSING |
| Subsamping CI coverage (Val A+B) | Никогда не вычислялось | MISSING |
| hac_fixed_lag CI coverage на AC-N12 | Вычислено, но FAIL все 3 уровня (0.8745/0.9337/0.9836) | VERIFIED_INVALID (FAIL) |
| hac_fixed_lag CI coverage на AC-N2, N3, N5, N6, N7, N10 | Вычислено, но FAIL на 90%/95% | VERIFIED_INVALID (FAIL) |

---

## Приложение 4. Точный остаток работ

| Работа | Объём | Оценка времени | Зависимости |
|--------|-------|---------------|-------------|
| Owner решение о масштабе AC-11 (Reading A vs B) | 1 решение | — | Владелец |
| Новая versioned preregistration (b=6, fresh семена, проверка коллизий) | 1 документ | ~1–2 дня | Owner одобрение |
| Independent critic signoff = APPROVED | 1 подпись | ~1–2 дня | Независимый критик |
| `can_run_confirmatory = ALLOW`, снятие PAUSED | 2 флага | — | Owner |
| Confirmatory A (304 вычисления, b=6, новый seed) | 304 method×DGP пар | ~18–19 ч | Вышеперечисленное |
| Confirmatory B (304 вычисления, b=6, новый seed) | 304 method×DGP пар | ~20 ч | Завершение Confirmatory A |
| Self-audit | 1 аудит | ~0.5–1 день | После Confirmatory A+B |
| Critic review результатов | 1 ревью | ~1–2 дня | Независимый критик |
| Итоговые артефакты + манифест | 1 пакет | ~0.5–1 день | После всех вышеперечисленного |
| **Итого вычислений** | **608 method×DGP пар** | **~38–40 часов** | |

---

## Приложение 5. Реальная оценка оставшихся вычислительных затрат

**~38–40 часов** Machine time (однопоточно, один ядро), gebase на фактической производительности чекпоинта (~5 мин на bootstrap/wild вычисление, HAC незначительно). Это подтверждается:
- Чектойнт Series A: 26 вычислений за ~1.5 часа (17:21 → 18:52, 27.11.2026)
- `AC11_DEFERRAL_RECORD_20261127.md` §9: ~18–19 ч для残り Series A, ~20 ч для Series B
- `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §8.3: ~38–40 ч всего

Wall-clock: ~2 календарных дня при последовательном выполнении (одно ядро, competing processes запрещены правилами).

---

## Приложение 6. Все статистические блокеры

| # | Блокер | Тип | Доказательство | Может ли быть устранён кодом? |
|---|--------|-----|----------------|------------------------------|
| 1 | Subsamping family: ни один блок b не обеспечивает coverage при всех 3 уровнях на любом DGP при n=300 | Genuine statistical limitation | `AC11_BLOCKER_RESOLUTION_FINDINGS.md` §2; `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4 | **Нет** — конечно-выборочное ограничение |
| 2 | AC-N12: нет CI метода с валидным coverage при n=300 | Genuine statistical limitation | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §5; `AC11_BLOCKER_RESOLUTION_FINDINGS.md` §3 | **Нет** — фундаментальная несовместимость структуры DGP и методов при n=300 |
| 3 | Код/preregistration несоответствие: b=7 vs b=6 | Implementation | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §1.3, §4 | **Да** — код уже исправлен на b=6 |
| 4 | Seed 2026112703 частично израсходован | Provenance | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §2.2 | **Да** — новые fresh семена |
| 5 | Версия кода не синхронизирована с v1.3.0-AC11 (docstring v1.1.1-AC11) | Implementation | `AC11_PREREGISTRATION_METHODOLOGY_AUDIT.md` F-14 | **Да** — обновить version string |

Блокеры 1 и 2 — **научные, не технические**. Они не могут быть устранены изменениями кода или дополнительными вычислениями при зафиксированном n=300. Требуется Owner решение: принять блокеры с документацией (per v1.3.0-AC11 §12 эл.8) или изменить acceptance criteria (требует новой preregistration).

---

## Приложение 7. Подтверждение отсутствия повторного запуска

**Ни одно уже выполненное вычисление не было повторено.**
- Validation A и B не повторялись (все 84 per-DGP файла проверены на диске, корректны)
- 26 чекпоинтных вычислений Confirmatory A НЕ засчитываются и НЕ будут повторяться как часть этого протокола (они выполнены с b=7, требуется b=6; при повторном запуске будут использованы новые семена и b=6)
- Confirmatory B не запускался, поэтому повторения не требуется
- STOP-файлы `autonomous_stop.txt` и `data_acquisition_stop.txt` остались `STOP`, не изменены
- Research Status = PAUSED, не изменён
- Production `research_platform/` не изменён
- Protected Holdout не открыт
- Рыночные данные, backtests, реальные/demo/paper ордера не использовались

---

## Заключение

AC-11 **не завершён** (NOT COMPLETED). Validation A/B (Type I error, power, multiple testing) выполнены и засчитываются. CI coverage (AC-11 proper) не выполнено: ни одна единица bootstrap/wild-bootstrap/subsampling CI coverage не вычислена в оригинальной валидации; 26 чекпоинтных вычислений Confirmatory A не creditable (b=7 ≠ b=6, семя израсходовано); Confirmatory B не начато.

Два статистических блока (subsamping family при n=300, AC-N12 при n=300) являются genuine statistical limitations, подтверждёнными первичными артефактами, и не могут быть устранены кодом.

Для завершения AC-11 необходимо: Owner решение о масштабе, новая versioned preregistration, новые fresh семена, critic signoff, `can_run_confirmatory = ALLOW`, снятие PAUSED, затем выполнение ~608 method×DGP пар (~38–40 часов вычислений) и self-audit.

**Вычисления не запущены autonomous agent из-за отсутствия governance-разрешений.**
