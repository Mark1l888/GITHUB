# HYBRID 3.0 — ФИНАЛЬНЫЙ ПАКЕТ ВЛАДЕЛЬЧЕСКИХ РЕШЕНИЙ И АВТОРИЗАЦИЙ

**Проект:** HYBRID 3.0 — Remediation Sequence AC → AD → AE → AF  
**Дата:** 01.12.2026 (Tue Dec 01 2026)  
**Автор:** Автономный координатор HYBRID 3.0 (primary agent, единственный интегратор)  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; `user_data/autonomous_stop.txt = STOP`  
**Статус документа:** Готов к однократному согласованию владельцем. Не дублирует уже утверждённые решения.

---

## 0. Принцип «один ответ» (One-Response Principle)

Владелец должен суметь ответить на **все** оставшиеся решения в **одном** согласовании, а не проходить десяток отдельных циклов. Таблица в §1 содержит все решения, которые могут быть приняты сейчас. Раздел §2 содержит решения, которые допустимы только после будущего результата (не могут быть приняты заранее).

Никакие решения не присваиваются автономным агентом. Никакие внешние approuвы не выдуманы. Никакие staged PASS не выдаются за production PASS.

---

## 1. Таблица владельческих решений (могут быть приняты сейчас)

| ID | Решение | Допустимые варианты / Рекомендуемый вариант | Кто утверждает | Что разблокирует | Зависит от |
|---|---------|---|---|---|---|
| **M-1** | Режим S-01 (claim-bearing vs descriptive-only) | (A) Descriptive-only / **(B) Claim-bearing TOST + FWER** (рекомендуется как кратчайший корректный путь) / (C) Simultaneous bands | Владелец + независимый статистический методолог | Любой claim-bearing запуск; контроль family-wise error; любой claim PASS | — |
| **M-2** | Эквивалентностный маржин δ (только если M-1 = B или C) | Числовое значение, обоснованное содержательно (агент не выбирает значение) | Владелец + независимый статистический методолог | TOST возможно; формальный контроль false acceptance; G-1 пререгистрация | M-1 (только для B/C) |
| **M-3** | Процедура multiplicity control над семейством F | Holm-Bonferroni (рекомендуется, уже реализовано в `stats_ac.py` строки 1060–1094, valid under arbitrary dependence) или обоснованная альтернатива | Независимый статистический методолог + владелец | G-1; T-2 gate валидация; claim-bearing расчёт | M-1 (только для B/C) |
| **M-4** | Точное определение claim-bearing family F (DGPs, методы, уровни, исключения) | Кандидат manifest: 633 ячейки (211 задач × 3 уровня) по rc4 / 639 код-литерал; β₁=0.10 исключён (report-only); AC-N12/P10/P9 исключены | Независимый статистический методолог | Подсчёт \|F\|; любой claim-bearing расчёт; release-lock re-pinning | M-1, M-3 (только для B/C) |
| **M-5** | Схема разметки report-only эффектов β₁=0.10 | Уже заморожено preregistration §2 element 5; инженерная реализация готова (D-1) | Владелец (решение уже принято — не novo) | Разделение diagnostic vs claim-bearing | — (уже resolved) |
| **G-1** | Пререгистрация выбранной процедуры + δ | Поправка к frozen v1.4.0-AC11 (SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`) | Владелец + critic signoff | Confirmatory запуск (G-2 input; G-3 timestamp target) | M-1, M-2 (если B/C), M-3, M-4 |
| **G-2** | External independent critic review → вердикт APPROVED | Внешний критик (НЕ внутренний суб-агент) | Внешний критик | `can_run_confirmatory = ALLOW` (G-4) | G-1 (frozen preregistration) |
| **G-3** | External trusted timestamp (RFC3161 TSA / OpenTimestamps) на SHA-256 preregistration | Внешний TSA, или owner waiver с documented residual risk | Владелец (внешний TSA) | Confirmatory запуск (G-4 precondition) | G-1 (SHA-256 доступна) |
| **G-4** | `can_run_confirmatory = ALLOW` (реальный результат ExperimentGate) | Не ручная запись ALLOW; реальный gate результат после всех предусловий | Владелец (после critic APPROVED); Gate enforces fail-closed | Confirmatory A/B выполнение | G-2 + G-3 + T-2 + M-5 |
| **G-5** | Снятие Research Status с PAUSED | Последний шаг перед confirmatory | Владелец + критик + governance (designated procedure) | Confirmatory выполнение | G-4 (реальный ALLOW) |
| **D-AD-5** | Авторизация внешнего security аудита (AD-5) | Разрешение привлечь внешнего аудитора безопасности для PKG-AD | Владелец | AD-5 completion (внешний audit) | — (не зависит от AC, может быть выдано немедленно) |
| **D-AE-5** | Авторизация внешнего accounting аудита (AE-5) | Разрешение привлечь внешнего аудитора бухгалтерского учёта для PKG-AE | Владелец | AE-5 completion (внешний audit) | — (не зависит от AC, может быть выдано немедленно) |
| **D-AE-prod** | Решение об исправлении production кода AE-1…AE-4 | Исправить production (комиссия обязательна, benchmark симметрия, InstrumentRegistry fail-closed, enforce cost_model_limitations) или зафиксировать documented residual-risk acceptance | Владелец | AE production remediation (AF-4) | — (отдельно от аудита AE-5) |
| **AF-2** | Owner авторизация на production deployment | Только после завершения AC (Confirmatory A/B + финальный ревью + READY_FOR_AF_OWNER_REVIEW), AD (AD-5 аудит), AE (AE-5 аудит) | Владелец | AF-4 production deployment | AC completion + AD full + AE full |

---

## 2. Решения, допустимые только после будущего результата (не принимать сейчас)

| ID | Решение | Почему не может быть принято сейчас | Когда становится допустимо |
|---|---------|---|---|
| **AF-3** | Critic signoff APPROVED для confirmatory research | Требует AF-2 (Owner deployment authorization) + внешний критик | После AF-2 + назначения внешнего критика |
| **AF-4** | Фактический production deployment | Требует AF-3 + AC completion + все acceptance criteria | После AF-3 + owner execution approval |
| **AF-5** | Governance transition (снятие PAUSED) | Требует AF-4 completion | После AF-4 + отдельное governance решение |
| **T-1** | Код multiplicity adjustment (TOST + FWER модуль) | Требует M-1, M-2 (δ), M-3, M-4 утверждённых | После всех AC owner/methodologist решений |
| **T-2** | Gate валидация (multiplicity_method + family_size_m обязательные) | Требует T-1 реализации + G-1 | После T-1 + G-1 |
| **Confirmatory A/B** | Выполнение Series A + Series B | Требует G-4 (реальный ALLOW) + G-5 (PAUSED lifted) | После G-4 + G-5 |

---

## 3. Решения, НЕ требующие повторного утверждения (уже установлены)

| ID | Решение | Статус | Первичный источник |
|---|---------|--------|-------------------|
| **D3 / Reading B** | Reading B для AC-N12 / AC-P10 (SIZE_INVALID / METHOD_INAPPLICABLE) | Утверждено владельцем 29.11.2026; scope не изменился | `AC11_OWNER_DECISION_PACKAGE.md` §1; prereg §4 |
| **β₁=0.10 report-only** | Exploratory (report only), исключено из claim-bearing | Заморожено preregistration §2 element 5 | `AC11_PREREGISTRATION_V1_4_0_AC11.md` §2 element 5 |
| **Validate A/B** | Type I error, power, multiple testing завершены | Повтор запрещён без доказанного дефекта | `AC11_COMPUTATION_MATRIX.md` §1 |
| **Variant A** | Diagnostic: 275/275 задач, 825 покрытий, n_rep=10,000 | Только diagnostic evidence, не confirmatory | `AC11_POST_SUPPLEMENT_REMEDIATION_PLAN.md` §6 |
| **Д-1…Д-5 (инж. патч AC)** | 4 дефекта устранены в staging; D-5 fail-closed без изменений | VERIFIED в staging | `AC11_48H_STAGING\ws3_engineering_patch.md` |
| **AD-1…AD-4** | Gate security архитектура реализована в staging | VERIFIED (staging), 28/28 тестов PASS | `AD_FINAL_ACCEPTANCE.md` |
| **AE-1…AE-4** | Дефекты подтверждены в production (read-only) | Staging fix готов; production не изменён | `AE_FINAL_ACCEPTANCE.md` |

---

## 4. Внешние аудиторы и approuвы (статусы)

| Направление | Approval ID | Категория | Требуемый вердикт | Текущий статус | Может ли владелец решить одним согласованием |
|---|-----------|-----------|-------------------|----------------|---|
| AC | M-3 | Methodologist approval | Holm-Bonferroni или обоснованная альтернатива над family F | METHODOLOGIST APPROVAL REQUIRED / NOT VERIFIED | Да — владелец привлекает методолога; вердикт метода независим |
| AC | M-4 | Methodologist approval | Точное определение family F + \|F\| | METHODOLOGIST APPROVAL REQUIRED / NOT VERIFIED | Да — владелец привлекает методолога; вердикт метода независим |
| AC | G-2 | External critic approval | APPROVED verdict на обновлённую preregistration + процедуру | EXTERNAL CRITIC APPROVAL REQUIRED / PENDING / NOT VERIFIED | Да — владелец engaged критика; вердикт критика независим |
| AD | AD-5 | External security audit | PASS / FAIL / CONDITIONAL written report | EXTERNAL AUDIT REQUIRED / NOT VERIFIED | Да — владелец авторизует аудитора (D-AD-5); вердикт аудитора независим |
| AE | AE-5 | External accounting audit | PASS / FAIL / CONDITIONAL written report | EXTERNAL AUDIT REQUIRED / NOT VERIFIED | Да — владелец авторизует аудитора (D-AE-5); вердикт аудитора независим |
| AC (final) | Final independent review | External reviewer verdict | APPROVED на Confirmatory A/B результаты | EXTERNAL CRITIC APPROVAL REQUIRED / NOT VERIFIED | После Confirmatory A/B |

**Важно:** Авторизация на проведение аудита ≠ результат самого аудита. Вердикт выносит независимый ревьюер/аудитор, а не автономный агент. Никакие внешние approuвы не присваиваются.

---

## 5. Статусы направлений (итоговая таблица)

| Направление | Статус | Основной блокер | Что требуется для завершения |
|---|--------|-----------------|---|
| **AC** | BLOCKED (staging верно, claim-bearing не активировано) | M-1, M-2 (δ), M-3, M-4, G-1, G-2, G-3, G-4 (BLOCKED), G-5 | Owner/methodologist/critic/governance approvals → T-1/T-2 → Confirm A/B → финальный ревью → AC COMPLETED → READY_FOR_AF_OWNER_REVIEW |
| **AD** | VERIFIED (staging only) | AD-5 EXTERNAL AUDIT REQUIRED; production `gate_token.py` TOKEN_VERSION=1 не изменён | D-AD-5 (авторизация аудита) → внешний аудит → APPROVED → AF-2 (деплой) |
| **AE** | VERIFIED (staging verification only) | AE-5 EXTERNAL AUDIT REQUIRED; AE-1…AE-4 не устранены в production (read-only, все 4 дефекта активны) | D-AE-5 (авторизация аудита) + D-AE-prod (реш. о production fix) → внешний аудит → AF-2 (деплой) |
| **AF** | NOT STARTED | Гейт на завершение AC + AD + AE | AC COMPLETED + AD full + AE full → AF-1 → AF-2 (Owner) → AF-3 (критик) → AF-4 (деплой) → AF-5 (governance) |

---

## 6. Тестовые результаты (проверено реальными запусками, 01.12.2026)

| Suite | Файл | Count | Passed | Failed | Статус |
|-------|------|-------|--------|--------|--------|
| AC | `test_runner_common_remediation.py` | 19 | 19 | 0 | PASS |
| AC | `test_confirmatory_runner_remediation.py` | 5 | 5 | 0 | PASS |
| AC | `test_parallel_runner_remediation.py` | 5 | 5 | 0 | PASS |
| AC | `test_parallel_architecture.py` (non-pytest `check()`) | 69 | 69 | 0 | PASS |
| AD | `test_security_positive.py` | 8 | 8 | 0 | PASS |
| AD | `test_security_negative.py` | 14 | 14 | 0 | PASS |
| AD | `test_security_lifecycle.py` | 6 | 6 | 0 | PASS |
| AD | Joint session (3 файла, 1 процесс) | 28 | 28 | 0 | PASS |
| AE | `test_accounting.py` | 18 | 18 | 0 | PASS |
| **Итого pytest** | | **75** | **75** | **0** | **PASS** |
| **Итого non-pytest** | | **69** | **69** | **0** | **PASS** |

pytest cases и non-pytest checks НЕ склеиваются в единый показатель.

---

## 7. Источники истины (единичные версии)

| Компонент | Путь | Версия / Хэш | Статус |
|---|---|---|---|
| Preregistration v1.4.0-AC11 (FROZEN) | `AC11_INDEPENDENT_REVIEW_SUPPLEMENT_20261201\06_beta_010_claim_boundary\AC11_PREREGISTRATION_V1_4_0_AC11.md` | SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | FROZEN |
| Release lock | `AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_RELEASE_LOCK.json` | Ссылается на RC3-DRAFT (VERSION MISMATCH — открытый вопрос D13) | Требует re-pinning после M-4 |
| AD staging `gate_security.py` | `research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AD\code\gate_security.py` | SHA-256 `ccb70ebeb650ebfd1a7e4db241554acb54cab5dd1f766705d986ecd2f82202d3` | STAGING VERIFIED |
| AD `conftest.py` | `...AD\tests\conftest.py` | SHA-256 `76d7e6fbf151569d6a4c5861ea77463cb2a91f956fe43a0a27942c5e2a348b3f` | STAGING VERIFIED |
| Production `gate_token.py` | `research_platform/experiment_engine/gate_token.py` | TOKEN_VERSION=1, UNCHANGED, read-only | PRODUCTION UNREMEDIATED |
| Production `engine.py` | `research_platform/portfolio_accounting/engine.py` | `commission_rate=0.0` default (строки 197, 277), нет InstrumentRegistry, `cost_model_limitations` не enforced | PRODUCTION UNREMEDIATED (AE-1…AE-4 активны) |
| Production `benchmark.py` | `research_platform/portfolio_accounting/benchmark.py` | Нет параметра комиссии, cost-free buy_and_hold | PRODUCTION UNREMEDIATED (AE-2) |
| STOP файл | `user_data/autonomous_stop.txt` | `STOP` | Неизменён |
| Research Status | `exploratory_only_state.json` | `PAUSED`, `confirmatory_status=BLOCKED` | Неизменён |

---

## 8. Краткий критический путь (после получения всех approvals)

```
M-1 → M-2 (δ, если B/C) → M-3 → M-4 → T-1 (код) → T-2 (Gate) →
G-1 (пререгистрация + δ) → G-2 (критик APPROVED) → G-3 (внешний timestamp) →
G-4 (реальный Gate ALLOW) → G-5 (снятие PAUSED) → Confirm A/B →
Финальная независимая проверка → AC COMPLETED → READY_FOR_AF_OWNER_REVIEW →
AF-1 → AF-2 (Owner) → AF-3 (критик) → AF-4 (деплой) → AF-5 (governance)
```

Параллельные треки (без зависимости от AC): AD-5 внешний аудит, AE-5 внешний аудит, подготовка AF evidence inventory (уже готова).

---

## 9. Ограничения (неизменяемые)

- `autonomous_stop.txt = STOP` — не модифицируется
- `data_acquisition_stop.txt = STOP` — не модифицируется
- Research Status = PAUSED — не изменяется автономным агентом
- Production `research_platform/` — READ-ONLY, никаких изменений
- Protected Holdout — закрыт, не доступен
- Нет реальных/demo/paper ордеров, нет API-ключей, нет commit/push/merge
- Никаких Confirmatory A/B без G-4 + G-5
- Никаких внешних approuвов, не выданных реальным ревьюером/аудитором

---

**Подготовлено:** 01.12.2026, автономным координатором HYBRID 3.0.  
**Все инж. подготовительные работы завершены в staging; production read-only, не изменено.**  
**Владелец может ответить на все решения в таблице §1 в одном согласовании.**
