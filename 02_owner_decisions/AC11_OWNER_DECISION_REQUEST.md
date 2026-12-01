# HYBRID 3.0 — AC-11: ЗАПРОС РЕШЕНИЯ ВЛАДЕЛЬЦА (FINAL AC-11 OWNER DECISION REQUEST)

**Дата:** 01.12.2026  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop-файлы = STOP  
**Read-only по отношению к проекту:** Да. Существующие документы не изменялись.  AC11_OWNER_DECISION_REQUEST
**Разрешено создать только:** `D:\ft_userdata\AC11_OWNER_DECISION_REQUEST.md`  
**Статус документа:** Финальный запрос решений владельца; не является аудитом, не авторизует выполнение.

---

## 0. Исполнительное резюме

Матрица AC-11 из 608 исходных ячеек восстановлена на основе первичных документов. Отрицательные DGPs полностью детализированы (54 mandatory + 3 D3 + 9 subsampling = 66/серию). Положительные DGPs детализированы частично: 43–61 cells/серию имеют статус **METHOD APPLICABILITY NOT SPECIFIED**; точные значения A, B, C, D не установлены; переменная C (AC-P10) не верифицирована; DEFECT-023 / S-01 (multiple testing, эквивалентный маржин δ) остаётся ОТКРЫТЫМ обязательным методологическим блоком.

Владельцу требуются решения только там, где компетенция принадлежит владельцу (масштаб, исключения, нормативные изменения, допустимый риск). Научная применимость методов определяется независимым методологом, а не владельцем голосованием. Никакие эксперименты, вычисления, семена или изменения кода/preregistration не выполняются этим документом.

---

## 1. Исходные материалы и хеши

| # | Файл | SHA-256 | Назначение |
|---|------|---------|------------|
| 1 | `AC11_STAGE1_REMEDIATION_REPORT.md` | `56B6C8B694672902D173ADC7B1BADCCDD9591B8182D7EC767093A4EB8F0D1732` | Отчёт по девяти замечаниям независимого критика (Этап 1) |
| 2 | `AC11_STAGE1_CELL_LEVEL_MATRIX.csv` | `535C67F1B63B454AA47AF8C45D92464A5D96EE38E685A02EAA33F086C47E72A7` | Полная cell-level реконструкция матрицы (608 ячеек, единый grain) |
| 3 | `AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md` | `C79FFA65849B534B2787DCC9AD53A453239F50DE7C370E3DF4D14E81A024F5A4` | Remediated draft preregistration с UNRESOLVED секциями |
| 4 | `AC11_MATRIX_RECONSTRUCTION_REPORT.md` | `2fd6b0f9aa6a6a92f481efcebf6c360f5ae82d66cd0203e86109b6346aaa61e4` | Отчёт о реконструкции матрицы и исправлении preregistration (раздел 9 — 13 owner decisions) |
| 5 | `AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md` | (первичный источник ревью) | Независимый методологический отчёт ревью Stage 1 — вердикт NOT APPROVED |

Реконструкция матрицы не повторяется. Исследования не запускаются.

---

## 2. Статус review artifact (раздел 4 задачи)

Фиксируются статусы разных файлов отдельно; статусы не смешиваются.

### 2.1 Старый hash D594 не найден в рабочем каталоге

Хеш `D59428C032D725D1A12D6EF91E4B50F86603D5A8B4AD2DBFBF6B1AEE0431FC6D` (ранее сообщённый / эталонный) **не найден** в рабочем каталоге `D:\ft_userdata`:
- Файла `AC11_PATH_A_PREREGISTRATION_DRAFT.md` с hash D594... не существует;
- Любого файла с именем, содержащим "PREREGISTRATION_DRAFT", кроме текущей версии (60 353 байта) не найдено;
- Резервной копии или предыдущей версии этого документа с размером 46 475 байт не найдено;
- Потенциальные предыдущие версии (`research_staging\HYBRID_PHASE_AC_CLOSURE_20261125\...`, `research_staging\HYBRID_PHASE_AC_OWNER_DECISIONS_20261125\...`, RC-версии v1.4.1-RC1/RC3/RC4) — отдельные документы, не предыдущие версии Path A draft.
- Репозиторий `D:\ft_userdata` не является git-репозиторием; git-история недоступна.

**Вывод:** Diff между прежней и текущей версией выполнить невозможно. Версия происхождения не установлена → `VERSION PROVENANCE NOT VERIFIED` для связи D594 → текущий файл.

### 2.2 C5E2 был фактическим файлом предыдущего review

Фактический файл на диске `AC11_PATH_A_PREREGISTRATION_DRAFT.md`:
- SHA-256: `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`;
- Размер: 60 353 байта;
- Дата изменения: 01.12.2026 15:07:38.

Независимый критик проверял **именно этот файл** (hash C5E2...), что подтверждается handoff и таблицей раздела 1 ревью. Hash D594... представляет собой hash суперседированной предыдущей версии черновика и является **устаревшей ссылкой (stale reference)**, а не неопределённостью идентичности. Старую версию не восстанавливать; исторические документы не менять.

### 2.3 Новая Stage 1 remediated draft — SHA-256 C79FFA...

Файл `AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md`:
- SHA-256: `C79FFA65849B534B2787DCC9AD53A453239F50DE7C370E3DF4D14E81A024F5A4`;
- Размер: 56 632 байта;
- Статус: `DRAFT / VERSION PENDING / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED / NOT READY FOR INDEPENDENT CRITIC REVIEW`.

**Версия C79FFA ещё не получила отдельного заключения критика.** Она сохраняет **UNRESOLVED секции** (S-01 / DEFECT-023, точное C, breakdown положительных DGPs, per-cell subsampling) и **не является approved preregistration**. Повторный independent critic review требуется после разрешения unresolved секций.

---

## 3. 13 ранее выявленных owner decisions (раздел 9 отчёта о реконструкции матрицы)

Для каждого решения сохранены: ID, исходная формулировка, первичный источник, текущее состояние, допустимые варианты, последствия каждого варианта, рекомендация, что остаётся заблокированным без решения.

Новые вопросы вместо существующих 13 не создаются. Уже принятые решения D3 (Reading B) и D-5 (subsampling family как блокер) не запрашиваются повторно, так как их область действия не изменяется.

### D1 — Применяемость методов к positive DGPs

| Поле | Содержание |
|------|------------|
| **ID** | D1 |
| **Исходная формулировка** | Определить применимость методов CI к каждому positive DGP × эффекту (Computation matrix §2.2 не детализирует применимость методов к положительным DGPs; только агрегированные категории A, B, C, D) |
| **Первичный источник** | Computation matrix §2.2; preregistration draft Приложение A.2; remediation report §2.4.2–2.4.3, §4.2; matrix reconstruction §7.2 |
| **Текущее состояние** | PENDING; 43–61 cells/серию METHOD APPLICABILITY NOT SPECIFIED; без этого арифметика матрицы не сходится (A = 198.5 — не целое число) |
| **Допустимые варианты** | (a) независимый методолог определяет применимость методов к positive DGP × эффект и заполняет breakdown; (b) owner принимает amendment о классификации неуказанных cells (mandatory / blocker / без классификации); (c) оставить нерешённым |
| **Последствия вариантов** | (a) даёт научное основание применимости, но не принимает решение о классификации cells; (b) owner amendment закрывает пробел, но без методологического обоснования рискует быть произвольным; (c) матрица остаётся неполной, confirmatory невозможен |
| **Рекомендация** | Сначала независимый методолог определяет применимость (INDEPENDENT METHODOLOGICAL DETERMINATION), затем owner принимает amendment о классификации неуpecified cells (OWNER DECISION). Владелец не должен голосованием определять научную применимость метода без методологического обоснования |
| **Блокировано без решения** | Точные A/B/C/D; полная cell-level матрица; повторный critic signoff; confirmatory execution |

### D2 — Точное число subsampling DGPs (8 vs 9)

| Поле | Содержание |
|------|------------|
| **ID** | D2 |
| **Исходная формулировка** | Включать ли AC-N10 в subsampling familia (9 DGPs: N1,N2,N3,N4,N5,N7,N9,N10,N11) или оставить 8 (как в preregistration draft Приложение A.1/A.5, где N10 пропущен) |
| **Первичный источник** | Computation matrix §2.1 (включает N10); preregistration draft Приложение A.1/A.5 (пропускает N10 — дефект); Owner Decision Log Entry D5 |
| **Текущее состояние** | RESOLVED (9) за исключением отражения в preregistration draft; дефект пропуска N10 исправлен в cell-level матрице, но не в preregistration draft |
| **Допустимые варианты** | (a) оставить 9 (per computation matrix) — ужерешено; (b) оставить 8 (per draft) — не имеет owner decision, ошибочно |
| **Последствия вариантов** | (a) 18 negative subsampling cells (9/серию) верно классифицированы; (b) недосчёт 2 cells, несоответствие матрицы первичной спецификации |
| **Рекомендация** | Оставить 9 (ужерешено); отразить в preregistration draft (техническая правка Приложений A.1 и A.5) |
| **Блокировано без решения** | Полная cell-level матрица; контрольная сумма 608; повторный critic review |

### D3 — Точные значения A, B, C, D (положительные DGPs)

| Поле | Содержание |
|------|------------|
| **ID** | D3 |
| **Исходная формулировка** | Установить точные числа mandatory (A), subsampling блокеров (B), D3 исключений AC-P10 (C) и описательных cells AC-P9 (D) для положительных DGП так, чтобы A + B + C + D = 238/серию |
| **Первичный источник** | preregistration draft Приложение A.2 (только агрегированные категории, без детализации по методам); remediation report §7.2; matrix reconstruction §7.2–7.4 |
| **Текущее состояние** | PENDING; A_specified=129, B=21, C=18, D=27 указано частично; 43–61 cells/серию не объяснены; контрольная сумма не сходится |
| **Допустимые варианты** | (a) методолог определяет применимость → A/B/C/D вычисляются arithmetically; (b) owner устанавливает значения amendment где первичного основания нет; (c) оставить нерешённым |
| **Последствия вариантов** | (a) научное основание, но возможны остаточные пробелы требующие owner amendment; (b) owner amendment закрывает пробел, но рискует быть произвольным без обоснования; (c) матрица не верифицируется, confirmatory невозможен |
| **Рекомендация** | Методолог сначала определяет применимость (см. D1, раздел 3.A), затем owner устанавливает A/B/C/D amendment для остаточных неуказанных cells |
| **Блокировано без решения** | Полная матрица; critic signoff; confirmatory execution |

### D4 — Обработка каждого subsampling ячейки отдельно

| Поле | Содержание |
|------|------------|
| **ID** | D4 |
| **Исходная формулировка** | Требуется ли отдельная обработка (per-cell execution waiver) каждого subsampling элемента матрицы, или достаточно документирования subsampling семейства как блока |
| **Первичный источник** | preregistration draft §5.2 ("Если owner пожелает потребовать отдельную обработку каждого subsampling элемента матрицы — это требует OWNER DECISION REQUIRED"); Entry D5; remediation report §6 |
| **Текущее состояние** | PENDING; D5 документирует семейство как блокер, но не даёт per-cell waiver; §16 element 8 разрешает документированный блокер без блокирования COMPLETED |
| **Допустимые варианты** | (a) документировать семейство как блокер без per-cell execution (D5 sufficient); (b) owner принимает per-cell waiver amendment; (c) требовать per-cell execution (невозможно при n=300 — statistically invalid) |
| **Последствия вариантов** | (a) COMPLETED возможен с документированным блоком; (b) owner amendment на каждую ячейку; (c) execution невозможен (subsamping SIZE_INVALID при n=300) |
| **Рекомендация** | (a) достаточно документирования семейства (D5); per-cell waiver требует отдельного owner решения только если owner пожелает |
| **Блокировано без решения** | Ясность статуса subsampling cells; completion criterion |

### D5 — Присвоение финальной версии preregistration

| Поле | Содержание |
|------|------------|
| **ID** | D5 |
| **Исходная формулировка** | Присвоить финальный номер версии preregistration (кандидат v1.4.1-AC11 vs существующие v1.4.1-RC1/RC3/RC4) |
| **Первичный источник** | remediation report §18 (versioning); preregistration draft §18 |
| **Текущее состояние** | VERSION PENDING; существует v1.4.1-RC1/RC3/RC4 (NOT FROZEN, NOT APPROVED); нет owner решения о канонизации какой-либо конкретной RC |
| **Допустимые варианты** | (a) утвердить v1.4.1-AC11 как финальную; (b) канонизировать одну из RC; (c) оставить VERSION PENDING |
| **Последствия вариантов** | (a) чёткая версия для фиксации SHA-256 и timestamp; (b) неопределённость версий; (c) нельзя зафиксировать hash/timestamp, confirmatory невозможен |
| **Рекомендация** | Утвердить v1.4.1-AC11 после разрешения D1, D3, S-01 |
| **Блокировано без решения** | preregistration SHA-256 fixation; external timestamp; повторный critic review |

### D6 — Утверждение новой versioned preregistration

| Поле | Содержание |
|------|------------|
| **ID** | D6 |
| **Исходная формулировка** | Утвердить новую versioned preregistration (`AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md`, SHA-256 C79FFA...) для confirmatory execution |
| **Первичный источник** | remediation report §6; preregistration draft §0, §20 |
| **Текущее состояние** | PENDING; draft имеет UNRESOLVED секции, статус NOT READY FOR INDEPENDENT CRITIC REVIEW |
| **Допустимые варианты** | (a) утвердить после разрешения unresolved секций и повторного critic review; (b) не утверждать — остаётся DRAFT |
| **Последствия вариантов** | (a) основа для critic signoff и confirmatory; (b) выполнение невозможно |
| **Рекомендация** | Утвердить только после D1, D3, S-01, повторного critic review |
| **Блокировано без решения** | Critic signoff; can_run_confirmatory; снятие Research Status PAUSED |

### D7 — Назначение независимого критика

| Поле | Содержание |
|------|------------|
| **ID** | D7 |
| **Исходная формулировка** | Назначить независимого критика для повторного ревью (D9' требует independent re-review) |
| **Первичный источник** | remediation report §9 (замечание 7); Owner Decision Log D9' |
| **Текущее состояние** | PENDING |
| **Допустимые варианты** | (a) назначить независимого критика; (b) не назначать — signoff невозможен |
| **Последствия вариантов** | (a) путь к APPROVED signoff; (b) confirmatory заблокирован |
| **Рекомендация** | Назначить критика после устранения unresolved секций в C79FFA |
| **Блокировано без решения** | Critic signoff; confirmatory execution |

### D8 — Получение critic signoff = APPROVED

| Поле | Содержание |
|------|------------|
| **ID** | D8 |
| **Исходная формулировка** | Получить независимый critic signoff = APPROVED перед confirmatory execution |
| **Первичный источник** | remediation report §9 (замечание 8); preregistration §20; critic review §6 |
| **Текущее состояние** | PENDING; текущий вердикт NOT APPROVED касался файла C5E2; новый файл C79FFA ещё не ревьюировался |
| **Допустимые варианты** | (a) получить APPROVED после повторного ревью C79FFA; (b) не получать — выполнение невозможно |
| **Последствия вариантов** | (a) STATISTICAL ACCEPTANCE становится возможным; (b) выполнение заблокировано |
| **Рекомендация** | Повторный critic review C79FFA после разрешения unresolved секций |
| **Блокировано без решения** | can_run_confirmatory; снятие Research Status PAUSED; confirmatory execution |

### D9 — Установка can_run_confirmatory = ALLOW

| Поле | Содержание |
|------|------------|
| **ID** | D9 |
| **Исходная формулировка** | Установить флаг Experiment Gate `can_run_confirmatory = ALLOW` |
| **Первичный источник** | remediation report §9 (замечание 9); preregistration §20 |
| **Текущее состояние** | NOT DONE (NOT ALLOW) |
| **Допустимые варианты** | (a) установить ALLOW после всех предусловий; (b) оставить NOT ALLOW |
| **Последствия вариантов** | (a) выполнение разрешено; (b) выполнение заблокировано |
| **Рекомендация** | Только после critic signoff APPROVED, external timestamp, версии кода, семян |
| **Блокировано без решения** | Confirmatory execution |

### D10 — Снятие Research Status с PAUSED

| Поле | Содержание |
|------|------------|
| **ID** | D10 |
| **Исходная формулировка** | Снять Research Status с PAUSED (владелец + критик + governance) |
| **Первичный источник** | remediation report §9 (замечание 10); preregistration §1, §19 |
| **Текущее состояние** | NOT DONE (PAUSED) |
| **Допустимые варианты** | (a) снять PAUSED после всех предусловий; (b) оставить PAUSED |
| **Последствия вариантов** | (a) путь к выполнению; (b) выполнение заблокировано |
| **Рекомендация** | Последним шагом перед confirmatory execution |
| **Блокировано без решения** | Confirmatory execution |

### D11 — External trusted timestamp на preregistration SHA-256

| Поле | Содержание |
|------|------------|
| **ID** | D11 |
| **Исходная формулировка** | Получить external trusted timestamp (RFC3161 TSA или OpenTimestamps) на SHA-256 preregistration (M-01) |
| **Первичный источник** | remediation report §9 (замечание 11); preregistration §14 (M-01); critic review GOV-06 |
| **Текущее состояние** | NOT OBTAINED; только локальный `AC11_TIMESTAMP_PROOF.md` |
| **Допустимые варианты** | (a) получить external timestamp; (b) owner waiver с зафиксированным residual risk; (c) не получать — воспроизводимость не подтверждена |
| **Последствия вариантов** | (a) pre-results fixation подтверждена; (b) residual risk Accepted owner'ом; (c) confirmatory нельзя начинать |
| **Рекомендация** | Получить external timestamp перед confirmatory execution |
| **Блокировано без решения** | Confirmatory execution |

### D12 — Генерация и фиксация fresh confirmatory семян

| Поле | Содержание |
|------|------------|
| **ID** | D12 |
| **Исходная формулировка** | Сгенерировать и зафиксировать fresh confirmatory семена (confirm_A, confirm_B) |
| **Первичный источник** | remediation report §9 (замечание 12); preregistration §11, §12; confirm_A=555774268 (NEW, fresh), confirm_B=2026112704 (RESERVED, UNUSED) |
| **Текущее состояние** | PENDING; реальные семена не сгенерированы на этапе подготовки |
| **Допустимые варианты** | (a) сгенерировать fresh семена per §11 (OS crypto, до confirmatory); (b) не генерировать — выполнение невозможно |
| **Последствия вариантов** | (a) независимость Series A/B確保на; (b) выполнение невозможно |
| **Рекомендация** | Сгенерировать перед confirmatory, после утверждения preregistration |
| **Блокировано без решения** | Confirmatory execution |

### D13 — Выравнивание код/preregistration версий (RC1/RC2/RC4)

| Поле | Содержание |
|------|------------|
| **ID** | D13 |
| **Исходная формулировка** | Выровнять версии кода (RC1/RC2/RC4) с preregistration (canonical RC2 per D1) |
| **Первичный источник** | remediation report §17 (changelog); critic review GOV-07; preregistration §14 |
| **Текущее состояние** | PENDING; три версии кода претендуют на canonicity; хеши манифестов различаются |
| **Допустимые варианты** | (a) утвердить RC2 как canonical (per D1) и выровнять хеши; (b) оставить невыровненными — provenance fail-closed на resume |
| **Последствия вариантов** | (a) консистентность provenance; (b) checkpoint resume невозможен, выполнение заблокировано |
| **Рекомендация** | Утвердить RC2 как canonical, выровнять version pin и хеши |
| **Блокировано без решения** | Resume; provenance; confirmatory execution |

---

## 4. Строгое разделение ответственности

Каждый вопрос отнесён к одной категории. Владелец не должен голосованием определять научную применимость метода без методологического обоснования.

### OWNER DECISION (масштаб, исключения, нормативные изменения, допустимый риск)

- **D3** — Точные значения A, B, C, D (классификация ячеек матрицы, нормативное изменение preregistration).
- **D4** — Обработка каждого subsampling ячейки отдельно (разрешённое исключение, owner amendment).
- **D5** — Присвоение финальной версии preregistration (нормативное изменение).
- **D6** — Утверждение новой versioned preregistration (принятие нормативного изменения).
- **D9** — Установка `can_run_confirmatory = ALLOW` (допустимый риск, авторизация).
- **D10** — Снятие Research Status с PAUSED (изменение статуса,owner решение о готовности).
- **D11** — External trusted timestamp или owner waiver с зафиксированным residual risk (допустимый риск).

### INDEPENDENT METHODOLOGICAL DETERMINATION (научная применимость, без участия владельца как голосующего)

- **D1** — Применяемость методов CI к positive DGPs (научная применимость методов к DGP структурах; определяется методологом, не владельцем).
- **D8** — Critic signoff = APPROVED (независимый методологический критик определяет обоснованность preregistration; владелец не может сам выдать signoff).

### TECHNICAL REMEDIATION (согласование версий runner, Gate, source manifest, integration tests)

- **D2** — Отражение решённого числа 9 subsampling DGPs в preregistration draft (Приложения A.1, A.5) — техническая правка дефекта пропуска N10.
- **D13** — Выравнивание код/preregistration версий (RC1/RC2/RC4),版本 pin и хеши манифестов — техническая консистентность provenance.

### EXECUTION / GOVERNANCE (отдельное разрешение на seeds, Confirmatory execution, снятие PAUSED, изменение authorization)

- **D7** — Назначение независимого критика (governance действие).
- **D12** — Генерация и фиксация fresh confirmatory семян (execution разрешение).
- **D9**, **D10**, **D11** — operational/governance предусловия confirmatory (флаг Gate, статус PAUSED, timestamp); их субстантивная составляющая —.owner решения D9–D11.

> Примечание: D11 и D12 имеют sia техническую, sia governance составляющую; их категоризация как EXECUTION / GOVERNANCE отражает тот факт, что это предусловия выполнения, а не科学еские или нормативные решения владельца.

---

## 5. Обязательные нерешённые вопросы

### 5.A. Положительные DGP

**Что указано в отчёте:**
- 476 положительных cells (238 на серию × 2 серии) — уровни category rows DGP×effect×series;
- 60 агрегированных категорий CSV (10 DGП × 3 эффекта × 2 серии = 60 строк на уровне DGP×effect×series, без метода);
- индивидуальная применимость методов не установлена (метод × cell breakdown для положительных DGPs NOT VERIFIED / OWNER DECISION REQUIRED).

**Что именно отсутствует:**
1. Перечень методов для каждого positive DGP × эффекта (Computation matrix §2.2 не детализирует; применимость к 긍정 DGPs не enumerated в первичных источниках).
2. Количество mandatory cells (A) для positive DGPs.
3. Количество subsampling блокеров (B) для positive DGPs.
4. Количество D3 исключений (C) для AC-P10 (см. раздел 5.B).
5. Количество описательных cells (D) для AC-P9.
6. Обоснование наследования size-validity от corresponding null DGP (preregistration §6) — гипотеза, не подтверждённая первичными источниками для всех positive DGPs.

**Что требуется от владельца:**
- Владелец не должен произвольно выбирать applicable methods. Это задача независимого методолога.
- Владелец должен решить только: как классифицировать неуказанные cells (mandatory / blocker / без классификации) — owner amendment к preregistration.

**Распределение ответственности:**
- **Независимый методолог:** определяет научную применимость CI methods к positive DGP структурам (включая проверку гипотезы наследования от null DGP).
- **Поиск нормативного основания:** проверяет, является ли preregistration §6 (наследование size-validity) валидным нормативным основанием для классификации positive cells.
- **Owner amendment:** только если после методалогического определения и поиска нормативного основания остаются неуказанные cells без классификации — owner принимает amendment о их классификации.

### 5.B. AC-P10

**Подтверждённое включение AC-P10 в scope D3:**
- D3 Entry D3: "AC-P10, which maps to AC-N12"; v1.4.0-AC11 §4: "AC-P10 структурно идентичен AC-N12 (только β₁ изменён)"; обе серии; CI coverage не вычисляется; все методы SIZE_INVALID или METHOD_INAPPLICABLE.
- Принадлежность AC-P10 к D3 подтверждена; отсутствие пересечения с AC-N12 подтверждено (разные DGPs).

**Неизвестное точное C:**
- C = число ячеек AC-P10 на серию (методы × 3 эффекта). Первичные источники не enumerated, какие именно методы применимы к AC-P10.
- Две гипотезы:
  1. Если AC-P10 следует за AC-N12 (структурная идентичность): применимые методы = hac_prewhiten, DWB_rad, DWB_mam (3 метода) → C = 3 × 3 эффектов = 9 ячеек/серию.
  2. Если AC-P10 наследует от null DGP N10 (per §6): применимые методы к N10 = hac_prewhiten, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling (6 методов) → C = 6 × 3 = 18 ячеек/серию (но тогда subsampling на AC-P10 спорен, т.к. D3 maps к N12, где subsampling не применим).
- Первичные источники не разрешают эту неоднозначность. C не выводится из общей суммы (per ограничение задачи). 54 — это оценки coverage с уровнями, а не ячейки; AC-P10 не считается отдельным набором из 54 ячеек без проверки единицы учёта.

**Неизвестные DGP × method × effect × series mappings:**
- Перечень AC-P10 cells установлен на уровне категорий (AC-P10×0.10/0.20/0.40 × A/B), но не на уровне методов.
- Методы: NOT VERIFIED; Coverage levels: 90/95/99 (атрибут ячейки); Число элементов: C на серию — NOT VERIFIED.

**Последствия неполной классификации для размера обязательной матрицы:**
- C влияет на общую الخلية count; A + B + C + D = 238/серию не может быть верифицировано.
- Арифметика матрицы не сходится: при A_specified=129, B=21, C=18, D=27 сумма = 195 ≠ 238; нехватка 43 cells/серию.
- Контрольная сумма 608 дает A = 198.5 (не целое) — подтверждает, что арифметика не может быть однозначно восстановлена без уточнения A, B, C, D.

**AC-P10 не объявлять полностью исключённым, пока его конкретные ячейки не определены.** Членство в D3 (Reading B) подтверждено, но точное число ячеек C и методы × эффекты остаются NOT VERIFIED / OWNER DECISION REQUIRED.

### 5.C. Subsampling

**Девять отрицательных DGP:** N1, N2, N3, N4, N5, N7, N9, N10, N11 (per Computation matrix §2.1). N6, N8, N12 не применимы к subsampling.

**Включение AC-N10:** VERIFIED per Computation matrix §2.1 (N10 включён в 9 применимых DGPs). Preregistration draft Приложение A.5 ошибочно пропускает N10 — дефект, исправленный в cell-level матрице, но не в preregistration draft.

**Неполнота positive DGP:** положительные subsampling блокеры B (per-cell для positive DGPs) — NOT VERIFIED; Computation matrix §2.2 не детализирует применимость методов к положительным DGPs.

**Различие трёх состояний (не смешивать):**

| Состояние | Применяется к | Статус | Основание |
|-----------|--------------|--------|-----------|
| Statistical invalidity | Subsamping family при n=300 (не обеспечивает покрытие; нет b на всех 3 уровнях; на N6,N8,N12 нет b ни на каком уровне, b=4–30) | VERIFIED | §5.2; v1.4.0-AC11 §5.2 |
| Method inapplicability | N6, N8, N12 (не применимы к subsampling per §2.1) | VERIFIED | §2.1; §5.2 |
| Execution waived by owner | Per-cell waiver для subsampling cells | NOT PROVIDED by D5; OWNER DECISION REQUIRED | preregistration draft §5.2; Entry D5 не даёт per-cell waiver |

**Что именно разрешено D5:**
- Документировать subsampling family как genuine blocker с доказательствами;
- Требование subsampling family (≥1 passing method×DGP на всех 3 уровнях) CANNOT BE MET при n=300;
- Не принуждается к PASS;
- Не входит в обязательный перечень §16 element 1;
- Не блокирует статус COMPLETED (§16 element 8).

**D5 НЕ даёт:**
- Отказа от per-cell CI execution;
- Per-cell execution waiver;
- Классификацию каждого subsampling элемента отдельно (это требует OWNER DECISION REQUIRED).

**Какие дополнительные решения требуются:**
- D4 — отдельная обработка каждого subsampling элемента (owner decision только если owner пожелает);
- Точное значение B для положительных DGPs (методолог + owner amendment);
- Классификация positive subsampling cells.

**Не представлять все 9 DGP как автоматически исключённые из исполнения:** 9 отрицательных DGPs являются документированными блоками (subsamping statistically invalid при n=300), но классификация выполняется на уровне семейства (D5), а не per-cell, если только owner не потребует иного.

### 5.D. DEFECT-023 / S-01

**Сопоставление вариантов A/B/C (per remediation report §5.3, §10):**

#### Вариант A — Сохранить критерий без изменений
- **Методологическое значение:** фиксированная полоса MC CI (n_rep=10 000; 90%=[0.8941,0.9059]; 95%=[0.9457,0.9543]; 99%=[0.9880,0.9920]) — это failure-to-reject правило, не equivalence test. Cell-level PASS = "coverage within pre-registered band", НЕ controlled equivalence claim.
- **Какие claims разрешает:** только descriptive (не claim-bearing валидность); иначе остаётся неконтролируемое false acceptance.
- **Что остаётся недоказанным:** формальный контроль false acceptance; family-wise ошибка первого рода; размер family F (depends on不明 A, B, C, D).
- **Соответствует ли исходной preregistration:** да (критерий не меняется), но требуется owner decision принять остаточный риск неконтролируемого false acceptance.
- **Нужен ли formal amendment:** нет (критерий не меняется).
- **Требуется ли повторное независимое review:** да — critic должен подтвердить приемлемость остаточного риска.

#### Вариант B — Перевести MC bands в descriptive diagnostic
- **Методологическое значение:** per-cell coverage reported как diagnostic; family-level ≥1 rule (HAC И bootstrap И wild-buffer имеют ≥1 passing method×DGP) переформулируется как описательный результат, не как утверждение валидности.
- **Какие claims разрешает:** только descriptive in-band/out-of-band и семейную статистику; нельзя делать claim-bearing вывод о валидности покрытия.
- **Что остаётся недоказанным:** валидность покрытия (claim-bearing); §16 completion criterion меняет смысл (claim-bearing → descriptive).
- **Соответствует ли исходной preregistration:** нет — требуется изменение смысла §16 completion criterion.
- **Нужен ли formal amendment:** да.
- **Требуется ли повторное независимое review:** да.

#### Вариант C — Ввести новый prospective family-wise/equivalence criterion через formal owner-approved amendment
- **Методологическое значение:** TOST с預регистрированным эквивалентным маржином δ и/или явный FWER-контроль (например, Holm-Bonferroni) над family F, объявленный prospektivно после size-validity gating; rejection H₀: |p−nominal| ≥ δ устанавливает эквивалентность с контролируемой ошибкой первого рода family-wise.
- **Какие claims разрешает:** claim-bearing вывод о валидности покрытия в рамках эквивалентного маржина δ с контролируемой ошибкой первого рода family-wise.
- **Что остаётся недоказанным:** пока δ не выбран и процедура не объявлена — ничего не доказано.
- **Соответствует ли исходной preregistration:** нет — новый criterion, δ, процедура (prospective amendment).
- **Нужен ли formal amendment:** да.
- **Требуется ли повторное независимое review:** да.

**Ограничения (соблюдаются строго):**
- Не выбирать решение владельца автоматически.
- Не выдумывать equivalence margin δ (численное значение не придумывается).
- Не добавлять Holm-Bonferroni без научного и нормативного основания (v1.1.0-FIXED §13 применяется к Validation A/B detection family; применимость к AC-11 CI-coverage acceptance family not established and not silently imported per v1.4.0-AC11 §10).

**Распределение ответственности по S-01:**
- Сначала должен разрешить **независимый методолог:** применимость CI methods к positive DGPs (включая размер family F, возможность equivalence / FWER контроля, обоснование δ).
- Затем остаётся за **владельцем:** выбор решения A/B/C, принятие остаточного риска false acceptance (вариант A), утверждение formal amendment (вариант C), допустимый риск.

**Блок:** S-01 / DEFECT-023 остаётся OPEN / НЕРЕШЁННЫМ до owner decision. Без разрешения S-01 итоговый draft не может получить статус READY FOR INDEPENDENT CRITIC REVIEW.

---

## 6. Финальная таблица владельца

| ID | Кто решает | Точный вопрос | Рекомендуемое решение | Последствие отказа |
|----|-----------|---------------|----------------------|---------------------|
| D1 | INDEPENDENT METHODOLOGICAL DETERMINATION (методолог), затем OWNER DECISION (классификация cells) | Применимость методов CI к positive DGP × эффект и классификация неуpecified cells | Методолог определяет применимость; owner принимает amendment о классификации неуpecified cells | Матрица остаётся неполной (43–61 cells/серию NOT SPECIFIED); арифметика не сходится; confirmatory невозможен |
| D2 | TECHNICAL REMEDIATION (ужерешено: 9 DGPs) | Отражение 9 subsampling DGPs (вкл. AC-N10) в preregistration draft | Исправить Приложения A.1, A.5 draft (включить N10) | Недосчёт 2 cells; несоответствие матрицы первичной спецификации |
| D3 | OWNER DECISION | Точные значения A, B, C, D (сумма 238/серию) | Owner устанавливает amendment после методалогического определения применимости | A+B+C+D не верифицируется; матрица не верифицируется; critic signoff невозможен |
| D4 | OWNER DECISION | Отдельная обработка каждого subsampling элемента матрицы | Документировать семейство как блокер (D5 sufficient); per-cell waiver только по отдельному owner решению | Неясность статуса subsampling cells; completion criterion не определён |
| D5 | OWNER DECISION | Финальный номер версии preregistration (v1.4.1-AC11 vs RC) | Утвердить v1.4.1-AC11 после разрешения D1, D3, S-01 | Невозможно зафиксировать SHA-256 и timestamp; repeat critic review невозможен |
| D6 | OWNER DECISION | Утверждение новой versioned preregistration C79FFA | Утвердить после разрешения unresolved секций и повторного critic review | Выполнение невозможно ( draft остаётся NOT READY FOR INDEPENDENT CRITIC REVIEW) |
| D7 | EXECUTION / GOVERNANCE | Назначение независимого критика | Назначить критика после устранения unresolved секций | Critic signoff невозможен; confirmatory заблокирован |
| D8 | INDEPENDENT METHODOLOGICAL DETERMINATION (критик) | Critic signoff = APPROVED | Повторный critic review C79FFA после разрешения unresolved секций | STATISTICAL ACCEPTANCE невозможен; confirmatory заблокирован |
| D9 | EXECUTION / GOVERNANCE (owner авторизация) | Установка can_run_confirmatory = ALLOW | Установить только после critic signoff APPROVED, timestamp, версий кода, семян | Confirmatory execution заблокирован |
| D10 | EXECUTION / GOVERNANCE (owner) | Снятие Research Status с PAUSED | Снять последним шагом перед confirmatory | Confirmatory execution заблокирован |
| D11 | EXECUTION / GOVERNANCE (owner риск) | External trusted timestamp (RFC3161 TSA / OpenTimestamps) или owner waiver | Получить external timestamp перед confirmatory execution | Pre-results fixation не подтверждена; confirmatory нельзя начинать |
| D12 | EXECUTION / GOVERNANCE | Генерация и фиксация fresh confirmatory семян (confirm_A, confirm_B) | Сгенерировать перед confirmatory, после утверждения preregistration (OS crypto, без коллизий) | Confirmatory execution невозможен |
| D13 | TECHNICAL REMEDIATION | Выравнивание код/preregistration версий (RC1/RC2/RC4; canonical RC2 per D1) | Утвердить RC2 как canonical; выровнять version pin и хеши манифестов | Provenance fail-closed на resume; выполнение заблокировано |

---

## 7. Приоритетный маршрут

Этапы выполняются строго последовательно. Не переходить к последующим этапам автоматически.

1. **Решения, которые действительно требуются от владельца** — D3 (A/B/C/D amendment), D4 (per-cell subsampling), D5 (версия preregistration), D6 (утверждение preregistration), D9–D11 (принятие риска, статус, timestamp) — только там, где компетенция принадлежит владельцу.
2. **Независимое методологическое заключение по применимости и S-01** — D1 (применимость методов к positive DGPs), обоснование δ, размер family F, возможность equivalence/FWER контроля; D8 (critic signoff).
3. **Формальное оформление необходимых amendments** — owner amendment к preregistration для неуpecified cells, per-cell subsampling (если требуется), вариант решения S-01 (A/B/C).
4. **Полная cell-level матрица** — доукомплектование breakdown положительных DGPs, точные A/B/C/D, C для AC-P10, классификация всех 608 ячеек.
5. **Новый Stage 1 independent review** — повторный ревью файла C79FFA (SHA-256 C79FFA...) после разрешения всех unresolved секций.
6. **Отдельный Technical Release Review** — версия кода (RC2 canonical), source manifest, интеграционные тесты, хеши, версия preregistration, external timestamp.
7. **Только затем — отдельное решение о Confirmatory execution** — can_run_confirmatory = ALLOW, снятие Research Status PAUSED, fresh семена, запуск Confirmatory A и B.

Каждый этап требует отдельного owner решения; автоматический переход запрещён.

---

## 8. Ограничения

Read-only по отношению к проекту. Разрешено создать только `D:\ft_userdata\AC11_OWNER_DECISION_REQUEST.md`.

Запрещено:
- новые эксперименты;
- Monte Carlo, bootstrap, CI calculations;
- Validation A/B;
- Confirmatory A/B;
- новые семена;
- backtests;
- изменение preregistration;
- изменение кода, Gate, Registry, Ledger;
- изменение STOP, Research Status, HoldoutGuard или protected holdout;
- production changes;
- authorization changes (кроме оформления запроса решений владельцу);
- commit/push.

Не создавать новых аудитов и дополнительных документов. После создания документа остановиться.

**Цель — получить от владельца только те решения, которые действительно находятся в его компетенции, и не подменять методологическую работу административными решениями.**