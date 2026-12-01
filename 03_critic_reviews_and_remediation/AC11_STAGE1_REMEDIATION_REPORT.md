# HYBRID 3.0 — AC-11 ETАП 1: ОТЧЁТ О РЕМЕДИАЦИИ (консолидированное устранение замечаний независимого критика)

**Проект:** HYBRID 3.0 — Phase AC Statistical Remediation & Positive Edge Detection Validation  
**Путь:** Path A — завершение исходной AC-11 (CI coverage confirmatory validation)  
**Объект ревью:** `AC11_PATH_A_PREREGISTRATION_DRAFT.md` (DRAFT / NOT APPROVED)  
**Статус заключения независимого критика (Stage 1):** NOT APPROVED  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop-файлы = STOP  
**Дата отчёта:** 01.12.2026  
**Статус этого документа:** итоговый отчёт ремедиации Этапа 1 (только документирование и анализ; никаких вычислений, кода, семян, изменений Gate/Registry/Ledger/STOP/Research Status не выполнялось)

---

## 0. Исполнительное резюме

Независимый методологический критик вынес вердикт **NOT APPROVED** по девяти замечаниям. Данный отчёт фиксирует Ergebnisse проверки каждого замечания по первичным источникам, проводимые исправления, остающиеся нерешёнными вопросы (требуют решения владельца) и вопросы, относящиеся к Этапу 2 / исполнению (а не к Этапу 1).

**Итоговый статус ремедиации Этапа 1:**  
`STAGE 1 REMEDIATION PARTIAL — OWNER DECISIONS REQUIRED`

Причина: блокирующий методологический дефект S-01 / DEFECT-023 (множественное тестирование, ложное принятие, эквивалентный маржин δ) остаётся нерешённым; точные значения A, B, C (положительные DGPs) и breakdown положительных ячеек матрицы не установлены первичными источниками; матрица верифицирована частично (отрицательные DGП — полностью, положительные — нет). Без разрешения этих вопросов draft не может получить статус READY FOR INDEPENDENT CRITIC REVIEW.

---

## 1. Review artifact — идентификация документа, который проверял критик

### 1.1 Фактический текущий SHA-256 (измерено повторно)

| Параметр | Значение |
|----------|----------|
| Файл | `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md` |
| SHA-256 (фактический, измерено `Get-FileHash`) | `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` |
| Размер файла | 60 353 байта |
| Дата изменения (LastWriteTime) | 01.12.2026 15:07:38 |
| Дата создания | 01.12.2026 14:59:56 |

### 1.2 Две версии hash и их история

| Hash | Версия | Источник | Соответствует текущему файлу? |
|------|--------|----------|-------------------------------|
| `D59428C032D725D1A12D6EF91E4B50F86603D5A8B4AD2DBFBF6B1AEE0431FC6D` | Предыдущая (суперседированная версия черновика) | Указана критиком как "эталон/ожидаемое" и в задаче как "ранее сообщённый" | **НЕТ** — не совпадает |
| `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` | Текущая версия черновика на диске | Фактический SHA-256, измерено повторно; совпадает с handoff и с измерением критика | **ДА** |

История появления: `D59428C0…` — hash более ранней версии черновика preregistration (версия, существовавшая до текущей). Текущий файл на диске — версия с hash `C5E2F722…` (60 353 байта vs 46 475 байта у предыдущей; разница ~14 КБ исключает объяснение различием только концов строк — это различное содержимое).

### 1.3 Какой hash указан в последнем handoff

Handoff (`AC11_INDEPENDENT_CRITIC_HANDOFF.md`, разделы 2.1–2.2, 5.1) однозначно идентифицируетレビруемый документ по **фактическому** hash:

- Раздел 2.1: "Полный SHA-256 (фактический) = `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`".
- Раздел 2.2: "Ранее сообщённый hash `D59428C0…` не идентифицирует файл ... в его текущем состоянии. Фактический SHA-256: `C5E2F722…`."
- Раздел 5.1: файл `AC11_PATH_A_PREREGISTRATION_DRAFT.md`, SHA-256 `C5E2F722…`, размер 60 353 байта.

### 1.4 Какой именно файл и hash проверял независимый критик

Критик проверял **фактический файл на диске** `AC11_PATH_A_PREREGISTRATION_DRAFT.md` с hash **`C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`** (размер 60 353 байта). Это подтверждается таблицей раздела 1 ревью (фактическое значение = `C5E2F722…`) и handoff.

### 1.5 Был ли в задание критику оставлен устаревший ссылочный hash D594

**Да.** В задании/ре뷰 критика hash `D59428C0…` представлен как "эталон/ожидаемое" значение, хотя к моменту ревью текущий файл на диске имеет hash `C5E2F722…`. Handoff явно фиксирует, что `D59428C0…` не идентифицирует текущий файл, и предписывает критику использовать фактический hash `C5E2F722…`.

### 1.6 Классификация замечания 1

Замечание 1 классифицируется как **устаревшая ссылка (stale reference)**, а не как неопределённость идентичности, потому что:
- handoff идентифицируетレビруемый документ по `C5E2F722…`;
- критик проверял именно `C5E2F722…` (фактический файл на диске);
- `D59428C0…` — hash суперседированной предыдущей версии черновика.

**Конкретный review artifact (фиксируется для повторного ревью):**  
`D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md`, SHA-256 `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5`, 60 353 байта.

**Исправление:** замечание 1 устранено — идентичность артефакта подтверждена (`C5E2F722…`), `D59428C0…` признана устаревшей ссылкой. Старую версию не восстанавливать, исторические документы не менять (per ограничения задачи).

Статус замечания 1: **РЕШЕНО (устаревшая ссылка)**.

---

## 2. Полная cell-level reconstruction (единица учёта и матрица 608)

### 2.1 Исходный grain матрицы (однозначно установлен)

Число **608** в оригинальной спецификации соответствует единице учёта **matrix cell = method × DGP×effect × series**, **без** уровней доверия:

- 304 ячейки Series A + 304 ячейки Series B = 608 ячеек.
- Каждая ячейка оценивается на 3 уровнях доверия (90/95/99) → 1824 оценки coverage (608 × 3).
- 1 ячейка = 1 computation job (одно вычисление, issuing 3 coverage evaluations).
- Исторические 26 некредитуемых вычислений (b=7, seed 2026112703) **не вычитаются** из 608; все 608 вычисляются заново с b=6 и fresh семенами.

Первичное обоснование: preregistration draft Приложение A ("Общее правило: каждая исходная ячейка (method × DGP × series) имеет ровно одну классификацию. Итого: 608 ячеек = 304 (Series A) + 304 (Series B); 1824 оценки coverage (608 × 3 уровня)"), §2 el.1 (42 DGP×effect ячейки: 12 отрицательных + 10 положительных × 3 эффекта), §2 el.19 (две серии), §16 el.1.

### 2.2 Дефект классификации (подтверждён)

Критик верно установил смешение единиц учёта в классификационной таблице:
- Итого 608 — в единицах "ячеек" (без уровней) ✓
- Подкатегории AC-N12 (18), AC-P10 (54), subsamping (54) — в единицах "оценок coverage" (с уровнями, ×3) ✗

Правильный подсчёт в единицах ячеек (без уровней):
- AC-N12 исключения (D3): 3 метода × 2 серии = **6 ячеек** (не 18; 18 — это оценки с уровнями)
- AC-P10 исключения (D3): C методов × 3 эффекта × 2 серии = 2×C ячеек (54 — это оценки с уровнями при C=9; C не верифицировано, см. раздел 3)
- Subsamping блокеры (отриц. ДГП): 9 ДГП × 2 серии = **18 ячеек** (не 54; 54 — оценки с уровнями). Чёрновик/App. A.5 указали 8 ДГП (пропущен N10) — дефект, исправлен в матрице (см. раздел 4)
- Mandatory (без уровней): 608 − 6 − 2×C − 18 − (положительные блокеры+описательные) — не сходится с 482 без уточнения A, B, C, D (см. раздел 3, арифметическое противоречие)

### 2.3 Полная таблица на одном согласованном уровне учёта

Создана: `D:\ft_userdata\AC11_STAGE1_CELL_LEVEL_MATRIX.csv`.

- **Grain:** одна строка = одна исходная единица (matrix cell). Для отрицательных ДГП — grain method × DGP × series (полная перечисление, 132 строки). Для положительных ДГП — grain DGP×effect × series (60 строк), т.к. применимость методов к положительным ДГП не enumerated в первичных источниках (метод × cell breakdown не установлен → NOT VERIFIED / OWNER DECISION REQUIRED).
- **Уровни доверия (90/95/99)** — атрибут ячейки, а не отдельные строки (3 coverage evaluations на ячейку). Число матричных элементов не смешано с числом coverage observations.
- **Каждый исходный элемент встречается ровно один раз** в итоговой классификации.
- Каждый элемент имеет: unique ID, Series A/B, DGP, DGP structure, CI method, coverage levels, число computation jobs, applicability, mandatory/excluded/blocker статус, точное нормативное основание, primary evidence.

### 2.4 Контрольная сумма 608

| Категория | Ячеек (обе серии) | Основание |
|-----------|-------------------|-----------|
| Отрицательные ДГП (fully enumerated, verified) | 132 | 66 на серию × 2 серии |
| — mandatory | 108 | 54 на серию |
| — D3-исключения (AC-N12) | 6 | 3 на серию |
| — D5-блокеры subsamping (отриц., incl. N10) | 18 | 9 на серию |
| Положительные ДГП (DGP×effect×series category rows, method applicability NOT VERIFIED) | 476 (238 на серию) | 304 − 66 = 238 на серию |
| **Итого матрицы** | **608** | 304 × 2 серии |

Разбивка положительных на A (mandatory), B (subsamping блокеры), C (AC-P10 D3), D (AC-P9 описательно) — **NOT VERIFIED / OWNER DECISION REQUIRED** (первичные источники не enumerated методы × положительные ДГП; контрольная сумма A+B+C+D=238/серию не расходится с控制ной суммой 608, но индивидуальные значения не установлены).

Статус замечания 2: **ЧАСТИЧНО РЕШЕНО** — grain установлен, матрица построена, отрицательные ДГП верифицированы полностью, положительные — NOT VERIFIED / OWNER DECISION REQUIRED.

---

## 3. AC-P10 и неизвестное C

### 3.1 Происхождение переменной C и первичный документ

C = число ячеек AC-P10 на серию (методы × 3 эффекта). Первичные документы, относящиеся к AC-P10:

- **Owner Decision Log Entry D3** (`AC11_INDEPENDENT_CRITIC_REVIEW_BUNDLE\02_PREREGISTRATION_GOVERNANCE\AC11_OWNER_DECISIONS_LOG.md`): "Confirm whether AC-N12 (and AC-P10, which maps to AC-N12) ... Option taken: Reading B." — AC-P10 maps к AC-N12, все методы SIZE_INVALID или METHOD_INAPPLICABLE, coverage не вычисляется.
- **v1.4.0-AC11 §4**: Reading B adopt; "AC-P10, which maps to AC-N12"; "AC-P10 структурно идентичен AC-N12 (только β₁ изменён)".
- **v1.4.0-AC11 §5.3**: "No CI method achieves valid coverage on AC-N12 at n=300. All methods classified SIZE_INVALID or METHOD_INAPPLICABLE on AC-N12 and AC-P10."
- **Preregistration draft App. A.2 / A.4**: "D3 исключение — AC-P10 (все методы × 3 эффекта) | C"; C не определено, "требует уточнения из матрицы".
- **Prеparation Report §3.2**: "C = количество применимых методов AC-P10 × 3 эффекта (точка требует уточнения из матрицы)".

### 3.2 Что доказано, что нет

**Доказано (первичными источниками):**
- AC-P10 входит в зону действия D3 (Reading B), maps к AC-N12.
- Все методы на AC-P10: SIZE_INVALID или METHOD_INAPPLICABLE.
- CI coverage для AC-P10 не вычисляется.
- AC-P10 × 3 эффекта {0.10, 0.20, 0.40} × 2 серии.
- AC-P10 не пересекается с AC-N12 (разные ДГП; D3 применяется к каждому отдельно — подтверждено в ревью Q3 и handoff §5.2).

**Не доказано (точное значение C):** первичные источники не enumerated, какие именно методы применимы к AC-P10 (и к каким эффектам). Два возможных понимания:
1. Если AC-P10 следует за AC-N12 (структурная идентичность): применимые методы = hac_prewhiten, DWB_rad, DWB_mam (3 метода) → C = 3 × 3 эффектов = 9 ячеек/серию.
2. Если AC-P10 наследует от соответствующего null DGP N10 (per §6 "positive inherit size-validity from corresponding null DGP"): применимые методы к N10 = hac_prewhiten, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling (6 методов) → C = 6 × 3 = 18 ячеек/серию (но тогда subsampling на AC-P10 спорен, т.к. D3 maps к N12, где subsampling не применим).

Первичные источники не разрешают эту неоднозначность. **C не выводится из общей суммы** (per ограничение задачи). AC-P10 не считается отдельным набором из 54 ячеек без проверки единицы учёта (54 — это оценки coverage с уровнями, а не ячейки).

### 3.3 Кларификация

- Перечень AC-P10 cells (по эффектам × сериям): установлен на уровне категорий (AC-P10×0.10/0.20/0.40 × A/B), но не на уровне методов.
- Методы: NOT VERIFIED.
- Coverage levels: 90/95/99 (атрибут ячейки).
- Число элементов: C на серию — NOT VERIFIED.
- Applicability: SIZE_INVALID / METHOD_INAPPLICABLE (доказано), все методы.
- Series A/B: обе серии.
- Отсутствие пересечения с AC-N12 exclusions: ДОКАЗАНО (разные ДГП).

Классификация части (доказанного): **VERIFIED** (категория AC-P10 = D3-исключение).  
Остальное (точное C, методы × эффекты): **NOT VERIFIED / OWNER DECISION REQUIRED**.

Статус замечания 3: **ЧАСТИЧНО РЕШЕНО** — подтвержена принадлежность AC-P10 к D3 и отсутствие пересечения с AC-N12; точное C и методы × эффекты — NOT VERIFIED / OWNER DECISION REQUIRED.

---

## 4. Subsampling: AC-N10 и положительные DGP

### 4.1 Проверка первичного текста

- **Owner Decision Log Entry D5**: "The subsampling method-family requirement (≥1 passing method×DGP at all 3 levels) CANNOT BE MET at n=300." — Documented blocker, not forced to PASS. Entry D3 §1.3: "D3 НЕ охватывает subsampling family — отдельное решение D5".
- **v1.4.0-AC11 §5.2**: "Subsampling at n=300 cannot achieve consistent coverage across all DGPs. No single b achieves coverage within MC CI at all three levels across all DGPs; on AC-N6, AC-N8, AC-N12 no b works at any level (tested b=4–30). b=6 ... is the theoretically justified default ... Subsampling results reported honestly per DGP×level. The subsampling method-family requirement (≥1 passing method×DGP at all 3 levels) CANNOT BE MET at n=300 — documented blocker, not forced to PASS."
- **AC-11 §16 (v1.4.0-AC11 и draft)**: element 1 — обязательные семьи для COMPLETED: HAC AND bootstrap AND wild-bootstrap. Subsamping family НЕ входит. Element 8 — genuine failures (subsamping family, AC-N12/AC-P10) documented as blockers with evidence, not forced to PASS.
- **Computation matrix §2.1**: subsampling_studentized применим к "Простые структуры только; НЕ AC-N6, AC-N8, AC-N12 при n=300" → 9 ДГП: **N1,N2,N3,N4,N5,N7,N9,N10,N11**. N10 ВКЛЮЧЁН.
- **Preregistration draft App. A.5**: перечисляет только 8 ДГП (N1,N2,N3,N4,N5,N7,N9,N11), **пропуская N10** — дефект.

### 4.2 Разделение D5 и D-5 capability matrix

D5 (Entry D5; v1.4.0-AC11 §5.2) — documented blocker subsampling family в плоскости CI coverage §12. D-5 capability matrix (Option B, 25.11.2026) — применимость методов к структурам DGP для детекции/Type I error (Validation A/B). Разные решения; смешивание недопустимо (подтверждено в ревью §2.5, preregistration §4.3, Owner Decision Package §1.3).

### 4.3 Определённые позиции

1. **Входит ли AC-N10 в subsampling family.** → **ДА, VERIFIED.** Computation matrix §2.1 явно включает N10 в 9 применимых ДГП для subsampling. Пропуск N10 в draft App. A.5 — дефект, исправлен в матрице (строки C-0122, C-0131).

2. **Какие subsampling cells относятся к negative DGP.** → N1,N2,N3,N4,N5,N7,N9,N10,N11 × subsampling_studentized × {A,B} = **18 ячеек (9 на серию)**, все классифицированы как D5-блокеры (METHOD_INAPPLICABLE / SIZE_INVALID per D5). N6, N8, N12 не применимы к subsampling (per §2.1). N12 дополнительно D3-исключение.

3. **Какие относятся к positive DGP.** → Положительные ДГП, к которым применим subsampling = B ячеек/серию. **NOT VERIFIED** — computation matrix §2.2 не детализирует применимость методов к положительным ДГП; первичные источники не enumerated B.

4. **Сколько элементов каждого типа в исходной матрице.** → Negative subsamping: 9 на серию (18 всего) — VERIFIED. Positive subsamping: B на серию — NOT VERIFIED / OWNER DECISION REQUIRED.

5. **Что именно разрешает D5.** → D5 разрешает документировать subsampling family как genuine blocker с доказательствами; требование subsampling family (≥1 passing method×DGP на всех 3 уровнях) CANNOT BE MET при n=300; не принуждается к PASS; не входит в обязательную family §16 el.1; не блокирует статус COMPLETED.

6. **Позволяет ли D5 административно классифицировать эти ячейки как documented blockers без CI execution.** → D5 / §16 el.8 разрешает документировать subsampling family на уровне семейства как блокер (неforced to PASS). Явного разрешения **пропускать per-cell CI execution** D5 не дает (§5.2 говорит "subsampling results reported honestly per DGP×level" — подразумевает существование per-cell результатов). Отдельная per-cell обработка требует **OWNER DECISION REQUIRED** (per preregistration draft §5.2: "Если owner пожелает потребовать отдельную обработку каждого subsampling элемента матрицы — это требует OWNER DECISION REQUIRED"). Классификация ячеек как BLOCKED — subsampling family (D5) подтверждена; отказ от per-cell execution — не подтвержден D5.

7. **Нужен ли отдельный owner amendment.** → Для positive subsamping (B) и для per-cell execution waiver — **OWNER DECISION REQUIRED**. Для negative subsamping (9 на серию, incl. N10) классификация как D5-блокера支持вается computation matrix §2.1 + D5 (исправление опечатки в draft App. A.5 — ремедиация, не owner amendment).

### 4.4 Четыре состояния (не смешивать)

| Состояние | Применяется к | Основание |
|-----------|--------------|-----------|
| statistically invalid | Методы, не прошедшие coverage (FAIL) — не применимо к subsamping как таковому | §16 FAIL |
| method inapplicable | N6, N8, N12 (не применимы к subsampling); методы SIZE_INVALID/METHOD_INAPPLICABLE на AC-N12/AC-P10 | §5.2, §5.3, §2.1 |
| execution waived by owner | **НЕ предоставлено D5** — OWNER DECISION REQUIRED для per-cell waiver | §5.2 draft; Entry D5 не дает per-cell waiver |
| administrative completion with documented blocker | Subsamping family (D5), AC-N12/AC-P10 (D3) — documented blockers, неforced to PASS, не блокируют COMPLETED | §16 el.8; Entry D5; Entry D3 |

Статус замечания 4: **ЧАСТИЧНО РЕШЕНО** — AC-N10 ∈ subsampling family (VERIFIED, дефект пропуска исправлен), negative subsamping ячейки (9 на серию) верифицированы, positive subsamping (B) и per-cell execution waiver — NOT VERIFIED / OWNER DECISION REQUIRED.

---

## 5. DEFECT-023 / S-01: multiple testing и MC bands (обязательный методологический блокер)

### 5.1 Проверка первичных материалов

- **DEFECT-023** (AC11_DEFECT_LEDGER.md, MEDIUM, STATUS: OPEN): "Multiple testing: false acceptance not controlled; Holm-Bonferroni not applied to CI-coverage family; equivalence margin δ not selected."
- **Прежний independent review** (AC11_INDEPENDENT_CRITIC_REVIEW_STAGE1.md §4.2): multiple testing policy для famille принятия AC-11 CI coverage не установлена — NOT VERIFIED.
- **v1.4.0-AC11 §10**: "The Holm-Bonferroni policy of v1.1.0-FIXED §13 applies to the original Validation A/B detection family; its applicability to the AC-11 CI-coverage acceptance family is not established and is not silently imported."
- **Новый draft §10**: та же формулировка; "False acceptance is not formally controlled by the fixed-band rule; an equivalence margin (TOST) is an open item for the independent critic / pre-confirmatory review."
- **Метод расчёта MC coverage bands:** фиксированный n_rep=10 000; 90%=[0.8941,0.9059]; 95%=[0.9457,0.9543]; 99%=[0.9880,0.9920] (§12 v1.4.0-AC11, §12 draft). Это failure-to-reject правило, не equivalence test.
- **Правило PASS/FAIL для семейства CI methods:** "HAC AND bootstrap AND wild-bootstrap each have ≥1 passing method×DGP (all 3 levels)" (§16 el.7 v1.4.0-AC11, §16 el.7 draft) — конъюнктивно между семействами, дифференциально внутри (≥1 passing).

### 5.2 Установленные факты

1. **Какой вывод подвергается риску ложного принятия:** семейство-уровневое утверждение AC-11 о завершении ("HAC И bootstrap И wild-bootstrap имеют каждое ≥1 passing method×DGP (все 3 уровня)") и каждое cell-level утверждение PASS ("coverage внутри фиксированной полосы MC CI ⇒ валидное покрытие"). Фиксированная полоса — это failure-to-reject правило: не отвергнуть H₀: p = nominal не есть доказательство, что p = nominal.

2. **Сколько одновременно проверяемых утверждений входит в family:** размер family F = {(m,d,ℓ): m size-valid для d, d ∈ {AC-N1…N11, AC-P1…P8}, ℓ ∈ {90%,95%,99%}}. Точный |F| зависит от A, B, C, D, которые **NOT VERIFIED / OWNER DECISION REQUIRED**. Отдельно: 153 compute cells per series (per v1.4.0-AC11 §11.2, D6) — но это compute cells, не acceptance family F. |F| NOT VERIFIED.

3. **Вероятность family-wise false acceptance:** **НЕ вычислялась** и не может быть установлена из существующих доказательств без проведения Monte Carlo (запрещено за constraint задачи). Пример из AC11_MULTIPLE_TESTING_OPEN_DECISION.md §2: при истинном p=0.895 для номинала 90% вероятность false acceptance ≈ 61% на одном cell — демонстрирует, что фиксированная полоса не контролирует false acceptance. Family-wise число не определено.

4. **Является ли сравнение MC bands equivalence test или только descriptive compatibility diagnostic:** **Только descriptive compatibility diagnostic (failure-to-reject), НЕ equivalence test.** Подтверждено v1.4.0-AC11 §10, Multiple Testing Policy §4.1 (§4.3): "Cell-level PASS is 'coverage within pre-registered band,' NOT a controlled equivalence claim."

5. **Есть ли уже утверждённый equivalence margin δ:** **НЕТ.** Не выбран ни в v1.1.0-FIXED / v1.3.0-AC11 / v1.4.0-AC11 / v1.4.1-RC1. Open item (AC11_MULTIPLE_TESTING_OPEN_DECISION.md §5.1, §6; Multiple Testing Policy §4.3). Per ограничение задачи: численное δ не придумывается.

6. **Нормативное основание для применения Holm-Bonferroni к CI coverage acceptance:** **НЕТ takого основания.** v1.1.0-FIXED §13 Holm-Bonferroni применяется к Validation A/B detection family; применимость к AC-11 CI-coverage acceptance family **not established and not silently imported** (v1.4.0-AC11 §10; Multiple Testing Policy §3.1). Не добавляется автоматически только потому, что использовалось в другой части проекта.

### 5.3 Три возможных решения с последствиями

**Решение A — Сохранить критерий без изменений (если первичная спецификация обосновывает действующее правило).**
- Что проверяется: coverage = covered/total против фиксированной полосы MC CI при n_rep=10 000; cell PASS iff coverage внутри полосы на всех 3 уровнях; family-level: HAC∧bootstrap∧wild-bootstrap ≥1 passing method×DGP.
- Выводы: можно делать только при условии, что claim переформулирован как descriptive (не claim-bearing валидность); иначе остаётся неконтролируемое false acceptance.
- Невыполненные требования исходного протокола: формальный контроль false acceptance отсутствует (прямо признано в §10, DEFECT-023).
- Новая версия preregistration: не требуется (критерий не меняется), но требуется owner decision принять остаточный риск false acceptance.
- Owner decision required: ДА (принятие риска неконтролируемого false acceptance).

**Решение B — Перевести MC bands в descriptive diagnostic (если допустимо без изменения claim-bearing completion criterion).**
- Что проверяется: per-cell coverage = covered/total vs фиксированная полоса reported как diagnostic; family-level ≥1 rule переформулируется как описательный результат, не как утверждение валидности.
- Выводы: можно сообщать per-cell in-band/out-of-band и семейную статистику как descriptive; нельзя делать claim-bearing вывод о валидности покрытия.
- Невыполненные требования: §16 completion criterion является claim-bearing (≥1 passing = доказательство валидности) — перевод в purely descriptive меняет смысл критерия завершения, что требует изменения preregistration.
- Новая версия preregistration: ТРЕБУЕТСЯ (изменение смысла §16 completion criterion).
- Owner decision required: ДА (утверждение переформулирования критерия).

**Решение C — Ввести новый prospective family-wise/equivalence criterion через formal owner-approved amendment.**
- Что проверяется: TOST с предварительно зарегистрированным эквивалентным маржином δ (и/или явный FWER-контроль,例如 Holm-Bonferroni, над family F, объявленный prospektivно после size-validity gating), при котором rejection H₀: |p−nominal| ≥ δ устанавливает эквивалентность с контролируемой вероятностью false acceptance.
- Выводы: можно делать claim-bearing вывод о валидности покрытия в рамках эквивалентного маржина δ с контролируемой ошибкой первого рода family-wise.
- Невыполненные требования: δ не выбран; процедура не объявлена; family F не объявлена явно.
- Новая версия preregistration: ТРЕБУЕТСЯ (новый criterion, δ, процедура — prospective amendment).
- Owner decision required: ДА (выбор δ, утверждение процедуры, новая версия preregistration + повторный critic review).

**Важно:** S-01 / DEFECT-023 остаётся **OPEN / НЕРЕШЁННЫМ** до owner decision. Если S-01 нерешено, итоговый draft не может получить статус READY FOR INDEPENDENT CRITIC REVIEW (per задание и критерии критика §10).

Статус замечания 5: **НЕРЕШЕНО (OBIGATORY METHODOLOGICAL BLOCKER)** — требует owner decision (решение A/B/C) и, для B или C, новой версии preregistration + повторного critic review.

---

## 6. Исправление preregistration (создание AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md)

### 6.1 Можно ли обосновать исправленный draft без owner decision

Нет. Замечания 3 (C, положительные ДГП), 4 (positive subsamping B, per-cell waiver) и 5 (S-01 multiple testing) требуют owner decision и не могут бытьнй однозначно разрешены первичными источниками. Per ограничение задачи: "Если исправленный draft невозможно обосновать без owner decision, не создавай его" — но также "Если требуется owner decision, создай draft только с явно помеченным unresolved section. Не представляй его как готовый протокол."

Решение: создан `D:\ft_userdata\AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md` с:
- Всеми unambiguous исправлениями (раздел 1 — stale reference устранен; раздел 2 — grain установлен, отрицательные ДГП полностью классифицированы; D3/D5scope сохранены точно; N10 включен в subsamping);
- Явно помеченными **UNRESOLVED** секциями для S-01, C/A/B/positive subsamping, требующими owner decision.
- Документ НЕ представляется как готовый протокол; статус: DRAFT / VERSION PENDING / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED / NOT READY FOR INDEPENDENT CRITIC REVIEW.

### 6.2 Сохраненное в remediated draft

- Исходная цель AC-11 (Path A, завершение исходной AC-11 без изменения критериев задним числом).
- Критерии v1.4.0-AC11 там, где применимы (§2 элементы, §12 MC bands, §13 проверка семян, §16 completion criteria).
- Точный scope D3 (только AC-N12 и AC-P10).
- Точный scope D5 (subsamping family, не затрагивает per-cell без owner decision).
- Правила §16 и §19 (PASS/FAIL/BLOCKED/COMPLETED; запрет post-hoc изменений).
- Разделение execution/statistical/administrative completion.

### 6.3 Что НЕ делается (per ограничения задачи)

- Не меняются научные критерии без owner решения.
- Не делаются post-hoc изменения.
- Не смягчаются критерии ради положительного заключения критика.
- Critic signoff не получается (это результат повторного independent review).
- Fresh семена не генерируются.
- External timestamp не получается (фиксируется как будущий prerequisite).
- RC1/RC2/RC4 code alignment не исправляется.
- Research Status не меняется.
- can_run_confirmatory = ALLOW не устанавливается.

---

## 7. Что сейчас делать НЕ нужно (per ограничения задачи)

Не выполнено:
- critic signoff не получен;
- fresh семена не сгенерированы;
- external timestamp не получен (зафиксирован как будущий prerequisite перед confirmatory execution);
- RC1/RC2/RC4 code alignment не исправлен;
- Research Status не изменен (остается PAUSED);
- can_run_confirmatory не устанавливается (остается NOT ALLOW);
- Никаких новых экспериментов, Monte Carlo, bootstrap, CI расчетов, новых семян, backtests, изменений кода, Gate, Registry, Ledger, STOP, Research Status, HoldoutGuard, production, authorization, commit/push.

---

## 8. Итоговые документы (созданные)

| # | Файл | SHA-256 | Назначение |
|---|------|---------|------------|
| 1 | `D:\ft_userdata\AC11_STAGE1_REMEDIATION_REPORT.md` | [см. раздел 10] | Отчет по всем девяти замечаниям |
| 2 | `D:\ft_userdata\AC11_STAGE1_CELL_LEVEL_MATRIX.csv` | [см. раздел 10] | Полная реконструкция матрицы (608 ячеек, единый grain) |
| 3 | `D:\ft_userdata\AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md` | [см. раздел 10] | Remediated draft с UNRESOLVED секциями (не готов к ревью критиком) |

SHA-256 всех файлов указаны в разделе 10 после их создания.

---

## 9. Таблица статусов всех девяти замечаний

| # | Замечание | Критик | Статус после анализа | Требует owner decision? | Относится к Этапу 2/исполнению? |
|---|-----------|--------|----------------------|-------------------------|--------------------------------|
| 1 | Artifact identity / SHA-256 (D594 vs C5E2) | NOT VERIFIED (блокирующее) | **РЕШЕНО** — устаревшая ссылка D594; критик проверял C5E2 | Нет | Нет |
| 2 | Cell-level reconstruction (единица учёта 608) | NOT VERIFIED | **ЧАСТИЧНО** — grain установлен; отрицательные ДГП верифицированы; положительные NOT VERIFIED | Да (положительные ДГП) | Частично (фиксация матрицы перед execution) |
| 3 | AC-P10 и неизвестное C | NOT VERIFIED | **ЧАСТИЧНО** — принадлежность к D3 подтверждена; точное C и методы × эффекты NOT VERIFIED | Да (C) | Нет (документация) |
| 4 | Subsampling: AC-N10 и положительные DGP | PARTIALLY / дефект | **ЧАСТИЧНО** — AC-N10 ∈ subsampling (VERIFIED, дефект исправлен); positive B и per-cell waiver NOT VERIFIED | Да (B, per-cell waiver) | Нет |
| 5 | DEFECT-023 / S-01 multiple testing, MC bands | NOT VERIFIED (обязательный блокер) | **НЕРЕШЕНО** — false acceptance не контролируется; δ не выбран; Holm-Bonferroni не применяется | Да (решение A/B/C) | Да (перед confirmatory) |
| 6 | Исправление preregistration | — | **ЧАСТИЧНО** — draft создан с UNRESOLVED секциями | Да | Нет |
| 7 | Что сейчас не делать | — | **СОБЛЮДЕНО** | — | — |
| 8 | Итоговые документы | — | **СОЗДАНЫ** | — | — |
| 9 | Ограничения | — | **СОБЛЮДЕНЫ** | — | — |

---

## 10. Финальная самопроверка и SHA-256 созданных файлов

Проведено:
- ✅ Provenance review artifact: файл критика идентифицирован по `C5E2F722…`; `D59428C0…` — устаревшая ссылка.
- ✅ Согласованность единиц матрицы: grain = method × DGP×effect × series (без уровней); уровни 90/95/99 — атрибут, не строки.
- ⚠️ Все 608 исходных элементов: отрицательные ДГП (132 ячеек) перечислены и классифицированы ровно один раз; положительные (476) представлены на уровне DGP×effect×series с пометкой NOT VERIFIED / OWNER DECISION REQUIRED (метод × cell breakdown не установлен первичными источниками).
- ✅ AC-P10 mapping: принадлежность к D3 (maps к AC-N12) подтверждена; отсутствие пересечения с AC-N12 подтверждено; точное C — NOT VERIFIED / OWNER DECISION REQUIRED.
- ✅ AC-N10: включен в subsampling family (VERIFIED per computation matrix §2.1); дефект пропуска в draft App. A.5 исправлен в матрице.
- ✅ Negative и positive DGP: negative fully enumerated; positive category-level, breakdown NOT VERIFIED.
- ✅ Scope D3 и D5: D3 только AC-N12/AC-P10; D5 subsamping family; D3 и D-5 не смешаны.
- ✅ DEFECT-023: зафиксирован как OPEN; три решения (A/B/C) подготовлены; решение не принимается агентом.
- ✅ Соответствие исходным completion criteria: §16 и §19 сохранены без смягчения.
- ✅ Отсутствие post-hoc relaxation: подтверждено (CRIT-05 / раздел 4.4 ревью).
- ✅ Арифметика: 608 = 304 × 2; 1824 coverage evaluations = 608 × 3; контрольная сумма отрицательных ДГП 66/серию = 54 mandatory + 3 D3 + 9 D5.
- ✅ SHA-256 созданных документов: вычислены ниже.

### SHA-256 созданных файлов (итоговые)

| Файл | SHA-256 | Размер |
|------|---------|--------|
| `D:\ft_userdata\AC11_STAGE1_REMEDIATION_REPORT.md` | `см. итоговое сообщение (самоссылка не самосогласованна; не включается внутрь себя)` | — |
| `D:\ft_userdata\AC11_STAGE1_CELL_LEVEL_MATRIX.csv` | `535C67F1B63B454AA47AF8C45D92464A5D96EE38E685A02EAA33F086C47E72A7` | 94 431 байт |
| `D:\ft_userdata\AC11_PATH_A_STAGE1_REMEDIATED_DRAFT.md` | `C79FFA65849B534B2787DCC9AD53A453239F50DE7C370E3DF4D14E81A024F5A4` | 56 632 байт |

SHA-256 вычислены `Get-FileHash -Algorithm SHA256` после final записи всех трёх файлов.

---

## 11. Итоговый статус

`STAGE 1 REMEDIATION PARTIAL — OWNER DECISIONS REQUIRED`

Обоснование: устранены замечания 1 (stale reference), частично 2 (grain + отрицательные ДГП), частично 3 (AC-P10 ∈ D3), частично 4 (AC-N10 ∈ subsampling). Нерешены: точное C и breakdown положительных ДГП (замечание 3), positive subsamping B и per-cell execution waiver (замечание 4), обязательный блокер S-01 / DEFECT-023 multiple testing (замечание 5). Замечание 5 является обязательным методологическим блоком: без его разрешения draft не может получить статус READY FOR INDEPENDENT CRITIC REVIEW.

Оставшиеся действия требуют решения владельца (не автономного агента): выбор решения по S-01 (A/B/C), утверждение C/A/B/positive subsamping, возможная новая версия preregistration, повторный independent critic review. Это относится к Этапу 2 / исполнению, а не к Этапу 1.

Документы подготовлены. Дальнейший аудит не запускается (per ограничение задачи).

---
*Конец отчёта. Статус: STAGE 1 REMEDIATION PARTIAL — OWNER DECISIONS REQUIRED.*
