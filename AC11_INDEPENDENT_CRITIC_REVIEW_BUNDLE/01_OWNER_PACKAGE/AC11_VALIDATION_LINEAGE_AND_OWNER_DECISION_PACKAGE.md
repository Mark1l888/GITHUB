# AC-11 — Validation Lineage Reconciliation and Owner Decision Package

**Проект:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Задача:** AC-11 — заключительный reconciliation-аудит после `AC11_TECHNICAL_CLOSURE_AUDIT.md`  
**Дата:** 30.11.2026  
**Исполнитель:** autonomous agent (OpenCode Research)  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; `autonomous_stop.txt` = STOP; holdout не открыт; confirmatory не запускался; production не изменён  
**Статус документа:** ФИНАЛЬНЫЙ (для принятия решения владельцем)  
**Целевой артефакт:** `D:\ft_userdata\research_knowledge\14_SOURCE_REPORTS\AC11_VALIDATION_LINEAGE_AND_OWNER_DECISION_PACKAGE.md`

---

## 0. Исполнительное резюме

AC-11 (CI coverage per preregistration §12) **не может быть закрыт** и не может быть переведён в `READY_FOR_AF_OWNER_REVIEW`.

Установлено происхождение обоих наборов утверждений:

| Утверждение | Реальность (по первичным артефактам) |
|-------------|--------------------------------------|
| "CI coverage §12 в оригинальной валидации выполнен только для hac_fixed_lag" | **ПОДТВЕРЖДЕНО.** В Validation A и Validation B секция `ci_coverage` содержит только `hac_fixed_lag` (90/95/99) на всех 42 ячейках. Bootstrap / wild-bootstrap / subsampling CI coverage — **NOT TESTED** (0/42 ячеек). |
| "Существует набор из 825 строк, 275 ячеек, методов bootstrap/wild-bootstrap/subsampling" | **ПОДТВЕРЖДЕНО, но это отдельный диагностический запуск Вариант А**, а не часть оригинальной валидации A/B. Код v1.4.1-rc4, `base_seed=5449285038804078282`, `execution_mode=diagnostic`, `variant=A`, 275 ячеек × 3 уровня = 825 строк, завершён 2026-11-30T13:23:51Z. |
| Противоречие между аудитами | **Нет прямого противоречия.** Предыдущий отчёт анализировал диагностический запуск Вариант А (и явно пометил его "diagnostic screening observations, not validation"). Новый аудит констатирует, что в оригинальной валидации bootstrap/wild-bootstrap/subsampling не вычислялись. Оба утверждения верны для разных �нов. |

subsample_b:
- **b=7 был арифметической ошибкой** (комментарий "floor(300^(1/3))=7", а floor = 6). Использовался в parcial/stale запуске Series A (seed 2026112703, 26/304 вычислений, код v1.1.1-AC11/staging, без comp_seed).
- **b=6 — исправленное, каноническое значение** (floor(300^(1/3)) = 6). Использовано в диагностике Вариант А (275/275 ячеек) и зафиксировано в текущем коде `run_ac11_confirmatory.py` v1.4.1-rc4 (стр. 141).

Governance: все precondition для confirmatory **NOT DONE** (Research Status = PAUSED, `can_run_confirmatory` = NOT ALLOW, critic signoff = NOT APPROVED/PENDING, стоп-файлы = STOP, holdout закрыт).

**AF заблокирован.** `READY_FOR_AF_OWNER_REVIEW` = NOT SET. Требуется решение владельца (Reading A vs Reading B, новая versioned preregistration, fresh семена, critic signoff, снятие PAUSED, `can_run_confirmatory = ALLOW`).

Никакие запрещённые действия (новые MC, перезапуск валидаций, новые семена, изменение governance, доступ к holdout) не выполнялись. Документ содержит только чтение, анализ и документирование.

---

## 1. Восстановленная история AC-11 (артефакты, run ID, версии, семена, статус)

Для каждого артефакта зафиксирован путь, дата, experiment/run ID, версия кода, конфигурация, seed (где записан), статус (confirmatory / diagnostic / development / stale / неизвестен) и связь с preregistration. Статус присвоен по **содержимому и истории**, а не по имени файла.

### 1.1 Таблица артефактов

| # | Артефакт / Run ID | Путь | Дата создания | Experiment class | Preregistration | Code version | Конфигурация (ключевая) | Seed / происхождение | Статус | Связь с preregistration |
|---|-------------------|------|---------------|------------------|-----------------|--------------|-------------------------|----------------------|--------|-------------------------|
| 1 | Preregistration base (авторитетный) | `research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\GOVERNANCE\decisions\AC_PREREGISTRATION_FINAL.md` (и копии в GITHUB/, REVIEW_HANDOFF/) | 2026-11-25 | Документ (протокол) | **v1.1.0-FIXED** (FIXED, SHA-256 записан) | dgp_ac.py / stats_ac.py / runner_ac.py (manifest SHA) | n=300, n_rep=10 000, α=0.05, 17 методов, §12 CI coverage (HAC AND bootstrap/wild-bootstrap/subsampling), оба validation | — | Базовый, заморожен, не модифицируется |
| 2 | Preregistration AC-11 confirmatory | `AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` (и GITHUB/) | 2026-11-29 | Документ (протокол) | **v1.4.0-AC11** (FROZEN, дополняет v1.1.0-FIXED, supersedes v1.3.0-AC11) | RC2 (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed`) | 12 CI методов (studentized), b=6 (subsampling), block_len=11, n_bootstrap=2000, confirm_A=555774268, confirm_B=2026112704, Reading B | — | FROZEN перед confirmatory; SHA-256 записан |
| 3 | Original Validation A | `research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_A\` (42 per-DGP файлы + manifest.json) | 2026-11-25 | **Confirmatory (оригинальная валидация)** | **v1.1.0-FIXED** | v1.1.0-FIXED код (dgp_ac.py, stats_ac.py, runner_ac.py) | n=300, n_rep=10 000, α=0.05, 17 методов (тесты), CI coverage **только hac_fixed_lag** | **2026112502** (primary, v1.1.0-FIXED §2 эл.9) | **VERIFIED COMPLETE** — Type I error, power, multiple testing; §12 частично (только hac_fixed_lag) |
| 4 | Original Validation B | `research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\results\validation_B\` (42 per-DGP файлы + manifest.json) | 2026-11-26 | **Confirmatory (подтверждение)** | **v1.1.0-FIXED** | v1.1.0-FIXED код | Как Validation A | **2026112503** (confirmation, v1.1.0-FIXED §2 эл.9) | **VERIFIED COMPLETE** — reproduces Validation A detection status |
| 5 | Variant A diagnostic CI coverage (825 строк / 275 ячеек) | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\results\confirmatory\confirm_A\ci_coverage_confirm_A_resume_checkpoint.json` + final JSON `...\ac11_20261129T230625Z_55ad658e\ci_coverage_confirmatory_confirm_A.json` + `ci_diagnostic_confirm_a_current.json` | 2026-11-30 (завершён 13:23:51Z) | **Diagnostic (Variant A, execution_mode=diagnostic)** | v1.4.0-AC11 указан в конфиге, но запуск в режиме diagnostic по протоколу v1.4.1-RC4-DRAFT | **v1.4.1-rc4** | n=300, n_rep=10 000, n_bootstrap=2 000, block_len=11, **subsample_b=6**, уровни 90/95/99, 19 DGPs (N1–N11 neg, P1–P8 pos), execution_mode=diagnostic | **base_seed=5449285038804078282** (поле base_seed чекпоинта; подтвержденоderive_dgp_seed(...,1)=165285741 = dgp_seed AC-N1). В конфиге также dev_seed=2026112701 и seeds.confirm_A=555774268 — не использовались для генерации данных этого запуска (см. §1.2) | **DIAGNOSTIC** —スクрининг, не validation, не claim-bearing, не часть §12 | Направлен на будущий confirmatory (Variant B), но сам по себе не валидирует §12 |
| 6 | Series A частичный / stale (ранее consumed) | `research_staging\AC11_CI_COVERAGE_STAGING\code\results\ci_coverage_confirmatory_confirm_a_checkpoint.json` (SHA 0F4D5679...) | 2026-11-27 (до остановки) | Confirmatory (частичный, прерван) | v1.1.1-AC11 (FROZEN, superseded) | v1.1.1-AC11 / staging код | n=300, n_rep=10 000, **subsample_b=7 (арифм. ошибка)**, без comp_seed, 26/304 вычислений | **2026112703** — CONSUMED (26/304 выполнено, checkpointed), переиспользование запрещено | **STALE** — не пригодно к повторному использованию (b=7, нет comp_seed, устаревшая preregistration, семя consumed) | Не соответствует v1.4.0-AC11; не может быть частью confirmatory |

### 1.2 Пояснения к происхождению семян (seed provenance)

- **Validation A/B:** семена 2026112501 (development), 2026112502 (Validation A), 2026112503 (Validation B) зафиксированы в `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED §2 элемент 9 и в `manifest.json` обеих валидаций. Возможно коллизий с Phase AB/AC семенами (1001, 20261122, 20261123, 2026112301, 2026112310, 2026112320, 20261124).
- **Вариант А диагностика:** поле `base_seed` чекпоинта = `5449285038804078282`. Проверено: `derive_dgp_seed(5449285038804078282, tag=1) = 165285741`, что точно совпадает с `dgp_seeds["0.0"]` для AC-N1 в чекпоинте. Поэтому генерация данных велась от `base_seed=5449285038804078282`. Внутри того же конфига записаны также `dev_seed=2026112701` и `seeds.confirm_A=555774268` — они **не совпадают** с фактически использованным base_seed (derive_dgp_seed(2026112701,1)=170648309 ≠ 165285741). Это внутренняя неконсистентность конфигурации чекпоинта (конфиг кастомизирован из шаблона confirmatory, но фактический запуск — diagnostic с иным base_seed). Явно подтверждается: 555774268 и 2026112704 для этого запуска **не использовались**.
- **Series A частичный:** seed `2026112703`, 26/304 вычислений, checkpoint содержит `"seed": 2026112703` и `dgp_seed` 172648315 (AC-N1) / 172648316 (AC-N2). Семя CONSUMED; переиспользование запрещено (v1.4.0-AC11 §11, §12; AC11_SEED_HISTORY.md §3).
- **Confirmatory семена (зарезервированы, не использованы):** `555774268` (Series A, fresh, OS crypto `secrets`), `2026112704` (Series B, reserved, unused). Запрещено использовать в ходе этого аудита (ограничение §8 задания).

### 1.3 Версии кода — замечание о неконсистентности

В разных governance-артефактах canonical версия кода обозначена по-разному:
- Owner Decision Log D1: canonical = `RC2` (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed`).
- Owner Decision Memo (v1.4.1-RC1): canonical = `RC1`, RC2 заморожен как исторический артефакт.
- Выполненный Вариант А диагностика и текущий раннер, прочитанный в ходе аудита: `v1.4.1-rc4` (`research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\run_ac11_confirmatory.py`).

Это документационное несоответствие версий (не дефект самих результатов), подлежит устранению при оформлении новой versioned preregistration. В данном отчёте версии указываются по фактическим файлам (через `code_version` в чекпоинтах и заголовки исходников).

---

## 2. Разрешение противоречия между двумя аудитами

### 2.1 Что именно представляют собой 825 строк и 275 ячеек?

Это **Вариант А — диагностический запуск CI coverage (Series `confirm_A` директории, но режим `execution_mode=diagnostic`)**, код v1.4.1-rc4:

- 275 ячеек = DGP × метод × β₁ (DGP × метод × confidence-level развернуто в строки).
- 825 строк = 275 ячеек × 3 уровня доверия (90/95/99).
- DGPs: 19 шт. — AC-N1…N11 (отрицательные, β₁=0) и AC-P1…P8 (положительные, β₁∈{0.1,0.2,0.4}). **Исключены**: AC-N12, AC-P9, AC-P10.
- Методы: 12 CI-методов ( studentized ): 3 HAC (hac_fixed_lag, hac_andrews, hac_prewhiten) + 9 bootstrap/wild-bootstrap/subsampling (block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher/mammen, dependent_wild_bootstrap_studentized_rademacher/mammen, block_wild_bootstrap_studentized_rademacher/mammen, subsampling_studentized). Применяются **только для size-valid пар DGP×метод** (матрица DGP_SIZE_VALID_CI, Reading B), поэтому не все 12 методов на всех 19 DGPs.
- Подтверждено первичными артефактами: чекпоинт (`completed_count=275`, `execution_mode=diagnostic`, `variant=A`, `subsample_b=6`), финальный JSON, `AC11_AUDIT_CELL_RESULTS.csv` (825 строк), `AC11_CELL_SUMMARY.csv` (275 ячеек), независимый пересчёт в `AC11_DIAGNOSTIC_RESULTS_INTERPRETATION_AUDIT.md` §2 (все контрольные цифры совпали: 379 in-band / 446 OOB, 193/275 ячеек с ≥1 OOB, 99%-уровень OOB 178/275=64.7%, худшее coverage 0.7388 AC-N6 block_wild_mammen 90%, max 1.0000 hac_prewhiten).

### 2.2 Это отдельный diagnostic run, часть AC-11 или результат другого эксперимента?

**Отдельный диагностический запуск Вариант А.** Он:
- не входит в оригинальную Validation A/B (разные семена, другой код v1.4.1-rc4 vs v1.1.0-FIXED, другой execution_mode);
- не является confirmatory Series A (подтверждается base_seed 5449285038804078282 ≠ 2026112703/555774268);
- не является частью §12 валидации (не выполняется в рамках Validation A и Validation B как требует §12 элемент 12);
- имеет статус **diagnostic screening** (прямая цитата отчёта: "These are diagnostic screening observations, not validation", "No equivalence margin... no GO decision is supported or claimed").

### 2.3 Какие методы действительно вычислялись в этом запуске?

В чекпоинте Вариант А зафиксированы задачи по всем 12 CI-методам в рамках size-valid матрицы (подтверждено списком `completed_tasks` и секцией `ci_methods` конфига): block_bootstrap_studentized, stationary_bootstrap_studentized, wild_bootstrap_studentized_rademacher/mammen, dependent_wild_bootstrap_studentized_rademacher/mammen, block_wild_bootstrap_studentized_rademacher/mammen, subsampling_studentized, hac_fixed_lag, hac_andrews, hac_prewhiten. То есть **bootstrap, wild-bootstrap и subsampling CI coverage действительно вычислялись в этом диагностическом запуске** (в studentized форме), но это не удовлетворяет §12 (см. §2.4).

### 2.4 Использовался ли там subsample_b=7 или уже исправленное subsample_b=6?

**Использовался `subsample_b=6` (исправленное).** Поле `"subsample_b": 6` в конфиге чекпоинта Вариант А. b=7 использовался только в **парциальном/stale запуске Series A** (seed 2026112703, 26/304, код v1.1.1-AC11/staging, комментарий "b=floor(300^(1/3))=7" — арифметически неверно). Это разделение фиксировано в таблице §1.1.

### 2.5 Какие результаты получены до исправления и какие после?

| Запуск | subsample_b | Статус | Результаты (CI coverage) |
|--------|-------------|--------|--------------------------|
| Series A частичный (до исправления) | **b=7** (ошибка) | STALE, 26/304, не завершён | Не пригодны к использованию (consumed seed, нет comp_seed, устаревшая preregistration). Числовые значения не являются confirmatory доказательством. |
| Вариант А диагностика (после исправления) | **b=6** (исправлено) | DIAGNOSTIC, 275/275 завершено | 45.9% строк in-band, 54.1% OOB; сильные систематические отклонения (subsampling 100% over, block_wild severe under на AC-N5/N6/P5, hac_prewhiten over, hac_fixed_lag under). **Диагностические наблюдения, не валидация.** |

Исторические результаты с b=7 (Series A部分) **нельзя считать воспроизведёнными** и не могут быть пересчитаны (запрещено novas MC, §8).

### 2.6 Можно ли использовать эти результаты для оценки требований §12?

**Нет.** Причины:
1. §12 требует, чтобы CI coverage вычислялся **в обеих валидациях (Validation_A и Validation_B)** для HAC **AND** bootstrap/wild-bootstrap/subsampling. Вариант А — не Validation A и не Validation B.
2. Вариант А — `execution_mode=diagnostic`, явно не claim-bearing, без equivalence margin, без family-level PASS.
3. Используется иной seed (5449285038804078282) и иная версия кода (v1.4.1-rc4), отличные от оригинальной валидации.
4. Исключены AC-N12, AC-P9, AC-P10 (не все DGPs §12).
5. Результаты с b=7 (Series A部分) stale и невоспроизводимы.

### 2.7 Почему предыдущий отчёт называл результаты диагностическими, а новый аудит утверждает, что в оригинальной валидации bootstrap/wild-bootstrap/subsampling не вычислялись?

**Это не противоречие, а разные субъекты утверждения:**
- Предыдущий диагностический отчёт (`AC11_DIAGNOSTIC_RESULTS_INTERPRETATION_AUDIT.md`) анализировал **Вариант А** (825 строк/275 ячеек) и яратно пометил их диагностическими ("diagnostic screening observations, not validation").
- Новый технический аудит констатировал, что в **оригинальной Validation A/B** CI coverage считался **только для hac_fixed_lag** (подтверждено чтением `dgp_AC-N1.json` обеих валидаций: секция `ci_coverage` содержит только `hac_fixed_lag`; все остальные 16 методов имеют только тестовые показатели rejects/rate/size_valid, без `ci_coverage`).

Таким образом, оба аудита верны: в оригинальной валидации bootstrap/wild-bootstrap/subsampling **не вычислялись**; в отдельном диагностическом запуске Вариант А они **вычислялись**, но диагностический статус не позволяет использовать их для закрытия §12.

### 2.8 Таблица соответствия (по требованию задания)

| Artifact / Run ID | Experiment class | Preregistration version | Code version | Methods | DGPs | Parameters | Seed provenance | Valid use | Limitations |
|-------------------|------------------|-------------------------|--------------|---------|------|------------|-----------------|-----------|-------------|
| Original Validation A | Confirmatory (оригинальная валидация) | v1.1.0-FIXED | v1.1.0-FIXED (dgp_ac/stats_ac/runner_ac) | 17 методов (тесты); CI coverage **только hac_fixed_lag** | 42 DGP×effect (12 neg β₁=0 + 10 pos × 3 эффекта) | n=300, n_rep=10 000, α=0.05, n_bootstrap=2000, block_len=11 | 2026112502 (primary, prereg §2 эл.9) | Type I error, power, multiple testing; §12 частично (hac_fixed_lag) | CI coverage только hac_fixed_lag; bootstrap/wild/bootstrap/subsampling NOT TESTED; hac_fixed_lag FAIL на большинстве DGPs |
| Original Validation B | Confirmatory (подтверждение) | v1.1.0-FIXED | v1.1.0-FIXED | Как Validation A | 42 DGP×effect | Как Validation A | 2026112503 (confirmation, prereg §2 эл.9) | Reproduces Validation A detection status (AC-10) | То же ограничение §12 |
| Variant A diagnostic (825 строк / 275 ячеек) | **Diagnostic** (не validation, не §12) | v1.4.0-AC11 указан в конфиге, но запуск под протоколом v1.4.1-RC4-DRAFT, режим diagnostic | **v1.4.1-rc4** | 12 studentized CI-методов (HAC + bootstrap/wild/bootstrap/subsampling), по size-valid матрице | 19 DGPs (N1–N11, P1–P8); исключены N12, P9, P10 | n=300, n_rep=10 000, n_bootstrap=2000, block_len=11, **subsample_b=6**, уровни 90/95/99, execution_mode=diagnostic | base_seed=5449285038804078282 (подтверждено через derive_dgp_seed); 555774268/2026112704 не использовались | Диагностическоеスクрининг будущего Variant B | Не валидация, не claim-bearing, не часть §12, не все DGPs, иной seed/код |
| Series A частичный / stale (26/304) | Confirmatory (частичный, прерван) | v1.1.1-AC11 (superseded) | v1.1.1-AC11 / staging | studentized bootstrap/wild/subsampling (+HAC) | Подмножество (26 вычислений, последнее AC-N4 dependent_wild_rademacher) | n=300, n_rep=10 000, **subsample_b=7 (ошибка)**, без comp_seed | 2026112703 — CONSUMED, переиспользование запрещено | **Непригоден** (stale historical evidence) | b=7 ошибка, consumed seed, нет comp_seed, устаревшая preregistration, 26/304 не завершено |

Если происхождение какого-либо результата установить невозможно — помечено UNRESOLVED_PROVENANCE. В данном отчёте все ключевые происхождения установлены (см. §1.2); нерешенных по происхождению критических артефактов нет.

---

## 3. Проверка Influence исправления subsample_b (b=7 → b=6)

### 3.1 Где именно использовалось значение 7

- Код `run_ac11_confirmatory.py` в директории `research_staging\AC11_CI_COVERAGE_STAGING\code\` (версия, помеченная v1.1.1-AC11): строка с `"subsample_b": 7` и комментарием `b=floor(300^(1/3))=7` — **арифметически неверно** (floor(300^(1/3)) = 6, а не 7). Та же ошибка в `stats_ac_ci.py` строки с комментарием "Block length b = floor(n^(1/3)) = 7 for n=300" и в preregistration v1.2.0-AC11 (b=7).
- Метод носил имя `subsampling_studentized_b7` (DEFECT-011, переименовано в `subsampling_studentized`).
- Значение b=7 использовалось в **парциальном запуске Series A** (seed 2026112703, 26/304 вычислений, метод subsampling_studentized с b=7).

### 3.2 Какие результаты были рассчитаны с b=7

Только 26 из 304 вычислений Series A (до остановки), под seed 2026112703, код v1.1.1-AC11, без comp_seed. Результаты **STALE** — не пригодны к повторному использованию, не являются confirmatory доказательством, не могут быть пересчитаны (запрещено novas MC, §8 задания).

### 3.3 Какие артефакты относятся к b=6

- Диагностика Вариант А (275/275 ячеек, 825 строк): `subsample_b=6` (через чекпоинт конфиг).
- Текущий код `run_ac11_confirmatory.py` v1.4.1-rc4 (`research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code\run_ac11_confirmatory.py`, стр. 141): `subsample_b = 6`.
- Preregistration v1.3.0-AC11 §2 элемент 8 и v1.4.0-AC11 §2 элемент 8: `b = floor(300^(1/3)) = 6`.
- Preregistration v1.4.0-AC11 §3 таблица: `subsampling_studentized` с b=6.

### 3.4 Какие тесты подтверждают исправление

- `DEFECT-004` (блок длины): исправлено на `block_len=11, p=1/11, subsampling b=floor(n^(1/3))=6`.
- `test_release_lock`, `test_preflight`, `test_seed_routing`, `test_manifest_gate` — PASSED (см. `AC11_FINAL_INTEGRITY_REPORT.md` §11).
- Арифметическая проверка: `floor(300^(1/3)) = floor(6.69433...) = 6` (подтверждено в `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4.1 и §4.2).
- `DEFECT-011`: переименование `subsampling_studentized_b7` → `subsampling_studentized`.

### 3.5 Является ли исправление исключительно устранением арифметической ошибки или оно меняет статистические свойства процедуры

**Это устранение арифметической ошибки** (неверное claimed значение b=7 вместо канонического b=6). Сама процедура subsampling (studentized, фиксированная длина блока) не изменяется statistical — меняется только параметр длины блока с ошибочного 7 на корректный 6. Однако b=6 vs b=7 — это разные значения длины блока, которые дают разные числовые результаты coverage. Исправление возвращает процедуру к канонической формуле `floor(n^(1/3))`, требуемой preregistration v1.3.0-AC11 / v1.4.0-AC11.

### 3.6 Какие исторические результаты после исправления нельзя считать воспроизведёнными

- Все результаты Series A部分 с `subsample_b=7` (26/304 вычислений, seed 2026112703) — **нельзя считать воспроизведёнными**; семя consumed, код устарел, comp_seed отсутствовал, preregistration superseded. Пересчёт запрещен (§8).
- Любые staging-результаты с `block_len=11` для subsampling (100% over-conservative, упомянутые в `AC11_REQUIREMENT_RECONCILIATION.md` §6) относятся к другой параметризации (block_len=11, не subsample_b=6) и не są результатами confirmatory.

---

## 4. Точная матрица выполнения AC-11

Статусы: **VERIFIED COMPLETE** / **PARTIALLY COMPLETE** / **NOT COMPLETE** / **INVALIDATED / STALE** / **BLOCKED BY GOVERNANCE** / **SCIENTIFICALLY UNSUPPORTED**. Для каждого статуса указан первичный артефакт и конкретное доказательство.

| # | Требование AC-11 (ссылка) | Статус | Категория | Первичный артефакт | Конкретное доказательство | Блокирует закрытие? |
|---|---------------------------|--------|-----------|-------------------|-------------------------|---------------------|
| 1 | Validation A выполнена (42 ячейки, 10 методов в originally scoped, N_REP=10 000) | Выполнена | **VERIFIED COMPLETE** | `...\validation_A\dgp_AC-*.json`, `manifest.json` | manifest: version v1.1.0-FIXED, seed 2026112502, 42 per-DGP файлы, n_rep=10 000, n=300; dgp_AC-N1.json — 17 методов с тестовыми показателями | Нет |
| 2 | Validation B выполнена (подтверждение, seed 2026112503) | Выполнена | **VERIFIED COMPLETE** | `...\validation_B\dgp_AC-*.json`, `manifest.json` | manifest: seed 2026112503, 42 per-DGP файлы; reproduces Validation A detection status | Нет |
| 3 | Type I error (AC-1): ≥1 size-valid метод на каждый из 12 null DGPs | Выполнено | **VERIFIED COMPLETE** | validation_A/B per-DGP файлы; `AC11_REQUIREMENT_RECONCILIATION.md` §4.1 | 12/12 null DGPs имеют ≥1 size-valid метод (D-5 condition 2);例如 AC-N1 block_bootstrap/stationary/wild size_valid | Нет |
| 4 | Power (AC-2/4/5): β₁=0.20/0.40 power ≥0.80 на size-valid | Выполнено | **VERIFIED COMPLETE** | validation_A/B; owner brief таб. 1 | PASS на size-valid ячейках | Нет |
| 5 | Multiple testing (AC-? / §13) | Выполнено (отчетность) | **VERIFIED COMPLETE** | validation_A/B `multiple_testing_*.json`; §13 v1.1.0-FIXED | Holm/BH/BY вычислены и raportованы рядом с raw; adjusted non-rejections не REFUTED | Нет |
| 6 | Estimator & CI要求все (размеро-validность, применимость по DGP) | Документирована | **VERIFIED COMPLETE** (матрица) | `AC_PREREGISTRATION_FINAL.md` §3, §6; v1.4.0-AC11 §3, §6 | Матрица применимости методов по DGP-структуре задокументирована (D-5 Option B) | Нет |
| 7 | CI coverage §12: HAC | Вычислен, но FAIL | **PARTIALLY COMPLETE** | validation_A/B `ci_coverage` секции (только hac_fixed_lag) | hac_fixed_lag вычислен на 42/42 DGPs × 2 валидации, но FAIL на большинстве DGPs (ни один не проходит все 3 уровня) | **Да** |
| 8 | CI coverage §12: bootstrap | **Не вычислен в оригинале** | **NOT COMPLETE** | validation_A/B `ci_coverage` секции (отсутствуют для bootstrap-методов) | 0/42 ячеек для block_bootstrap, stationary_bootstrap и др. CI coverage | **Да** |
| 9 | CI coverage §12: wild-bootstrap | **Не вычислен в оригинале** | **NOT COMPLETE** | validation_A/B `ci_coverage` секции | 0/42 ячеек для wild_bootstrap_*, dependent_wild_bootstrap_* | **Да** |
| 10 | CI coverage §12: subsampling | **Не вычислен в оригинале** | **NOT COMPLETE** | validation_A/B `ci_coverage` секции | 0/42 ячеек для subsampling_regression | **Да** |
| 11 | Обе Validation A и B вычисляют coverage (§12 эл.12) | Частично (только hac_fixed_lag) | **PARTIALLY COMPLETE** | validation_A/B `ci_coverage` | Только hac_fixed_lag; bootstrap/wild/bootstrap/subsampling отсутствуют | **Да** |
| 12 | subsample_b = floor(300^(1/3)) = 6 | Исправлено в коде | **VERIFIED COMPLETE (дефект устранён)** | `run_ac11_confirmatory.py` v1.4.1-rc4 стр. 141; чекпоинт Вариант А | `subsample_b = 6`; b=7承认на арифм. ошибкой (DEFECT-004, -011) | Нет (уже исправлено; требует закрепления в preregistration) |
| 13 | hac_prewhiten_regression существует (D-3) | Ложное срабатывание | **VERIFIED COMPLETE (не дефект)** | `stats_ac.py` стр. 1269 (AC2025_CODE, импортируемая версия) | Функция existe, сигнатура совпадает с вызовом (стр. 633–636 раннера); D-3 не подтверждён | Нет |
| 14 | Fresh confirmatory семена (A и B) | Не выполнено | **NOT COMPLETE** | `AC11_SEED_HISTORY.md`, `AC11_FINAL_SEED_ALLOCATION.md`, v1.4.0-AC11 §11 | 2026112703 CONSUMED (26/304, b=7, нет comp_seed); 555774268 (A, fresh,未 использован), 2026112704 (B, reserved, unused); новые семена нельзя генерировать (§8) | **Да** |
| 15 | Новая versioned preregistration (v1.4.0-AC11+ или v1.3.1-AC11) | v1.4.0-AC11 FROZEN, но confirmatory не запущен | **PARTIALLY COMPLETE** | `AC11_PREREGISTRATION_V1_4_0_AC11.md`, `AC11_RELEASE_LOCK.json` | v1.4.0-AC11 FROZEN, SHA-256 записан; Reading B принята;しかし confirmatory wykonanie заблокировано governance | **Да** (для запуска) |
| 16 | `can_run_confirmatory = ALLOW` | `NOT ALLOW` | **BLOCKED BY GOVERNANCE** | `user_data\exploratory_only_state.json` (confirmatory_status=BLOCKED); Experiment Gate | Experiment Gate возвращает BLOCK без critic signoff и ALLOW | **Да** |
| 17 | Critic signoff = APPROVED | `NOT APPROVED` / PENDING | **BLOCKED BY GOVERNANCE** | `AC11_OWNER_DECISIONS_LOG.md` D9; v1.4.0-AC11 §20 | Independent critic signoff PENDING; внешний независимый ревьюер недоступен (один провайдер в конфиге OpenCode) | **Да** |
| 18 | Research Status lifted from PAUSED | `PAUSED` | **BLOCKED BY GOVERNANCE** | `user_data\exploratory_only_state.json`; AGENTS.md | Статус PAUSED; снять может только владелец | **Да** |
| 19 | Experiment Gate (все 8 проверок) | BLOCKED | **BLOCKED BY GOVERNANCE** | `research_staging\AC11_REVIEW_HANDOFF\04_GOVERNANCE\experiment_gate.py`; `AC11_FINAL_EXECUTION_AND_QUALIFICATION_REPORT.md` | Все 8 проверок не выполнены; fail-closed в `main()` раннера (DEFECT-007) | **Да** |
| 20 | Confirmatory authorization (D8) | Conditional, не выполнено | **BLOCKED BY GOVERNANCE** | `AC11_OWNER_DECISION_MEMO.md` D8'; `AC11_OWNER_DECISIONS_LOG.md` D8 | Разрешение условное: требует critic APPROVED + снятие PAUSED + ALLOW + prereg SHA | **Да** |
| 21 | Holdout protection | Закрыт, не троган | **VERIFIED COMPLETE (защита соблюдена)** | `autonomous_stop.txt`=STOP; `data_acquisition_stop.txt`=STOP; exploratory_only_state.json | Holdout не открыт; Protected Holdout недоступен | Нет (ограничение соблюдено) |
| 22 | Subsamping-семья: ≥1 passing method×DGP при n=300 | **Не executeимо** | **SCIENTIFICALLY UNSUPPORTED** | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §4.3–4.5; v1.4.0-AC11 §5.2 | Ни один b (проверено b=4…30) не даёт покрытие в MC CI на всех 3 уровнях на AC-N6, AC-N8, AC-N12 | **Да** (блокер) |
| 23 | AC-N12: валидный CI метод при n=300 | **Не существует** | **SCIENTIFICALLY UNSUPPORTED** | `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §5; v1.4.0-AC11 §5.3 | Все методы ниже best: sieve 0.8935/0.9397/0.9847 (все below band); SIZE_INVALID для всех методов на AC-N12/AC-P10 | **Да** (блокер) |
| 24 | READY_FOR_AF_OWNER_REVIEW | `NOT SET` | **NOT COMPLETE** | Все отчёты; owner brief | Блокировано AC-11 + governance | **Да** |

**Итого:** 8 требований VERIFIED COMPLETE, 1 PARTIALLY COMPLETE (하ц, но FAIL), 6 NOT COMPLETE (CI coverage bootstrap/wild/bootstrap/subsampling + оба validation coverage полностью), 9 BLOCKED BY GOVERNANCE, 2 SCIENTIFICALLY UNSUPPORTED (subsamping-семья, AC-N12), 2 VERIFIED COMPLETE как исправленные дефекты / ложное срабатывание, 1 VERIFIED COMPLETE (holdout protection).

AC-11 **не может быть закрыт**: не выполнены требования 7–11 (CI coverage §12), 14–21 (governance), 22–23 (научные блокеры), 24 (READY_FOR_AF_OWNER_REVIEW).

---

## 5. Научные блокеры (не устранимы правкой кода при n=300)

### 5.1 Subsamping-семья

**Что означает `not executable`:**
При n=300 не существует ни одной длины блока b, при которой покрытие subsampling укладывается в MC CI на всех трёх уровнях (90/95/99) на любом из сложных DGPs. Проверено b = 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20, 30 (и полный диапазон b=4–30 в чувствительности). На AC-N6, AC-N8, AC-N12 **не работает ни при каком b** на любом уровне. Требование §12 / v1.4.0-AC11 §5.2 "subsamping method-family requirement (≥1 passing method×DGP at all 3 levels) CANNOT BE MET при n=300".

**Какие блоки b проверялись:**
b=4–30 (разработка, n_rep=2 000; лучшие b по DGPs: AC-N1 b=10, AC-N2 b=9–11, AC-N3 b=12, AC-N4 b=10–12, AC-N5 b=10, AC-N6 b=8 — но 99% fails, AC-N7 b=12–15, AC-N8 b=15 — 99% fails, AC-N9 b=8–9, AC-N10 b=8–10, AC-N11 b=15, AC-N12 — NONE).

**Какие acceptance criteria нарушены:**
- §12: empirical coverage внутри MC CI номинала (90/95/99) на size-valid DGPs с konstant β₁.
- v1.4.0-AC11 §5.2: ≥1 passing method×DGP combination для subsampling family при всех трёх уровнях.

**Является ли проблема общей или ограниченной конкретными DGP:**
Проблема **общая для subsampling-семьи при n=300**: на простых DGPs (IID, AR, hetero-only) subsampling может работать с DGP-соответствующим b (8–15), но на сложных (serial + hetero, heavy tails, combined) — не работает ни при каком b. На AC-N12 покрытие ухудшается при увеличении b (b=4: 0.9400/0.9845/1.0000; b=30: 0.8258/0.8760/0.9190) — большие блоки делают покрытие хуже. Это фундаментальное конечно-выборочное ограничение, а не дефект реализации.

**Можно ли обосновать изменение дизайна при n=300:**
Изменение n или дизайна требует **новой preregistration** и_owner approval (запрещено менять n=300 без поправки, v1.1.0-FIXED §4 fixation rule). Самостоятельное изменение дизайна без поправки preregistration — нарушение протокола.

**Какие ограничения останутся даже после изменения дизайна:**
Даже при большем n subsampling остаётся чувствительным к выбору b; для сложных DGPs (combined AR+hetero+heavy tails) может не существовать блка, дающего покрытие на всех трёх уровнях. Ограничениеmethod-family (subsamping не может быть обязательным методом §12) остаётся документированным блоком.

### 5.2 AC-N12 (Combined)

**Точное определение SIZE_INVALID:**
Согласно v1.4.0-AC11 §5.1: `SIZE_INVALID` = Type I error вне MC CI [0.0457, 0.0543] → метод НЕ допускается к вычислению CI coverage. На AC-N12 **все CI методы SIZE_INVALID или METHOD_INAPPLICABLE**; покрытие не вычисляется (Reading B). `AC_PREREGISTRATION_FINAL.md` v1.1.0-FIXED §2 элемент 17(d): "CI coverage within MC CI of nominal on calibrated constant-β₁ DGPs" — не выполнено для AC-N12.

**Какой критерий не выполнен:**
Empirical CI coverage внутри MC CI номинала (90/95/99) при n=300. Ни один метод не проходит ни на одном уровне.

**Какие методы и настройки проверялись:**
HAC fixed-lag (0.8735/0.9297/0.9784), HAC Andrews (0.8754/0.9302/0.9802), HAC prewhiten (0.9722/0.9902/0.9996 — over), block bootstrap (~0.77/0.84/0.93), block-wild (0.7008/0.7856/0.8908 — catastrophic), subsampling (любой b — FAIL), sieve bootstrap AR(1) (0.8935/0.9397/0.9847 — closest, но все ниже best), self-normalized CI (0.8330/0.8982/0.9712). Все FAIL на всех трёх уровнях.

**Можно ли объяснить особенностями DGP или дефектом реализации:**
**Особенностями DGP** (корневая причина, структурная, а не дефект реализации): комбинация четырёх признаков при n=300 — (1) serial dependence в x (ρₓ=0.5), (2) serial dependence в ошибках (ρ=0.3), (3) x-зависимая гетероскедастичность σₜ = 0.5 + 0.5·|xₜ|, (4) тяжелые хвосты t(5) (бесконечный 4-й момент). Создают фундаментальное конечно-выборочное problema: studentized t-статистика имеет std ≈ 1.62 vs номинал 1.0. Код корректен, дефекта реализации нет (подтверждено `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md` §5.1–5.3).

**Какие варианты решения научно допустимы:**
1. **Принять блокер (Reading A):** задокументировать AC-N12/AC-P10 как SIZE_INVALID с доказательствами; AC-11 завершается с документированными блокаторами (subsamping-семья не executeима; AC-N12 нет валидного CI метода). Требует owner-решения и новой versioned preregistration.
2. **Поправить preregistration / убрать AC-N12 из scope (Reading B с поправкой):** требует отдельного owner-одобрения изменения preregistration (запрещено менять acceptance criteria ради получения PASS, §8).
3. **Увеличить n или сменить подход к инференсу:** вне текущей preregistration; требует отдельного обоснования и новой preregistration.

Не допускается: менять acceptance criteria ради PASS; объявлять метод негодным на одном DGP; использовать 1–4 DGP staging-данные для общих выводов.

---

## 6. Сравнение Reading A vs Reading B

Определения взяты из первичной документации (не придуманы):
- **v1.4.0-AC11 §4** ("Reading A / Reading B — AC-N12 and AC-P10 status (Decision D3)")
- **Owner Decision Log D3** (AC11_OWNER_DECISIONS_LOG.md)
- **AC11_FINAL_EXECUTION_AND_QUALIFICATION_REPORT.md** (§ "Reading A vs Reading B")
- **AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md** §4 (Reading B adopted)

| Сравнение | Reading A (per-method-family) | Reading B (строгий per-DGP) |
|-----------|-------------------------------|-----------------------------|
| **Источник** | v1.3.0-AC11 активный контракт; Owner Decision Log D3 | v1.1.0-FIXED; v1.4.0-AC11 §4; v1.4.1-RC3-DRAFT §4 |
| **Научная цель** | Завершить AC-11 с документированными блокаторами, если каждая метод-семья (HAC, bootstrap, wild-bootstrap) имеет ≥1 passing method×DGP combination; subsamping-семья и AC-N12 документированы как неисполнимые | Применить §12 строго ко всем DGPs включая AC-N12; AC-11 завершается только если все требуемые комбинации проходят |
| **Необходимые предположения** | Блокеры (subsamping при n=300, AC-N12) — genuine статистические ограничения, а не дефекты; честное отражение неисполнимости допустимо | AC-N12 обязателен для CI coverage; отсутствие валидного метода делает AC-11 невозможным при n=300 без поправки |
| **Какие требования AC-11 сохраняет** | Type I error, power, multiple testing, Type I (D-5), hac_fixed_lag CI (где применим), документация блокеров | Все требования §12 в объеме, включая AC-N12 |
| **Какие требования меняет** | Освобождает от обязательного прохождения subsamping-семьи и AC-N12; позволяет COMPLETED с блокаторами | Не меняет требования, но делает AC-11 невозможным при n=300 (требуется поправка preregistration или redesign) |
| **Последствия для статистической интерпретации** | AC-11 COMPLETED с абстеншеном по AC-N12 и subsamping; интерпретация ограничена	size-valid DGPs без сложных структур | AC-11 остается NOT COMPLETED; нельзя объявить выполненным §12 |
| **Необходимость новой preregistration** | Требуется (закрепить b=6, fresh семена, блокеры, v1.4.0-AC11 или v1.3.1-AC11) | Требуется (поправка §12 / удаление AC-N12 или изменение n) |
| **Какие новые вычисления могут потребоваться** | Confirmatory A + B (с fresh семенами) по size-valid DGPs без AC-N12;自我-аудит + критик-ревью | Confirmatory A + B включительно с AC-N12 — невозможно при n=300 без изменения метода/дезайна |
| **Риски selection bias / post-hoc** | Низкие, если блокеры зафиксированы ДО результатов (v1.4.0-AC11 §17 changelog документирует измененияprospective). Риск: пост-хок исключение неудобных DGPs | Низкие (строгое следование протоколу), но приводит к неизбежному NOT COMPLETED |
| **Возможность независимой проверки** | Да — требуется независимый critic (APPROVED) + внешний аудитор (другой провайдер) | Да, но проверка подтвердит неисполнимость |

**v1.4.0-AC11 и v1.4.1-RC3-DRAFT принимают Reading B** (AC-N12/AC-P10 документированы как блокеры, покрытие не вычисляется, AC-11 может завершиться с блоком, не форсируя PASS). Owner Decision Log D3 формально зафиксировал Reading B.

### Вопросы, которые должен решить владелец (совместно с независимым критиком)

1. Принять Reading A (per-method-family с документированными блокаторами subsamping-семьи и AC-N12) или Reading B (строгий per-DGP → AC-11 невозможен при n=300 без поправки)?
2. Если Reading A: утвердить новую versioned preregistration (v1.4.0-AC11 или v1.3.1-AC11) с b=6, fresh семенами, документированными блокаторами; SHA-256 зафиксировать перед любыми вычислениями.
3. Признать ли AC-N12 SIZE_INVALID для всех CI методов и subsamping-семью неисполнимой при n=300 — без изменения acceptance criteria.
4. Назначить независимого критика (внешнего, не OpenCode-провайдера) и получить signoff = APPROVED.
5. Определить, достаточно ли AC-11 COMPLETED с блокаторами (Reading A) для перехода к次の стадии, или требуется полный per-DGP проход (Reading B) — что при n=300 невозможно.
6. Оценить риск преждевременного перехода к AF при нерешенном AC-11 (§7.9).

Владелец не должен выбирать Reading A или B самостоятельно без консультации независимого критика; агент не принимает это решение (§7, §8).

---

## 7. Owner Decision Package

Документ позволяет владельцу принять решение без повторного исследования всей истории.

### 7.1 Фактическое состояние AC-11

AC-11 **не закрыт**. Выполнено: Validation A (Type I/power/multiple testing, 42 ячейки, seed 2026112502), Validation B (подтверждение, seed 2026112503), Type I error (12/12 null DGPs ≥1 size-valid метод), power, multiple testing, матрица применимости, holdout protection, исправления дефектов (subsample_b b=7→b=6, D-3 ложное срабатывание).

Не выполнено: CI coverage §12 для bootstrap/wild-bootstrap/subsampling (0/42 в оригинале); hac_fixed_lag FAIL на большинстве DGPs; Confirmatory A и B не запущены; fresh семена не использованы (555774268 и 2026112704 зарезервированы, не использованы); preregistration v1.4.0-AC11 FROZEN но confirmatory заблокирован governance.

### 7.2 Разделение оригинальной валидации и дополнительных диагностических запусков

- **Оригинальная валидация (Validation A/B):** confirmatory, prereg v1.1.0-FIXED, семена 2026112502/2026112503, CI coverage только hac_fixed_lag, bootstrap/wild/bootstrap/subsampling NOT TESTED. Это основа для §12.
- **Диагностический запуск Вариант А:** 275 ячеек / 825 строк, seed 5449285038804078282, код v1.4.1-rc4, execution_mode=diagnostic, subsample_b=6, 19 DGPs (без N12/P9/P10). Явно диагностика ("not validation"). Не может заменить §12.
- **Частичный/stale запуск Series A:** seed 2026112703, 26/304, subsample_b=7 (ошибка), без comp_seed, CONSUMED, STALE. Непригоден.

### 7.3 Подтверждённые технические дефекты и их исправления

| Дефект | Описание | Исправление | Подтверждение |
|--------|----------|-------------|---------------|
| subsample_b b=7 | Арифметическая ошибка: claimed floor(300^(1/3))=7, фактически floor=6 | b=6 в коде v1.4.1-rc4 стр. 141; prereg v1.3.0-AC11/v1.4.0-AC11 §2 эл.8 | Чтение исходного кода; чекпоинт Вариант А (`subsample_b=6`) |
| D-3 hac_prewhiten_regression | Ложное утверждение, что функция не существует | Исправление не требуется (функция existe в stats_ac.py стр. 1269) | Проверка исходного кода версии, импортируемой раннером |
| SHA-256 manifest stale (DEFECT-015) | Верхний манифест не совпадал с кодом | Исправлен в RC2; манифест согласован | `test_manifest_gate.py` PASSED |
| Seed routing / comp_seed (DEFECT-016, -017) | CONFIG содержал consumed 2026112703; comp_seed без beta1_true | confirm_A=555774268, confirm_B=2026112704; comp_seed с beta1_true | `test_seed_routing.py` PASSED |
| HAC invalid-CI (DEFECT-020) | se=+Inf давал [-Inf,+Inf] | Требуется finite beta, se>0, lo<=hi | `test_hac_invalid_ci.py` PASSED |

В ходе данного аудита **код не изменялся**, новые вычисления не запускались. Все исправления уже были внесены в предыдущих итерациях (v1.4.1-rc4 / RC2).

### 7.4 Научные ограничения

1. **Subsamping-семья не executeима при n=300** — ни один b не даёт покрытие в MC CI на всех 3 уровнях на AC-N6, AC-N8, AC-N12 (проверено b=4–30). Гenuine статистическое ограничение, не дефект кода.
2. **AC-N12 SIZE_INVALID** — все CI методы ниже best на всех трёх уровнях (sieve bootstrap closest: 0.8935/0.9397/0.9847, всё ещё below band). Корневая причина: комбинация 4 признаков DGP при n=300.
3. **hac_fixed_lag FAIL на большинстве DGPs** — даже единственный вычисленный CI метод не проходит acceptance.
4. **825-строковая диагностика (Вариант А) не является валидацией §12** — диагностический статус, иной seed/код, не все DGPs.

### 7.5 Governance-блокеры (требуют решения владельца)

| Блокер | Текущее значение | Требуемое | Кто решает |
|--------|-----------------|-----------|------------|
| Research Status | PAUSED | Lifted from PAUSED | Владелец |
| `can_run_confirmatory` | NOT ALLOW | ALLOW | Владелец / авторизованная governance |
| Critic signoff | NOT APPROVED / PENDING | APPROVED (независимый критик) | Владелец (назначение критика) |
| Experiment Gate | BLOCKED (все 8 проверок) | Пройден | Владелец (после устранения выше) |
| autonomous_stop.txt | STOP | Сохранить (не менять) | — |
| Holdout | Закрыт | Сохранить закрытым | — |
| Preregistration v1.4.0-AC11 | FROZEN, SHA-256 записан | Confirmatory не запущен из-за блокеров выше | Владелец |

### 7.6 Сравнение Reading A / Reading B

См. §6. Владелец должен выбрать (с критиком): Reading A (документированные блокеры, AC-11 может завершиться) или Reading B (строгий per-DGP, AC-11 невозможен при n=300 без поправки).

### 7.7 Минимальный перечень решений владельца

| # | Решение | Требует | Приоритет |
|---|---------|---------|-----------|
| 1 | Решение Reading A vs Reading B (масштаб AC-11) | Только документальное решение (с критиком) | Критично |
| 2 | Если Reading A: утвердить новую versioned preregistration (v1.4.0-AC11 или v1.3.1-AC11) + SHA-256 | Новая preregistration | Критично |
| 3 | Сгенерировать fresh confirmatory семена A+B + collision check против всех существующих | Новая seed allocation + отдельное разрешение на вычисления | Критично |
| 4 | Назначить независимого критика, получить signoff = APPROVED | Независимый critic review | Критично |
| 5 | Снять Research Status с PAUSED | Изменение governance | Критично |
| 6 | Установить `can_run_confirmatory = ALLOW` (Experiment Gate все 8 проверок) | Изменение governance | Критично |
| 7 | Документировать блокеры: subsamping-семья не executeима при n=300; AC-N12 SIZE_INVALID (Reading A) | Только документальное решение | Критично |
| 8 | Исправить аудитный CSV (экранирование запятых в beta1_values) — не блокирует, дефект отчётности | Только документальное / техническое | Низкий |
| 9 | Синхронизировать docstring/версию раннера с preregistration | Только документальное / техническое | Низкий |

### 7.8 Последовательность действий после каждого возможного решения

**Если владелец выбирает Reading A:**
1. Утвердить новую versioned preregistration (v1.4.0-AC11 или v1.3.1-AC11) с b=6, fresh семенами, документированными блокаторами (subsamping-семья CANNOT BE MET, AC-N12 SIZE_INVALID).
2. Назначить независимого критика → signoff = APPROVED.
3. Владелец снимает Research Status с PAUSED, устанавливает `can_run_confirmatory = ALLOW`.
4. Сгенерировать fresh confirmatory семена (не 555774268/2026112704 без отдельного разрешения; эти уже зарезервированы v1.4.0-AC11, но их использование требует отдельного решения владельца — см. §8 ограничения).
5. Запустить Confirmatory A + B (только недостающие method×DGP комбинации, Reading B матрица без AC-N12), выполнить само-аудит + критик-ревью.
6. AC-11 COMPLETED (с блоком AC-N12) → `READY_FOR_AF_OWNER_REVIEW` → отдельный AF owner review.

**Если владелец выбирает Reading B:**
1. Признать, что при n=300 AC-11 невозможен (AC-N12 не имеет валидного CI метода).
2. Оставить AC-11 как NOT COMPLETED без промежуточных действий (альтернативы не валидированы).
3. AF остаётся заблокированным; требуется отдельная авторизация на redesign (новый n, другой инференс, поправка preregistration).

**Если владелец принимает AC-11 как известное ограничение без исправления:**
Недопустимо по §12 (не может быть выполнено частично) — см. owner brief §5 вопрос 5 (рекомендация (b) требовать исправление).

### 7.9 Риски преждевременного перехода к AF

1. **AC-11 не выполнен (§12)** — переход к AF без закрытия CI coverage нарушает preregistration и подрывает статистическую обоснованность всего этапа AC.
2. **Научные блокеры не устранены** (subsamping-семья, AC-N12) — без документированных блокаторов (Reading A) результат AC-11 будет неполным и не поддающийся проверке.
3. **Governance не разблокировано** (PAUSED, NOT ALLOW, critic PENDING) — любой переход к confirmatory/AF без снятия блоков нарушает Experiment Gate и fail-closed защиту раннера.
4. **SEED проблема** — 2026112703 CONSUMED, 555774268/2026112704 зарезервированы; использование без collision check и новой preregistration подрывает независимость Series A/B.
5. **Принятие ограничений без propriétaire-решения** — замена 과학ского вывода документальным решением без обоснования (selection bias / post-hoc).

`READY_FOR_AF_OWNER_REVIEW` остается NOT SET до полного выполнения AC-11 и устранения всех governance-блокеров.

---

## 8. Жёсткие ограничения — подтверждение соблюдения

В ходе этого аудита **не выполнялись** и **не будут выполняться** следующие действия:
- Запуск любых новых Monte Carlo;
- Повторный запуск Validation A/B;
- Запуск Variant A или Variant B;
- Генерация или выделение новых семян (включая confirmatory семена 555774268 и 2026112704 — не использовались, только документированы как зарезервированные);
- Запуск confirmatory A/B;
- Обращение к protected holdout;
- Изменение Research Status PAUSED;
- Изменение Confirmatory Gate;
- Изменение `can_run_confirmatory`;
- Изменение STOP-файлов;
- Изменение critic signoff;
- Изменение preregistration;
- Изменение acceptance criteria;
- Переход к AF;
- Изменение производственных конфигураций.

Допускались только чтение, анализ, проверка существующих артефактов и документирование. Дополнительные дефекты кода описаны (§7.3) с предложением минимального исправления, но без запуска новых вычислений и без изменения governance.

---

## 9. Самопроверка

- Каждое ключевое утверждение проверено по первичному артефакту (чекпоинт Вариант А, dgp_AC-N1.json validation_A/B, manifest.json, `AC_PREREGISTRATION_FINAL.md`, v1.4.0-AC11, `AC11_SEED_HISTORY.md`, `AC11_DEFECT_LEDGER.md`, `AC11_INDEPENDENT_RELEASE_BLOCKER_AUDIT.md`, `AC11_DIAGNOSTIC_RESULTS_INTERPRETATION_AUDIT.md`, `AC11_OWNER_DECISIONS_LOG.md`, `exploratory_only_state.json`).
- Diagnostic и confirmatory результаты не смешаны: Вариант А (diagnostic, seed 5449285038804078282, b=6) отделен от оригинальной валидации (seed 2026112502/2026112503, b не применим к тестам, CI coverage только hac_fixed_lag) и от Series A部分 (seed 2026112703, b=7, stale).
- Все версии кода и параметры указаны по фактическим файлам (code_version в чекпоинтах, строки исходников, версии preregistration).
- Выводы не сильнее имеющихся доказательств: диагностика Вариант А помечена не claim-bearing; научные блокеры подтверждены первичными источниками; не 주장ано воспроизводство历史ых результатов с b=7.
- Ни одно запрещённое действие не выполнялось.

---

## 10. Итоговый артефакт

### 10.1 Статус завершения

`UNRESOLVED` — происхождение всех ключевых артефактов установлено (не помечено UNRESOLVED_PROVENANCE), но AC-11 не может быть закрыт из-за неразрешенных без владельца блокеров (CI coverage §12, governance, научные ограничения). Принятие решения Reading A vs Reading B требуется от владельца.

### 10.2 Нерешенные противоречия (список)

1. **Reading A vs Reading B** — владелец и независимый критик должны определить масштаб AC-11 (завершение с документированными блокаторами vs строгий per-DGP с признанием невозможности при n=300).
2. **Версия canonical кода** — неконсистентно между governance-артефактами (RC1 vs RC2 vs v1.4.1-rc4); требует синхронизации при оформлении новой preregistration.
3. **Конфиг чекпоинта Вариант А** — `base_seed=5449285038804078282` (фактически использован) не совпадает с `config.dev_seed=2026112701` и `seeds.confirm_A=555774268` в том же конфиге; documented как provenance nuance.
4. **Confirmatory семена** — 555774268 (A) и 2026112704 (B) зарезервированы v1.4.0-AC11, но их использование требует отдельного решения владельца и collision check; в рамках этого аудита не использовались.

### 10.3 Подтверждённое состояние AC-11

**AC-11 = NOT COMPLETED (BLOCKED).**

- VERIFIED COMPLETE: Validation A, Validation B, Type I error, power, multiple testing, матрица применимости, исправления дефектов (b=6, D-3), holdout protection.
- PARTIALLY COMPLETE: CI coverage hac_fixed_lag (вычислен, но FAIL на большинстве DGPs).
- NOT COMPLETE: CI coverage bootstrap/wild-bootstrap/subsampling (0/42 в оригинале); oba validation покрывают §12 только частично; READY_FOR_AF_OWNER_REVIEW = NOT SET.
- BLOCKED BY GOVERNANCE: can_run_confirmatory = NOT ALLOW, critic signoff = NOT APPROVED, Research Status = PAUSED, Experiment Gate BLOCKED, fresh confirmatory семена не использованы.
- SCIENTIFICALLY UNSUPPORTED: subsamping-семья не executeима при n=300; AC-N12 SIZE_INVALID (нет валидного CI метода).

### 10.4 Подтверждённое состояние governance

- `autonomous_stop.txt` = STOP (неизменён).
- `data_acquisition_stop.txt` = STOP (неизменён).
- Research Status = PAUSED (может быть снят только владельцем).
- `can_run_confirmatory` = NOT ALLOW / Experiment Gate BLOCKED.
- Critic signoff = NOT APPROVED / PENDING (внешний независимый ревьюер недоступен в конфиге OpenCode — один провайдер).
- Protected Holdout закрыт; не открыт.
- Confirmatory A/B не запущены; 555774268 (A) и 2026112704 (B) зарезервированы, не использованы.

### 10.5 Рекомендации по дальнейшему порядку действий

1. Владелец принимает решение Reading A vs Reading B (с независимым критиком).
2. Если Reading A — утвердить новую versioned preregistration, назначить критика, снять PAUSED, установить `can_run_confirmatory = ALLOW`, сгенерировать fresh семена с collision check, запустить Confirmatory A + B, само-аудит, критик-ревью, затем AC-11 COMPLETED (с блоком AC-N12) → `READY_FOR_AF_OWNER_REVIEW` → отдельный AF owner review.
3. Если Reading B — признать неисполнимость AC-11 при n=300, оставить NOT COMPLETED, требуется отдельная авторизация на redesign/поправку preregistration.
4. Не переходить к AF до полного выполнения AC-11 и устранения всех governance-блокеров.
5. Не использовать confirmatory семена 555774268 / 2026112704 без отдельного решения владельца и collision check.

Документ подготовлен для принятия решения владельцем проекта. Автономный агент останавливается и ожидает следующей инструкции владельца.

---

*End of document.*
