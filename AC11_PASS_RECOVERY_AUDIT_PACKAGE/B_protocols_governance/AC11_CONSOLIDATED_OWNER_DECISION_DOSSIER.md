# AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER

**HYBRID 3.0 — Фаза AC-11 (CI Confirmatory Validation).**
**Консолидированный пакет для принятия владельцем только тех решений, которые действительно остаются открытыми и препятствуют корректному завершению AC-11.**

---

## 0. Контрольная информация пакета

| Поле | Значение |
|------|----------|
| Назначение | Единый документальный этап. Принятие решений владельцем; НЕ реализация, НЕ вычисления, НЕ изменение кода/документов |
| Дата составления | 01.12.2026 |
| Режим проекта | EXPLORATORY_ONLY; Research Status = PAUSED; `user_data/autonomous_stop.txt` = STOP; holdout закрыт; confirmatory не запускался |
| Что НЕ делалось в рамках этого этапа | Не менялся source code, не менялась preregistration, не менялся Owner Decision Log, не менялись Experiment Gate / HoldoutGuard / STOP / Research Status / seed registry, не запускались эксперименты / Monte Carlo / Validation / Confirmatory, не генерировались семена, не выдавались owner approval / critic signoff, не было commit/push/merge |
| Где создан | Отдельные документальные файлы вне исходных файлов проекта (каталог `D:\ft_userdata\`) |
| Статус пакета | Готов к чтению владельцем; не утверждает никаких решений от имени владельца |

---

## 1. Executive summary

AC-11 находится в состоянии **BLOCKED**. Ни одна CI-coverage ячейка не является creditable для claim-bearing вывода.

**Что установлено как факт (первичные источники):**
- Owner decisions **D1–D9** приняты владельцем 2026-11-29 и зафиксированы в `AC11_OWNER_DECISIONS_LOG.md` (записи D1–D9) и `AC11_PREREGISTRATION_V1_4_0_AC11.md` (§4 D3, §16 COMPLETED, §17 changelog)._SHA-256 v1.4.0-AC11: `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` (FROZEN, OWNER-APPROVED, NOT CRITIC-APPROVED, NOT EXECUTION-AUTHORIZED).
- **D1 (RC2 canonical)** — код RC2 подтверждён как canonical; RC4 (v1.4.1-RC4-DRAFT, ветка `ac11-rc4-remediation`, коммит `6d2c5fdae1082f7ff7fab622ccbce373ea2e1093`, 30.11.2026) — **неутверждённая draft-реализация**, не canonical.
- **D2 (v1.4.0-AC11 preregistration)** — FROZEN, владелец утвердил; критик НЕ approuved; выполнение НЕ авторизовано.
- **D3 (Reading B)** — AC-N12 / AC-P10 документированные блокеры, покрытие не вычисляется. Принято, не требует повторного решения.
- **D5 (блокеры subsampling + AC-N12/P10)** — документированы как genuine blockers, не превращаются в общий waiver.
- **Не закрыто и блокирует завершение:**
  - critic signoff = PENDING (D9 / D8 в remediation numeration);
  - `can_run_confirmatory = NOT ALLOW`; Research Status = PAUSED; `autonomous_stop.txt` = STOP;
  - эквивалентностный маржин **δ не выбран** (S-01 / DEFECT-023 — ложное принятие под фиксированной MC-полосой не контролируется);
  - точный состав claim-bearing семьи **F не установлен** (|F| = 633 — только кандидат по фактической матрице RC4, не утверждён владельцем);
  - RC1/RC2/RC4 версии кода, preregistration, release lock, source manifest **не выровнены** (нет согласованного release bundle);
  - внешний trusted timestamp не получен;
  - точные A/B/C/D положительных DGPs, C (AC-P10), применимость методов к положительным DGPs — не установлены (владелец / независимый методолог).

**Главный незакрытый вопрос (S-01 / DEFECT-023):** фиксированная MC-полоса — это правило failure-to-reject, оно НЕ контролирует false acceptance. Рабочий пример: при истинном покрытии p = 0,895 против номинала 90% (n_rep = 10 000) вероятность>false acceptance для одной ячейки на уровне 90% ≈ 61,06% (точно: P(8942 ≤ X ≤ 9058 | X ~ Binomial(10000, 0.895)) = 0,61057). Для claim-bearing утверждения необходимо либо (A) descriptive-only, либо (B) TOST с пререгистрированным δ + FWER-контроль над F, либо (C) одновременные доверительные полосы. **δ не имеет научного обоснования в существующих документах (Multiple Testing Policy §4.3: "No such margin exists") — выбор δ — обязательное owner decision с независимой методологической обоснованностью.**

**Объём 608 не доказан:** полная матрица 608 = 304 (Series A) + 304 (Series B) восстановлена на первичных документах, но claim-bearing подмножество F не определено; 29 исключённых задач (304 − 275) — EXCLUSION NOT VERIFIED; точные A/B/C/D не сходятся (A+B+C+D = 195 ≠ 238/серию; A = 198,5 — не целое). 608 не следует объявить обязательным без утверждения состава F и фильтрации β₁=0.10 (report-only).

**Нельзя начинать до утверждения дизайна:** новые вычисления, семена, изменения кода/preregistration, генерация approval-ов, коммиты.

---

## 2. Уже принятые решения D1–D9

Источник первичный: `AC11_OWNER_DECISIONS_LOG.md` (`D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` и дубликат `...\01_PREREGISTRATION\AC11_OWNER_DECISIONS_LOG.md`), дата 2026-11-29, SHA-256 лога `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595`. Дублируются в v1.4.0-AC11 (§4, §16, §17) и `AC11_OWNER_DECISION_MEMO.md` (D3', SHA `2453965797064611A81B2414485AE40990E2A30C8A24E39D9A2A1E500A3588A8`).

| ID | Текст решения (формулировка) | Дата | Первичный источник и строки | Статус | Область действия | Разрешает | НЕ разрешает |
|----|------------------------------|------|-----------------------------|--------|------------------|-----------|--------------|
| **D1** | Код RC2 (`AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`) назначен единственным canonical AC-11 кодом; остальные версии архивированы read-only (не удалять). SHA-256 ZIP RC2 `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c`; hash манифеста кода `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`. | 2026-11-29 | Owner Decisions Log Entry D1 (строки 19–35); v1.4.0-AC11 §17 (строка 328: "Code version ... RC2 ... D1 — OWNER DECISION") | **DONE** (RC2 designated) | Все confirmatory расчёты, checkpoint/resume provenance, источник исполнимого кода | Единый источник истины для кода; устранение двусмысленности версий | Любой другой код (RC1, RC4) как источник confirmatory расчётов; RC4 как canonical |
| **D2** | v1.4.0-AC11 становится новой прoséктивной нормативной preregistration, заменяя v1.3.0-AC11 для будущего confirmatory эксперимента. | 2026-11-29 | Entry D2 (строки 39–55); v1.4.0-AC11 §0, §18 (версионирование); SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | **FROZEN + OWNER-APPROVED**, но NOT CRITIC-APPROVED, NOT EXECUTION-AUTHORIZED | Будущий confirmatory Series A (seed 555774268) + Series B (seed 2026112704) | Нормативное управление confirmatory до изменений | Изменения после sight confirmatory результатов; confirmatory без critic signoff / governance |
| **D3** | Reading B: AC-N12 и AC-P10 — документированные статистические блокеры (все методы SIZE_INVALID / METHOD_INAPPLICABLE), покрытие не вычисляется, AC-11 может завершиться с задокументированным блоком, не форсируя PASS. | 2026-11-29 | Entry D3 (строки 58–73); v1.4.0-AC11 §4 (строки 129–141); §5.3 | **DONE (Reading B)** | Область CI coverage §12; статус COMPLETED с блокерами | COMPLETED с документированными блокаторами (subsamping, AC-N12/AC-P10) | Принуждение любого метода к PASS на AC-N12/AC-P10; претензия на вседгпное покрытие |
| **D4** | Набор из 12 методов (v1.3.0-AC11 / rc2): 9 bootstrap/wild-bootstrap/subsampling + 3 HAC (hac_fixed_lag, hac_andrews, hac_prewhiten); sieve не реализован. | 2026-11-29 | Entry D4 (строки 76–90); v1.4.0-AC11 §2 эл.6, §17 (строка 325) | **DONE (12 методов)** | Состав методов confirmatory | 12-методный статистически conectный набор | Возврат к 17-методному набору; добавление методов без обоснования |
| **D5** | Subsamping-семейство и AC-N12/AC-P10 документированы как genuine blockers с доказательствами; COMPLETED ≠ unconditional PASS; честный отчёт FAIL. | 2026-11-29 | Entry D5 (строки 93–107); v1.4.0-AC11 §5.2–5.3, §16 эл.8 | **DONE** | Документирование блокеров; не блокирует COMPLETED | Документированный блок без блокирования COMPLETED | Per-cell execution waiver; отказ от per-cell CI; классификация каждого subsampling элемента отдельно |
| **D6** | Семена: 2026112703 — CONSUMED (26/304 Series A под v1.1.1-AC11, b=7, без comp_seed), повторное использование запрещено; 2026112704 — RESERVED, UNUSED для Series B; новый Series A seed **555774268** (OS crypto `secrets.randbelow(2^31-2)+1`, collision-free, derive_dgp_seed/comp_seed independence проверены). | 2026-11-29 | Entry D6 (строки 110–129); v1.4.0-AC11 §2 эл.14, §11, §12 | **DONE** | Серия A + серия B seeding | Новый независимый Series A seed + резерв Series B | Повтор 2026112703; result-shopping несколькими семенами |
| **D7** | SHA-256 кода (манифест) и SHA-256 preregistration зафиксированы до вычислений; манифест кода согласован с `code\SHA256_MANIFEST.json` (8 executable модулей; make_manifest.py исключён). | 2026-11-29 | Entry D7 (строки 133–147); v1.4.0-AC11 §14; `AC11_SOURCE_MANIFEST_SHA256.json` hash `28913cf6…` | **IN PROGRESS / DONE** (hash записан) | SHA-256 фиксация кода и preregistration | fail-closed provenance валидация | Confirmatory без записанных хешей |
| **D8** | Confirmatory execution разрешён УСЛОВНО — только после выполнения ВСЕХ нормативных/технических/гарантийных предусловий (Research Status lifted from PAUSED, `autonomous_stop.txt` addressed, `can_run_confirmatory = ALLOW`, critic signoff = APPROVED, preregistration SHA-256, canonical код RC2, seed allocation). | 2026-11-29 | Entry D8 (строки 151–164); v1.4.0-AC11 §20 | **DONE (условно)** | Путь к confirmatory A+B | Выполнение после всех предусловий | Автономный запуск агентом; обход Experiment Gate |
| **D9** | Independent critic signoff = APPROVE обязателен перед confirmatory; самоподпись запрещена; статус PENDING до внешнего подписания. | 2026-11-29 | Entry D9 (строки 168–183); v1.4.0-AC11 §20 | **PENDING** (внешний критик) | Experiment Gate ALLOW path | Подписание только независимым критиком | Self-approval; подражание независимому аудитору |

**Гарантийные предусловия (все должны выполняться перед confirmatory):** Canonical код RC2 — DONE; Preregistration v1.4.0-AC11 FROZEN + SHA-256 — DONE (SHA записан); AC-N12/P10 Reading B — DONE; Method set 12 — DONE; Документированные блокеры — DONE; Seed allocation — DONE; SHA-256 — DONE (записан); Confirmatory authorization — DONE (условно); Critic signoff — **PENDING**; Research Status lifted from PAUSED — **NOT DONE**; `can_run_confirmatory = ALLOW` — **NOT DONE**; `autonomous_stop.txt` addressed — **NOT DONE**.

---

## 3. Классификация дефектов и решений (A / B / C / D)

### Категория A — Уже решено владельцем, но не реализовано в коде

| # | Вопрос | Что решено владельцем | Что не реализовано в коде | Первичный источник |
|---|--------|----------------------|---------------------------|--------------------|
| A-1 | Применимость методов к положительным DGPs (точные A/B/C/D) | Документированы ограничения §5 (subsamping, AC-N12/P10); Reading B | Код не детализирует применимость методов к каждому positive DGP × эффект; 43–61 ячейки/серию METHOD APPLICABILITY NOT SPECIFIED; арифметика не сходится | v1.4.0-AC11 §5, §6; Owner Decision Request D1/D3 |
| A-2 | Выравнивание версий кода/preregistration (RC1/RC2/RC4) | D1: RC2 canonical | На диске три версии кода претендуют на canonicity; release lock RC4 привязан к RC4-DRAFT (663BE968…), а verify_preregistration_identity требует v1.4.0-AC11 (F79AFAF6…) — оба уровня не могут пройти одновременно для одного файла | AC11_OWNER_DECISION_PACKAGE §3.6; Unabhängiger Abschlussbericht §1.5 |
| A-3 | External trusted timestamp (M-01) | Решение о способе (TSA или waiver) остаётся за владельцем | Локальный `AC11_TIMESTAMP_PROOF.md` только; external TSA/OpenTimestamps не получен | v1.4.0-AC11 §14; Unabhängiger Abschlussbericht §1 |
| A-4 | Critic signoff = APPROVED | D9 требует независимый APPROVED | Внутренний ревью вернул NOT APPROVED; внешний критик не назначен / не подписал | Owner Decisions Log D9; Experiment Gate `can_run_confirmatory` BLOCK |

### Категория B — Решено и реализовано, требует подтверждения / правильной классификации

| # | Вопрос | Решено и реализовано | Требует подтверждения / классификации |
|---|--------|---------------------|---------------------------------------|
| B-1 | RC2 canonical (D1) | Код RC2 выделен, ZIP SHA-256 и манифест записаны, тесты манифеста пройдены | Наличие RC4 как "фактического runner" создаёт неясность canonicity; необходимо закрепить RC2 как единственную canonical версию в согласованном release bundle |
| B-2 | v1.4.0-AC11 FROZEN (D2) | Документ FROZEN, SHA-256 фиксирован, owner-approved | Не critic-approved, не execution-authorized; если владелец выберет новую версию (v1.4.1-RCx), требуется отдельное owner approval + critic re-review + новая фиксация SHA-256 |
| B-3 | Reading B (D3) | Принята, зафиксирована в логе, мемо, prereg §4 | Не требует нового решения; требуется только не смешивать с D-5 (capability matrix, детекция/Type I error) — разные области |
| B-4 | Subsamping blocker (D5) | Документирован как genuine blocker, не входит в обязательный перечень §16 эл.1 | Не превращать в общий waiver для остальных coverage requirements; per-cell классификация требует отдельного owner решения (D4) |
| B-5 | Seed allocation (D6) | 555774268 (Series A) + 2026112704 (Series B) зафиксированы в prereg §2 эл.14 / §11 | Семена не использованы confirmatory; fresh status сохранён; D12 (generation) в remediation numeration — execution разрешение, не owner décision |
| B-6 | validation A/B (Type I/power/multiple testing) | Завершены, VERIFIED_VALID, 42 per-DGP файла × 2 серии, clean-room 128/128 | Нельзя автоматически переносить на CI-coverage acceptance family; Holm-Bonferroni v1.1.0-FIXED §13 относится к detection family, применимость к CI-coverage family not established |

### Категория C — Действительно требует нового owner decision (только эти выводятся владельцу)

| # | Вопрос | Почему требуется решение владельца | Кто ещё участвует |
|---|--------|-----------------------------------|-------------------|
| C-1 | **Режим S-01:** descriptive-only (Вариант A) vs claim-bearing TOST+FWER (Вариант B) vs simultaneous bands (Вариант C) | Масштаб, исключения, допустимый риск — компетенция владельца; статистика не подменяет это решение | Независимый статистический методолог |
| C-2 | **Эквиваленстный маржин δ** (для Варианта B/C) | Числовое значение и научное обоснование не существуют в документах ("No such margin exists"); не может быть выведено из результатов | Независимый статистический методолог |
| C-3 | **Процедура multiplicity control над F** (Holm-Bonferroni или обоснованная альтернатива / одновременные полосы) | Не устанавливается молча; требует проспективного объявления | Независимый методолог + владелец |
| C-4 | **Точный состав claim-bearing семьи F** (какие DGП, методы, уровни; исключение β₁=0.10 report-only; AC-N12/P10) | Определяет |F| и любой claim-bearing расчёт; сейчас NOT VERIFIED | Независимый методолог |
| C-5 | **Финальная версия preregistration** (v1.4.1-AC11 vs RC1/RC3/RC4) | ВерсияPending; без утверждённой версии нельзя зафиксировать SHA-256 и timestamp | Владелец |
| C-6 | **Утверждение новой versioned preregistration** для confirmatory | Черновик C79FFA имеет UNRESOLVED секции, не готов к critic review | Владелец + critic |
| C-7 | **Назначение независимого критика** | Без критика signoff невозможен | Владелец / governance |
| C-8 | **can_run_confirmatory = ALLOW** | Допустимый риск, авторизация; только после critic APPROVED + все предусловия | Владелец (authorised governance) |
| C-9 | **Снятие Research Status с PAUSED** | Последний шаг перед confirmatory | Владелец + критик + governance |
| C-10 | **External trusted timestamp или owner waiver с documented residual risk** | M-01 отсутствует; выбор за владельцем | Владелец |

### Категория D — Технический дефект, исправим без изменения утверждённого протокола

| # | Дефект | Как исправить (без изменения протокола) | Статус |
|---|--------|----------------------------------------|--------|
| D-1 | `_file_inventory.csv` self-hash (циклическая ссылка: файл содержит свой SHA-256 и размер) | Не записывать собственный хеш внутрь того же файла; использовать **внешний контрольный manifest** для проверки целостности | Документировано как известная особенность |
| D-2 | RC4 release lock привязан к RC4-DRAFT (663BE968…), а verify_preregistration_identity требует v1.4.0-AC11 (F79AFAF6…) | Выровнять release lock и sidecar под утверждённую preregistration (RC2 + v1.4.0-AC11) при создании согласованного release bundle | PENDING (D13) |
| D-3 | `family_size_m=12` — число методов, а не |F|; использование как размера семейства F неверно | Пересчитать |F| после определения состава семьи; не использовать 12 для multiplicity control над F | NOT ESTABLISHED |
| D-4 | Код включает β₁=0.10 задачи в claim-bearing матрицу без report-only флага (prereg §2 эл.5 декларирует report-only) | Добавить флаг report-only в DGP_SIZE_VALID_CI / task manifest; исключить β₁=0.10 из claim-bearing вычислений | PENDING (M-4/M-5) |
| D-5 | `multiplicity_method="none"` в CONFIG + Phase A проверки advisory-only → fail-open | Установить явную процедуру multiplicity control после утверждения дизайна | PENDING |

**Разграничение D3 vs D-5 (важно):** D3 (Reading B, AC-N12/AC-P10, CI coverage §12) ≠ D-5 (capability matrix, детекция/Type I error, Validation A/B). Смешивание недопустимо.

**Замечание по идентификации дефектов:** в задаче вопрос обозначен как "S-01 / DEFECT-004". В материалах AC-11: **S-01 ↔ DEFECT-023** (multiple testing, ложное принятие, MC-полоса, эквиваленстный маржин δ — OPEN). **DEFECT-004** — отдельный уже исправленный дефект длины блока (block_len=11, p=1/11, subsampling b=floor(300^(1/3))=6, v1.4.0-AC11 §2 эл.8, Defect Ledger строка 31). Субстантивное описание в задаче (TOST, FWER, Holm, δ) относится к DEFECT-023/S-01.

---

## 4. Главный незакрытый вопрос — S-01 / DEFECT-023 (формализация и варианты)

### 4.1 Точная формализация проблемы

**Оцениваемый параметр:** фактическая вероятность покрытия доверительного интервала
\[
\hat p = \frac{\text{covered}}{\text{total}} = \frac{\text{covered}}{n_{\text{rep}}}, \quad n_{\text{rep}} = 10\,000
\]
для каждой ячейки (method × DGP × confidence level), против истинного β₁ данного DGP. Невалидные CI (NaN/Inf границы, lo > hi) считаются non-covered (в знаменатель включаются).

**Номинальные уровни:** 90%, 95%, 99%. Фиксированные MC-полосы (неокруглённые, код `stats_ac_ci.py` `_mc_ci_coverage`):
- 90%: [0,89412, 0,90588] (целые covered = 8942…9058)
- 95%: [0,9457, 0,9543]
- 99%: [0,9880, 0,9920]
Табличные округлённые значения ([0,8941, 0,9059] и т.д.) в коде не используются.

**Одна статистическая проверка = одна ячейка (m × d × ℓ).** Правило приёма: observed coverage ∈ фиксированной MC-полосе на уровне ℓ — это **failure-to-reject** H₀: p = nominal, НЕ доказательство p = nominal.

**Пара (method, DGP) passing:** все три уровня (90/95/99) попадают в свои полосы (v1.4.0-AC11 §16, Multiple Testing Policy §6).

**Семейное утверждение (claim-bearing):** HAC family AND bootstrap family AND wild-bootstrap family each have ≥1 passing method×DGP combination (все три уровня) на size-valid DGPs. Конъюнкция между тремя семействами, дизъюнкция внутри каждого.

### 4.2 Риск false acceptance (непринято игнорировать)

Фиксированная полоса контролирует ложное ОТВЕРЖЕНИЕ (~5% на ячейку, z=1,96), но НИЧЕГО не говорит о ложном ПРИНЯТИИ.

**Рабочий пример (одна ячейка, уровень 90%):** при истинном p = 0,895 (отклонение 0,5 п.п. от номинала 0,900):
\[
P(8942 \le X \le 9058 \mid X \sim \text{Binomial}(10000,\;0,895)) = 0,61057 \approx 61,06\%.
\]
Это ≈61,06% для **одной ячейки на одном уровне**, НЕ family-wise вероятность, НЕ вероятность для всего семейства F. Точная family-wise false-acceptance вероятность **не идентифицируема** из имеющихся данных (нет предположения независимости уровней/методов/DGП; не считать как 1−(1−p)^m без обоснованной共享 модели). Статус: **NOT QUANTIFIED — DEPENDENCE STRUCTURE REQUIRED**.

### 4.3 Три варианта решения (код не реализовывать, δ не выбирать)

| | Вариант A — Descriptive-only | Вариант B — TOST + FWER над F | Вариант C — Simultaneous confidence bands |
|---|---|---|---|
| **Научная гипотеза** | Нет формальной H₀/H₁ для claim; дескриптивное сравнение p̂ vs фиксированная полоса | H₀: \|p − nominal\| ≥ δ (не эквивалентны); H₁: \|p − nominal\| < δ (эквивалентны в пределах δ) на каждую ячейку F | Семейное H₀: существует ≥1 ячейка с \|p − nominal\| ≥ δ; H₁: для всех ячеек F \|p − nominal\| < δ |
| **Утверждение в итоге** | Только описательное: "X из Y ячеек в полосе"; никакого claim-bearing вывода о валидности покрытия | Claim-bearing: покрытие эквивалентно номиналу в пределах δ с контролируемой false acceptance | Claim-bearing: одновременная эквивалентность всех ячеек F в пределах δ с family-wise контролем |
| **Параметры заранее** | δ не требуется (полоса — не эквиваленстный маржин) | Пререгистрированное δ (научное обоснование); точное F; процедура FWER (например, Holm-Bonferroni) prospektivно | Пререгистрированное δ; точное F; метод одновременных полос (аналитический/бूटstrап), обоснованный и пререгистрированный; учёт зависимости ячеек |
| **Существующие результаты, используемые** | 275 задач Variant A (825 covered/total), диагностические флаги, Clopper-Pearson — как входные данные / описательная отчётность | Диагностические covered/total как входные данные для TOST; confirmatory — заново с fresh семенами (555774268 / 2026112704) | Диагностические покрытия как пилот; confirmatory — заново |
| **Новые вычисления** | Не требуются (текущие диагностические результаты достаточны для descritiva отчёта) | Новый confirmatory запуск с TOST процедурой для всех ячеек F; FWER коррекция; фильтрация β₁=0.10 | Новый confirmatory запуск с одновременными полосами |
| **Контроль false acceptance** | Не контролируется (и не требуется — claim не делается) | Контролируется: TOST на уровне ячейки (α) + FWER над всей семьёй F (вероятность ≥1 ложного принятия ≤ α) | Контролируется family-wise через одновременные полосы (без отдельного Holm поверх TOST) |
| **Множественность** | Неприменима (нет inferential решений); multiplicity_method="none" корректен в этом режиме | Контролируется явно через FWER процедуру над F; не 적용 к трём уровням внутри кандидата как к отдельным Families без обоснования | Контролируется одновременными полосами family-wise по построению |
| **Ограничения / риски** | Не поддерживает claim-bearing вывод; не может послужить основанием AC-11 COMPLETED (prereg §16 требует claim-bearing); не устраняет DEFECT-023 как методологический блокер для claim-bearing режима | Требует δ (owner decision); Änderung preregistration; новый код (TOST модуль, Family definition объект, валидация в Gate); повторный critic review; при малом δ и n_rep=10 000 мощность может быть недостаточной | Требует δ (owner decision); новый код одновременных полос (не реализовано); сложнее в обосновании и ревью; при сильной зависимости ячеек полосы широки → снижение мощности |
| **Формальный amend preregistration** | Не требуется (критерий не меняется), но требуется owner decision принять остаточный риск | Требуется (новый criterion, δ, процедура) | Требуется (новый criterion, δ, процедура) |
| **Повторный critic review** | Да (критик подтверждает приемлемость остаточного риска) | Да | Да |

**Почему недопустима простая замена "none" → "holm" без рефрейминга:** Holm-Bonferroni контролирует FWER для решений об отвержении (Validation A/B detection family, v1.1.0-FIXED §13). Применение к тестах fixed band без рефрейминга в TOST не контролирует false acceptance: неотвержение H₀: p = nominal при попадании в полосу остаётся неконтролированным по false acceptance независимо от Holm-коррекции. Применимость к AC-11 CI-coverage acceptance family **not established and not silently imported** (Multiple Testing Policy §3.1, prereg §10).

**Рекомендация (не решение):** claim-bearing утверждение требует контроля family-wise false acceptance при заранее утверждённом δ и определённом семействе F — обеспечивают Вариант B (TOST + явный FWER control над F) или Вариант C (simultaneous inference). Вариант B проще в реализации и обосновании; Вариант C статистически валиден как альтернатива. Выбор между A (diagnostic-only) и claim-bearing маршрутом — компетенция владельца.

### 4.4 Обязательная проверка логики F (структура claim)

**Структура claim (уточнение, не автоматическое принятие формулировки аудитора F = method × DGP × confidence level):**

1. Один кандидат = сочетание method × DGP.
2. Внутри кандидата должны выполняться условия на **всех трёх** confidence levels: 90%, 95%, 99%.
3. Выбирается один или несколько passing candidates.
4. Итоговое утверждение требует выполнения условий для **HAC, bootstrap и wild-bootstrap** (конъюнкция между тремя семействами).

**Является ли объединение трёх уровней внутри кандидата intersection-union тестом?** Да, с точки зрения логики: для passing кандидата необходимо и достаточно выполнение условия на каждом из трёх уровней (пересечение трёх событий прохождения). Это intersection внутри кандидата. Но само по себе оно не контролирует false acceptance (fixed band — failure-to-reject на каждом уровне).

**Должна ли multiplicity correction применяться:**
- к трём уровням внутри кандидата — **не 자동но**; уровни внутри кандидата forman intersection rule, не múltiя в смысле отбора лучшего; однако при claim-bearing режиме с TOST каждая ячейка (m×d×ℓ) — отдельная проверка, и family-wise риск растёт с числом ячеек.
- к множеству кандидатов внутри одной method family — **да**, если делается claim-bearing утверждение "≥1 passing в famille" (дизъюнктивное правило внутри familie увеличивает вероятность хотя бы одного ложного прохождения).
- между HAC, bootstrap и wild-bootstrap — конъюнкция между familleй; family-wise риск учитывается на уровне всего утверждения.
- ко всему семейству F одновременно — **да** для claim-bearing режима (FWER над всей F).

**Нулевая и альтернативная гипотезы (claim-bearing, Вариант B):**
- H₀: существует ячейка (m,d,ℓ) ∈ F с \|p_{m,d} − nominal_ℓ\| ≥ δ (не эквивалентна)
- H₁: для всех ячеек (m,d,ℓ) ∈ F \|p_{m,d} − nominal_ℓ\| < δ (эквивалентны в пределах δ)
- Логическое правило принятия: отвергнуть H₀ (утвердить эквивалентность) только если каждая ячейка проходит TOST на уровне α с FWER-коррекцией над F.
- Риск false acceptance: контролируется family-wise ≤ α при условии корректного δ и процедуры.

**Если процедура не доказана — обозначить NOT ESTABLISHED.** Holm на 633 отдельных уровнях **не является автоматически правильной процедурой** (633 — только кандидатный размер по фактической матрице RC4, не утверждённый |F|; не доказано, что 633 — правильный объём; не доказано, что Holm applicable к failure-to-reject без рефрейминга).

### 4.5 Решение по δ

δ должен иметь **самостоятельное научное обоснование**, связанное с допустимым отклонением фактического покрытия от номинального.

**Не использовать:**
- ширину Monte Carlo screening band;
- значения, подобранные по Variant A;
- значения, оптимизированные под уже полученные результаты;
- произвольное округление.

**Статус:** в существующих материалах научного обоснования δ нет (Multiple Testing Policy §4.3: "No such margin exists in v1.1.0-FIXED / v1.3.0-AC11 / v1.4.0-AC11"; RC4 DRAFT §10.2: "δ is NOT chosen by this document and NOT fitted to any existing results").

**Owner decision request (конкретный):** Владельцу необходимо утвердить числовое значение δ (например, 0,005 / 0,01 / 0,02 — конкретное значение не выбирается этим документом) с содержательным обоснованием (почему именно это значение приемлемо для целей AC-11: экономический/методологический смысл отклонения покрытия, сравнимость с шириной MC-полосы, практические последствия для downstream вывода, прецеденты в литературе) и зафиксировать δ проспективно в preregistration (поправка или новый раздел) до запуска confirmatory. Без δ: TOST невозможен, формальный контроль false acceptance невозможен, claim-bearing утверждение невозможно, S-01 остаётся OPEN блоком.

---

## 5. Точная область claims и вычислительная матрица — реестр открытых вопросов

| # | Вопрос | Что можно установить из имеющихся источников | Что остаётся NOT VERIFIED | Кто решает |
|---|--------|--------------------------------------------|---------------------------|------------|
| M-1 | Применимость методов к каждому DGP (отрицательные и положительные) | Отрицательные DGPs детализированы (54 mandatory + 3 D3 + 9 subsampling = 66/серию); DGP_SIZE_VALID_CI код известен | Применимость методов к каждому positive DGP × эффект не детализирована; 43–61 ячеек/серию METHOD APPLICABILITY NOT SPECIFIED | Независимый методолог (D1), затем владелец (классификация ячеек) |
| M-2 | Положительные DGPs: точные A, B, C, D | A_specified=129, B=21, C=18, D=27 указано частично; сумма = 195 ≠ 238/серию; A=198,5 — не целое (арифметика не сходится) | Точные A/B/C/D; точное C (AC-P10: гипотеза 1 → 9 ячеек/серию, гипотеза 2 → 18; не разрешено первичными источниками) | Независимый методолог + владелец (D3 amendment) |
| M-3 | β₁=0.10 report-only | prereg §2 эл.5 декларирует exploratory (report only) | Флаг report-only не реализован в коде/manifest; β₁=0.10 включены в claim-bearing матрицу без флага | Владелец (M-5) + техническая правка |
| M-4 | AC-N12 и AC-P10 по Reading B | D3 подтверждена; все методы SIZE_INVALID/METHOD_INAPPLICABLE; покрытие не вычисляется | Никакое — Reading B установлена, не требует пересмотра | — (уже решено, не повторять) |
| M-5 | Subsamping по D5 | Документирован genuine blocker, не выполнима при n=300, не в §16 эл.1 | Per-cell классификация требует отдельного owner решения (D4) только если владелец пожелает | Владелец (D4) |
| M-6 | Series A и Series B | confirm_A=555774268 (fresh), confirm_B=2026112704 (reserved, unused); 26 старых неcreditable | Оба семени не использованы confirmatory; fresh status сохранён | — (D6 решено, D12 — execution) |
| M-7 | Обязательные confidence levels | 90% / 95% / 99% (все три должны быть в полосе для passing пары) | Никакое — установлено prereg §2 эл.11 | — |
| M-8 | Точный task manifest и его hash | Variant A: task_manifest_hash `959504f0…`, 275 задач; полный 304-task standalone manifest не найден | Standalone 304-task файл отсутствует; 29 исключённых задач — EXCLUSION NOT VERIFIED; task-level сравнение 304 vs 275 невозможно | Техническая ремедиация (не owner décision) |
| M-9 | |F| (размер claim-bearing семьи) | Кандидат: 211 claim-bearing задач (без β₁=0.10) × 3 уровня = **633 ячеек** по фактической матрице RC4; **не утверждённое |F|** | Окончательное |F| — NOT VERIFIED до определения состава кандидатов, применимости методов и логики итогового утверждения | Независимый методолог (M-4) |

**Что НЕ делать:** не выдумывать 29 исторических задач; не объявлять 608 новых вычислений обязательными; не назначать F=633 заранее без проверки состава кандидатов и логики утверждения; не включать уже принятые решения (D3 Reading B, D5 блокеры) в список новых вопросов владельцу без конкретного обоснования необходимости пересмотра.

---

## 6. Рекомендуемая последовательность дальнейших действий (без преждевременных шагов)

1. **Документально закрыть нерешённые вопросы статистического дизайна** — режим S-01 (A/B/C), δ с научным обоснованием, процедуру multiplicity control, точный состав claim-bearing семьи F (независимый методолог + владелец).
2. **Получить owner approval новой версии протокола**, если текущая v1.4.0-AC11 должна быть изменена (новая versioned preregistration после разрешения unresolved секций C79FFA).
3. **Исправить код и тесты** в соответствии с утверждённой спецификацией (флаг report-only β₁=0.10, выравнивание release lock/версий, multiplicity control модуль, Family definition объект, валидация в Gate).
4. **Сформировать согласованный source manifest, release lock и task manifest** (единый canonical release bundle RC2 + v1.4.0-AC11 или новая утверждённая версия; исходный пакет не пересобирать без необходимости, не изменять).
5. **Получить независимую проверку изменений и методологии** (внешний критик, repeat review; self-audit).
6. **Только после выполнения всех условий** — рассматривать confirmatory authorization и seed allocation (can_run_confirmatory = ALLOW, Research Status lifted from PAUSED, fresh семена).
7. **Только после отдельного явного разрешения** — запускать новые вычисления (Confirmatory A + B).

**Не в текущий пакет:** снятие STOP / PAUSED / NOT ALLOW как действие к немедленному выполнению; выделение новых семян; создание новой записи D12; выдача owner approval или critic signoff; commit/push/merge.

**External trusted timestamp:** обязательное требование только если прямо предусмотрено действующими governance-документами; иначе — дополнительное усиление provenance (вариант owner: TSA/OpenTimestamps или явный waiver с documented residual risk).

---

## 7. Что сохраняется неизменным (инварианты этапа)

- source code — не менять;
- preregistration — не менять;
- Owner Decision Log — не менять;
- Experiment Gate — не менять;
- HoldoutGuard — не менять;
- STOP (`user_data/autonomous_stop.txt`) — не менять;
- Research Status (PAUSED) — не менять;
- seed registry — не менять;
- эксперименты / Monte Carlo / Validation / Confirmatory — не запускать;
- генерация семян — не выполнять;
- выдача owner approval / critic signoff — не выполнять;
- commit / push / merge — не делать.

---

## 8. Точные ссылки на первичные источники, строки и SHA-256

| # | Документ | Путь | Ключевое содержимое | SHA-256 |
|---|----------|------|---------------------|---------|
| 1 | Owner Decisions Log (D1–D9) | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md` (дубликат `...\01_PREREGISTRATION\AC11_OWNER_DECISIONS_LOG.md`) | Записи D1–D9, дата 2026-11-29, гарантийные предусловия | `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595` |
| 2 | Owner Decision Memo (D3') | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_OWNER_DECISION_MEMO.md` | Reading B unchanged confirmation | `2453965797064611A81B2414485AE40990E2A30C8A24E39D9A2A1E500A3588A8` |
| 3 | Preregistration v1.4.0-AC11 | `D:\ft_userdata\AC11_REVIEW_HANDOFF\01_PREREGISTRATION\AC11_PREREGISTRATION_V1_4_0_AC11.md` (§4 Reading B, §5 блокеры, §6 матрица, §12 completion, §14 SHA-256, §16 PASS/FAIL/COMPLETED, §17 changelog, §20 governance) | FROZEN, owner-approved | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| 4 | Preregistration SHA-256 sidecar | `D:\ft_userdata\AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\AC11_PREREGISTRATION_SHA256.txt` | SHA-256 v1.4.0-AC11, v1.3.0-AC11, lock | (в коде `PREREGISTRATION_PINNED_SHA256 = F79AFAF6…`) |
| 5 | Multiple Testing Policy | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_MULTIPLE_TESTING_POLICY.md` | Семейство F, разделение diagnostic/assertion, §3 не done (нет автоматического Holm), §4 false acceptance, §4.3 "No such margin exists" | `C2D4A9C594F8902CCFA53930973BC880341BB10D201A75FCF3BEE11A2EDF5245` |
| 6 | Multiple Testing Open Decision | `D:\ft_userdata\AC11_REVIEW_HANDOFF\04_GOVERNANCE\AC11_MULTIPLE_TESTING_OPEN_DECISION.md` | Варианты A/B/C, δ не выбран, элементы требующие решения владельца/эксперта | `A1F8385AF2C8DFA9B8CC91A3E9716FBECDF3B10EFFF5C839C21D49B0FB15A54A` |
| 7 | S-01 Owner Decision Brief | `D:\ft_userdata\AC11_S01_OWNER_DECISION_BRIEF.md` (§1 формализация, §2 варианты A/B/C, §3 δ, §4 сопоставление, §5 последствия, §6 решения владельца M-1…M-5, T-1…T-3, G-1…G-5) | Рабочий пример false acceptance ≈61,06%; 633 кандидат; family_size_m=17 не валидировано | (в `AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\07_s01_defect_004\`) |
| 8 | Owner Decision Request (13 решений D1–D13) | `D:\ft_userdata\AC11_OWNER_DECISION_REQUEST.md` | Решения владельца vs независимая методологическая детерминация vs техническая ремедиация | `772F86FBF5F889A2818A7B2179E04233C2907AA39DAEB09E1437A0A328946038` |
| 9 | Owner Decision Package | `D:\ft_userdata\AC11_OWNER_DECISION_PACKAGE.md` | D3 Reading B VERIFIED; PW-HAC source located, NOT confirmatory accepted; RC1/RC2/RC4 невыровнены; итоговый статус NOT READY FOR OWNER DECISION | `ECFD62A1FE122939A18E080BD53BA5B5244BD276705BC9ECC5B5EC39C8FC1C15` |
| 10 | Unabhängiger Abschlussbericht (AC-11 Independent Final Methodological Review) | `D:\ft_userdata\AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\00_START_HERE\AC11_INDEPENDENT_FINAL_METHODOLOGICAL_REVIEW.md` | S-01/DEFECT-023 false acceptance; невыравнивание версий (verify_preregistration_identity vs release lock); β₁=0.10 без report-only флага; family_size_m=12; Experiment Gate multiplicity_method="none"; итог NOT APPROVED | `F32668CC2FED5B2F71FD6E082CA18BB9A2D199B6C365078C63928FF64B7BEF9B` |
| 11 | Defect Ledger | `D:\ft_userdata\AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\09_previous_audits\AC11_DEFECT_LEDGER.md` | DEFECT-004 (block length, FIXED); DEFECT-023 (false acceptance, OPEN); DEFECT-001 (AC-N12 removed), DEFECT-015 (manifest stale, fixed in RC2) | `5CC682DD626848E4247DD2224DA61EDD7D63EBF9CFAB1BB13E76F02B3CBE2097` |
| 12 | Source Authority Matrix | `D:\ft_userdata\AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\09_previous_audits\SOURCE_AUTHORITY_MATRIX.md` | 46 артефактов, классы primary/secondary/derived/explanatory, missing evidence | `30753DB4AE2E4348290A52A81380E3CD4675CEFA99CBFE17E06745779016A0B3` |
| 13 | Final Integrity Report | `D:\ft_userdata\AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\09_previous_audits\AC11_FINAL_INTEGRITY_REPORT.md` | Preregistration v1.4.1-RC3-DRAFT SHA `92ce9ada…`; v1.4.0-AC11 SHA `f79afaf6…` unchanged; 9 executable modules; timestamp NOT OBTAINED | `0FFB080B69ABD0D816CA6F6C7C17B665EF310CBCF26B8451993EAC8537866F92` |
| 14 | Математический аудит архива C06 | `D:\ft_userdata\ac11_c06_audit\zip_identity.json` | Пример внешнего contrôle манифеста ZIP (members с пофайловыми SHA-256) — модель для решения self-hash `_file_inventory.csv` | — |
| 15 | Git репозиторий AC-11 evidence | `D:\ft_userdata\GITHUB` (ветка `ac11-rc4-remediation`, коммит `6d2c5fdae1082f7ff7fab622ccbce373ea2e1093`, 30.11.2026, "RC4: Align parallel runner code_version with release lock"; также `remotes/origin/ac11-rc4-remediation`) | Подтверждён: коммит rc4-remediation существует и доступен через GitHub-источник (не только локальную папку); RC4 — DRAFT, не canonical | — |
| 16 | Архив аудита _v2 | `D:\ft_userdata\AC11_CLAUDE_REVIEW_HANDOFF_20261201_v2.zip` | Фактический ZIP, SHA-256 `BC48BF6BA7E22EC30178D3508D564EAD4BCB0A40901F42F4BBBED332EC2A55DB`, размер 1 250 698 байт; содержимое байт-в-байт идентично извлечённой папке v1 (210/210 файлов идентичные SHA-256, структура идентична) | `BC48BF6BA7E22EC30178D3508D564EAD4BCB0A40901F42F4BBBED332EC2A55DB` |
| 17 | Архив аудита _v1 | `D:\ft_userdata\AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1.zip` | **Отсутствует на диске** (упоминается только по имени в MANIFEST.md; заявленный OpenCode SHA-256 `769FCE0FF507B5F67BF7FDAB2D0CE6C29F478FF5554B251470137D1D708572FE` не совпадает с v2.zip и не верифицируем, так как v1.zip отсутствует) | Nicht vorhanden / не верифицируемо |
| 18 | `_file_inventory.csv` (self-hash) | `D:\ft_userdata\AC11_CLAUDE_REVIEW_HANDOFF_20261201_v1\00_START_HERE\_file_inventory.csv` | Содержит строку для самого себя (размер 48 900, SHA `E17A0F96C44A2F247D7683427F897E62FD8EA90D7586088A6D5A89E5DF140613`) — циклическая/самореференциальная запись; фактический размер файла внутри v2.zip 49 490 байт; нельзя решить записью собственного хеша внутрь того же файла — использовать внешний контрольный manifest | `E17A0F96C44A2F247D7683427F897E62FD8EA90D7586088A6D5A89E5DF140613` (как заявлено внутри файла, self-referential) |

---

## 9. Разделение фактов, выводов, предложений и неизвестного

### Факты (VERIFIED по первичным источникам)
1. D1–D9 приняты 2026-11-29, зафиксированы в Owner Decisions Log и v1.4.0-AC11.
2. v1.4.0-AC11 FROZEN, OWNER-APPROVED, SHA-256 `F79AFAF6…`; NOT CRITIC-APPROVED, NOT EXECUTION-AUTHORIZED.
3. RC2 canonical за код (D1); RC4 — DRAFT, не canonical (коммит `6d2c5fd…` существует на ветке `ac11-rc4-remediation`, локально и в `remotes/origin/`).
4. Reading B (D3) и блокеры subsampling (D5) установлены; не требуют повторного решения.
5. Семена: 2026112703 CONSUMED; 2026112704 RESERVED; Series A = 555774268 (D6).
6. CI coverage §12 не вычислена creditable для bootstrap/wild-bootstrap/subsampling; Validation A/B (Type I/power/multiple testing) VERIFIED_VALID.
7. v1.zip отсутствует; v2.zip присутствует с SHA `BC48BF…`; содержимое v1-папки и v2.zip байт-в-байт идентичны (210/210).
8. `_file_inventory.csv` — self-referential (self-hash) запись; не решается записью собственного хеша внутрь файла.
9. 家族 F: кандидат 633 ячеек (211 задач × 3 уровня) по фактической матрице RC4 — не утверждённое |F|.
10. СТАТУС: Research Status PAUSED, `can_run_confirmatory` NOT ALLOW, critic signoff PENDING, `autonomous_stop.txt` STOP.

### Выводы (конCLUSIONS, обоснованные фактами)
1. RC4 не является нормативно утверждённой версией для confirmatory execution.
2. S-01 / DEFECT-023 (fixed MC band = failure-to-reject, не контролирует false acceptance; рабочий пример ≈61,06% для одной ячейки) — открытый методологический блокер для claim-bearing режима.
3. δ не имеет научного обоснования в существующих документах — выбор δ — обязательное owner decision.
4. |F| = 633 не доказан; 608 не следует объявлять обязательным без утверждения состава F.
5. Остаточная family-wise false-acceptance вероятность не идентифицируема без модели зависимости (NOT QUANTIFIED).
6. Holm на 633 уровнях не является автоматически правильной процедурой.

### Предложения (PROPOSALS, право выбора сохраняется за владельцем)
1. Владелец выбирает режим S-01: (A) descriptive-only, (B) TOST + FWER, (C) simultaneous bands.
2. При выборе B/C: утвердить δ с научным обоснованием; пререгистрировать процедуру; реализовать код; repeat critic review; только потом confirmatory.
3. При выборе A: признать, что claim-bearing AC-11 COMPLETED недостижим в текущем протоколе; статус ограничится DIAGNOSTIC_RUN_COMPLETED.
4. Создать согласованный release bundle (RC2 + v1.4.0-AC11 или новая утверждённая версия) с выровненными SHA-256.
5. Получить external trusted timestamp (TSA/OpenTimestamps) или оформить owner waiver с documented residual risk.
6. Назначить независимого критика для repeat review после разрешения unresolved секций.

### Неизвестное (NOT VERIFIED / UNKNOWN)
1. Точное |F| после фильтрации report-only эффектов — не может быть установлено без отдельного подсчёта.
2. Точные A/B/C/D положительных DGPs; точное C (AC-P10) — не разрешено первичными источниками.
3. Применимость методов к каждому positive DGP × эффект — 43–61 ячеек/серию NOT SPECIFIED.
4. 29 исключённых задач (304 − 275) — EXCLUSION NOT VERIFIED; standalone 304-task manifest не найден.
5. Остаточная family-wise false-acceptance вероятность — NOT QUANTIFIED (требуется модель зависимости; симуляции не запускались и не планируются этим документом).
6. Заявленный OpenCode SHA-256 `769FCE…` — не верифицируем (v1.zip отсутствует; v2.zip имеет другой хеш).
7. Точное научное обоснование δ — отсутствует в материалах.

---

## Итоговая таблица вопросов владельцу

| Вопрос | Статус | Кто должен решать | Блокирует что |
|--------|--------|-------------------|---------------|
| Режим S-01: descriptive-only (A) vs claim-bearing TOST+FWER (B) vs simultaneous bands (C) | НЕ РЕШЕНО (открыто) | Владелец + независимый статистический методолог | Любое claim-bearing выполнение; family-wise контроль; любой claim PASS; AC-11 COMPLETED в claim-bearing смысле |
| Эквиваленстный маржин δ (научное обоснование + числовое значение) | НЕ РЕШЕНО; обоснование отсутствует в документах | Владелец + независимый статистический методолог | Варианты B/C (TOST без δ невозможен) |
| Процедура multiplicity control над F (Holm-Bonferroni или обоснованная альтернатива / одновременные полосы) | НЕ РЕШЕНО; не устанавливается молча | Независимый методолог + владелец | Варианты B/C |
| Точный состав claim-bearing семьи F (DGП, методы, уровни; исключение β₁=0.10 report-only) | NOT VERIFIED (кандидат 633 не утверждён) | Независимый методолог (состав), владелец (утверждение) | Подсчёт |F|; любой claim-bearing расчёт |
| Финальная версия preregistration (v1.4.1-AC11 vs RC1/RC3/RC4) | VERSION PENDING | Владелец | Фиксация SHA-256 и timestamp; repeat critic review |
| Утверждение новой versioned preregistration (C79FFA после разрешения unresolved секций) | PENDING; UNRESOLVED секции | Владелец + критик | Confirmatory выполнение |
| Назначение независимого критика | PENDING | Владелец / governance | Critic signoff; confirmatory заблокирован |
| Critic signoff = APPROVED | PENDING (не Approved) | Независимый критик | `can_run_confirmatory = ALLOW`; confirmatory |
| `can_run_confirmatory = ALLOW` | NOT DONE (NOT ALLOW) | Владелец (authorised governance) после critic APPROVED | Confirmatory execution |
| Снятие Research Status с PAUSED | NOT DONE (PAUSED) | Владелец + критик + governance | Confirmatory execution |
| External trusted timestamp (TSA/OpenTimestamps) или owner waiver с documented residual risk | NOT OBTAINED | Владелец | Pre-results fixation; confirmatory запуск |
| Выравнивание версий кода/preregistration/release lock (RC1/RC2/RC4; canonical RC2) | НЕ выровнено | Владелец + governance | Единый release bundle; provenance fail-closed на resume |

**Примечание:** Уже принятые решения D1–D9 (в т.ч. D3 Reading B, D5 блокеры, D6 семена, D1 RC2 canonical) **не выводятся** на повторное решение владельцу — их область действия не изменяется. Выше перечислены только действительно новые/открытые вопросы.

---

*Конец основного документа. Сопутствующие файлы: `OWNER_DECISION_MATRIX.csv`, `STATISTICAL_DESIGN_OPTIONS.md`, `SOURCE_AUTHORITY_MATRIX.csv`, `OPEN_QUESTIONS_AND_EVIDENCE.md`.*
