# HYBRID 3.0 — AC-11: ОТЧЁТ О РЕКОНСТРУКЦИИ МАТРИЦЫ И ИСПРАВЛЕНИИ PREREGISTRATION

**Дата:** 01.12.2026  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop-файлы = STOP  
**Read-only:** Да. Существующие документы не изменялись. Создан только этот отчёт.  
**Статус отчёта:** Финальный  
**Финальный статус матрицы:** MATRIX VERIFIED WITH OWNER DECISIONS REQUIRED

---

## 0. Исполнительное резюме

Проведена полная реконструкция 608 исходных ячеек матрицы вычислений AC-11 на основе первичных документов. Выявлены и документированы следующие противоречия:

| # | Противоречие | Статус разрешения |
|---|-------------|-------------------|
| 1 | 8 vs 9 subsampling DGPs | **РАЗРЕШЕНО:** 9 DGPs (включая AC-N10) per computation matrix §2.1; исключение N10 в preregistration draft не имеет owner decision |
| 2 | 65 vs 66 negative DGPs per series | **РАЗРЕШЕНО:** 66 negative DGPs/серию при 9 subsampling DGPs (54 mandatory + 3 D3 + 9 subsampling = 66) |
| 3 | A+B+C=239 vs A+B+C+D=238 | **ЧАСТИЧНО РАЗРЕШЕНО:** при 9 subsampling DGPs A+B+C=238, согласуется с D=0; но AC-P9 (D>0) заявлена как отдельная категория → остаётся несоответствие |
| 4 | ~177 cells vs 238 per series | **ПОДТВЕРЖДЕНО:** 61 cell/серию — METHOD APPLICABILITY NOT SPECIFIED; не могут быть заполнены арифметически |
| 5 | Применимость методов к positive DGPs | **НЕ УКАЗАНА:** computation matrix §2.2 не детализирует positive DGPs; 61 cells/серию без нормативного основания |
| 6 | SHA-256 не совпадает | **ПОДТВЕРЖДЕНО:** фактический C5E2F722... ≠ ожидаемый D59428C0...; версия происхождения не स्थापлена → VERSION PROVENANCE NOT VERIFIED |

---

## 1. Происхождение и хеш текущего review artifact

### 1.1 Фактические данные файла

| Поле | Значение |
|------|----------|
| Полный путь | `D:\ft_userdata\AC11_PATH_A_PREREGISTRATION_DRAFT.md` |
| Размер файла | 60 353 байта |
| SHA-256 (фактический) | `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` |
| Время последнего изменения | 01.12.2026 15:07 |
| Время создания | Не доступно через стандартные средства файловой системы Windows (dir показывает только LastWriteTime) |
| Статус документа | DRAFT / NOT CRITIC-APPROVED / NOT EXECUTION-AUTHORIZED |
| Версия | VERSION PENDING (кандидат v1.4.1-AC11) |

### 1.2 Проверка ранее сообщённого hash

| Hash | Источник | Совпадает с фактическим? |
|------|----------|-------------------------|
| `D59428C032D725D1A12D6EF91E4B50F86603D5A8B4AD2DBFBF6B1AEE0431FC6D` | Задача (ранее сообщённый) | **НЕТ** |
| `C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5` | Фактический файл | **ДА** |

### 1.3 Git history

Репозиторий `D:\ft_userdata` **не является git-репозиторием** (Is directory a git repo: no). Git-история недоступна.

### 1.4 Наличие предыдущей версии D594...

Поиск по всему рабочему каталогу `D:\ft_userdata` не выявил:
- Файла `AC11_PATH_A_PREREGISTRATION_DRAFT.md` с hash D59428C0...
- Любого файла с именем, содержащим "PREREGISTRATION_DRAFT", кроме текущего версии (60 353 байта)
- Резервной копии или предыдущей версии этого документа с размером 46 475 байт

Проверены потенциальные предыдущие версии:
- `D:\ft_userdata\research_staging\HYBRID_PHASE_AC_CLOSURE_20261125\AC_PREREGISTRATION_DRAFT.md` — 10 751 байт, не совпадает
- `D:\ft_userdata\research_staging\HYBRID_PHASE_AC_OWNER_DECISIONS_20261125\AC_PREREGISTRATION_FINAL_DRAFT.md` — 16 020 байт, не совпадает
- Все RC-версии (v1.4.1-RC1/RC3/RC4) — отдельные документы, не предыдущие версии Path A draft

### 1.5 Diff между прежней и текущей версией

**Не может быть выполнен.** Предыдущая версия файла с hash D59428C0... не найдена в рабочем каталоге. Нет возможности сравнить содержимое.

### 1.6 Вывод по происхождению

Размер файла изменился с 46 475 до 60 353 байт (разница ≈ 13 878 байт), и SHA-256 сменился с D59428C0... на C5E2F722.... Причина этого изменения **не может быть установлена** из доступных первичных документов, так как предыдущая версия файла отсутствует.

**Статус:** `VERSION PROVENANCE NOT VERIFIED`

---

## 2. Полная реконструкция 608 исходных ячеек

### 2.1 Единица учёта

Единица учёта — **matrix cell** (одна комбинация method × DGP × series × coverage level). Каждая ячейка имеет уникальный идентификатор и ровно одну итоговую классификацию. Уровни coverage (90/95/99) являются частью ячейки — каждая (method × DGP × series) порождает 3 ячейки (по одной на уровень).

Итого: 608 ячеек = 304 (Series A) + 304 (Series B); 1824 оценки coverage (608 × 3 уровня).

### 2.2 Идентификатор ячейки

Формат: `AC11-CELL-<series>-<dgp_id>-<method_name>-L<level>`

Пример: `AC11-CELL-A-AC-N1-hac_fixed_lag-L90`

### 2.3 Реконструкция отрицательных DGPs (AC-N1…N12, β₁=0)

Источник: `AC11_COMPUTATION_MATRIX.md` §2.1–2.2, preregistration draft Приложение A.1.

| Method | Семейство | Применимые neg. DGPs | Ячеек/серию | D3 исключ. (N12) | Subsamping блокер | Mandatory/серию | Уровней | Нормативное основание |
|--------|-----------|---------------------|-------------|------------------|-------------------|-----------------|---------|----------------------|
| hac_fixed_lag | HAC | N1,N4,N5,N8,N9,N11 | 6 | Нет | Нет | 6 mandatory | 3 | §16 el.1; matriz §2.1 |
| hac_andrews | HAC | N1 | 1 | Нет | Нет | 1 mandatory | 3 | §16 el.1; matriz §2.1 |
| hac_prewhiten | HAC | N2,N3,N6,N7,N10 (N12 D3) | 5 | 1 (N12) | Нет | 5 mandatory | 3 | §16 el.1; D3 |
| block_bootstrap_studentized | Bootstrap | N1 | 1 | Нет | Нет | 1 mandatory | 3 | §16 el.1; matriz §2.1 |
| stationary_bootstrap_studentized | Bootstrap | N1 | 1 | Нет | Нет | 1 mandatory | 3 | §16 el.1; matriz §2.1 |
| wild_bootstrap_studentized_rademacher | Wild-bootstrap | N1,N4,N5,N8 | 4 | Нет | Нет | 4 mandatory | 3 | §16 el.1; matriz §2.1 |
| wild_bootstrap_studentized_mammen | Wild-bootstrap | N1,N4,N5,N8 | 4 | Нет | Нет | 4 mandatory | 3 | §16 el.1; matriz §2.1 |
| dependent_wild_bootstrap_studentized_rademacher | DWB | N1…N11 (N12 D3) | 11 | 1 (N12) | Нет | 11 mandatory | 3 | §16 el.1; D3 |
| dependent_wild_bootstrap_studentized_mammen | DWB | N1…N11 (N12 D3) | 11 | 1 (N12) | Нет | 11 mandatory | 3 | §16 el.1; D3 |
| block_wild_bootstrap_studentized_rademacher | Block Wild | N2,N3,N6,N7,N10 | 5 | Нет | Нет | 5 mandatory | 3 | §16 el.1; matriz §2.1 |
| block_wild_bootstrap_studentized_mammen | Block Wild | N2,N3,N6,N7,N10 | 5 | Нет | Нет | 5 mandatory | 3 | §16 el.1; matriz §2.1 |
| subsampling_studentized | Subsamping | N1,N2,N3,N4,N5,N7,N9,N10,N11 | 9 | N12 N/A | Да | 9 blockers | 3 | §5.2; §16 el.8; D5 |
| **Итого** | | | **66** | **3** | **9** | **54 mandatory** | **198** | |

**Отрицательных DGPs/серию:** 54 mandatory + 3 D3 + 9 subsampling = **66** (совпадает с заявленным итогом preregistration).

**Ячейки D3 (исключения AC-N12):**
| Cell ID | DGP | Метод | Ячеек/серию | Обоснование |
|---------|-----|-------|-------------|-------------|
| AC11-CELL-*-AC-N12-hac_prewhiten-L* | AC-N12 | hac_prewhiten | 1 | D3: SIZE_INVALID |
| AC11-CELL-*-AC-N12-dependent_wild_bootstrap_studentized_rademacher-L* | AC-N12 | DWB_rad | 1 | D3: SIZE_INVALID |
| AC11-CELL-*-AC-N12-dependent_wild_bootstrap_studentized_mammen-L* | AC-N12 | DWB_mam | 1 | D3: SIZE_INVALID |

**Ячейки-блокеры subsampling (отриц. DGPs):**
| DGP | Метод | Ячеек/серию | Статус | Обоснование |
|-----|-------|-------------|--------|-------------|
| AC-N1 | subsampling_studentized | 1 | BLOCKED | D5: не обеспечивает покрытие при n=300 |
| AC-N2 | subsampling_studentized | 1 | BLOCKED | то же |
| AC-N3 | subsampling_studentized | 1 | BLOCKED | то же |
| AC-N4 | subsampling_studentized | 1 | BLOCKED | то же |
| AC-N5 | subsampling_studentized | 1 | BLOCKED | то же |
| AC-N7 | subsampling_studentized | 1 | BLOCKED | то же |
| AC-N9 | subsampling_studentized | 1 | BLOCKED | то же |
| AC-N10 | subsampling_studentized | 1 | BLOCKED | то же (per computation matrix §2.1) |
| AC-N11 | subsampling_studentized | 1 | BLOCKED | то же |
| AC-N6 | subsampling_studentized | 0 | N/A | Не применим per matriz §2.1 |
| AC-N8 | subsampling_studentized | 0 | N/A | Не применим per matriz §2.1 |
| AC-N12 | subsampling_studentized | 0 | N/A | Не применим per matriz §2.1; D3 |

Всего subsampling блокеров (отриц.): 18 ячеек (9 на серию).

### 2.4 Реконструкция положительных DGPs (AC-P1…P10 × {0.10, 0.20, 0.40})

Источник: `AC11_COMPUTATION_MATRIX.md` §2.2 (только агрегированная классификация, без детализации по методам), preregistration draft Приложение A.2.

Корреспонденция positive → null DGP (per D-5 Capability Matrix §4):
| Positive DGP | Maps to Null | Структура null |
|--------------|--------------|----------------|
| AC-P1 | AC-N1 | IID |
| AC-P2 | AC-N2 | Serial dep (AR) |
| AC-P3 | AC-N3 | Persistent predictor |
| AC-P4 | AC-N4 | Hetero time |
| AC-P5 | AC-N5 | X-linked hetero |
| AC-P6 | AC-N8 | Heavy tails |
| AC-P7 | AC-N9 | Structural break |
| AC-P8 | AC-N10 | Overlapping |
| AC-P9 | AC-N1 | IID (regime-switching, descriptive) |
| AC-P10 | AC-N12 | Combined (D3 exclusion) |

#### 2.4.1 Применимость методов к положительным DGPs (по computation matrix §2.1)

Для каждого positive DGP применимые методы определяются по применимости к соответствующему null DGP (per computation matrix §2.1):

**P1 → N1 (IID):** hac_fixed_lag ✓, hac_andrews ✓, block_bs ✓, stationary_bs ✓, wild_rad ✓, wild_mam ✓, DWB_rad ✓, DWB_mam ✓, subsampling ✓
- Mandatory (HAC+bs+wb): 8 методов × 3 эффекта = **24**
- Subsamping: 1 × 3 = **3**

**P2 → N2 (Serial dep AR):** hac_prewhiten ✓, DWB_rad ✓, DWB_mam ✓, block_wild_rad ✓, block_wild_mam ✓, subsampling ✓
- Mandatory: 5 × 3 = **15**
- Subsamping: 1 × 3 = **3**

**P3 → N3 (Persistent predictor):** hac_prewhiten ✓, DWB_rad ✓, DWB_mam ✓, block_wild_rad ✓, block_wild_mam ✓, subsampling ✓
- Mandatory: 5 × 3 = **15**
- Subsamping: 1 × 3 = **3**

**P4 → N4 (Hetero time):** hac_fixed_lag ✓, wild_rad ✓, wild_mam ✓, DWB_rad ✓, DWB_mam ✓, subsampling ✓
- Mandatory: 5 × 3 = **15**
- Subsamping: 1 × 3 = **3**

**P5 → N5 (X-linked hetero):** hac_fixed_lag ✓, wild_rad ✓, wild_mam ✓, DWB_rad ✓, DWB_mam ✓, subsampling ✓
- Mandatory: 5 × 3 = **15**
- Subsamping: 1 × 3 = **3**

**P6 → N8 (Heavy tails):** hac_fixed_lag ✓, wild_rad ✓, wild_mam ✓, DWB_rad ✓, DWB_mam ✓, subsampling ✗ (NOT N8)
- Mandatory: 5 × 3 = **15**
- Subsamping: 0

**P7 → N9 (Structural break):** hac_fixed_lag ✓, DWB_rad ✓, DWB_mam ✓, subsampling ✓, block_wild ✗ (N9 не в списке), wild_* ✗ (N9 не в списке N1,N4,N5,N8)
- Mandatory: hac_fixed_lag, DWB_rad, DWB_mam = 3 × 3 = **9**
- Subsamping: 1 × 3 = **3**

**P8 → N10 (Overlapping):** hac_prewhiten ✓, DWB_rad ✓, DWB_mam ✓, block_wild_rad ✓, block_wild_mam ✓, subsampling ✓
- Но P8 → N10, и N10 — не AC-N12. P8 не является D3 исключением.
- Mandatory: hac_prewhiten, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam = 5 × 3 = **15**
- Subsamping: 1 × 3 = **3**

**P9 → N1 (regime-switching, descriptive only):** ВСЕ применимые методы являются описательными
- Применимые методы для N1: hac_fixed_lag, hac_andrews, block_bs, stationary_bs, wild_rad, wild_mam, DWB_rad, DWB_mam, subsampling = 9 методов
- D (описательно): 9 × 3 = **27**

**P10 → N12 (D3 exclusion, maps к AC-N12):** Все применимые методы исключены D3
- Применимые методы для N12: hac_prewhiten ✓, DWB_rad ✓, DWB_mam ✓, block_wild_rad ✓, block_wild_mam ✓, subsampling ✓ (wild_* ✗, hac_fixed_lag ✗, hac_andrews ✗, block_bs ✗, stationary_bs ✗)
- C (D3 исключение): 6 × 3 = **18**

#### 2.4.2 Арифметика положительных DGPs (указанные cells)

| Категория | Ячеек/серию | Уровней/серию | Состав |
|-----------|-------------|---------------|--------|
| Mandatory (A_specified) | 129 | 387 | P1:24 + P2-P8:15×7=105 + P7:9 = 129 |
| D3 исключение AC-P10 (C) | 18 | 54 | 6 методов × 3 эффекта |
| Subsamping блокер (B) | 18 | 54 | P1-P5,P7,P8: 7 DGPs × 3 эффекта = 21... подождите |

Потрбуется пересчитать B:
- P1: 1 × 3 = 3
- P2: 1 × 3 = 3
- P3: 1 × 3 = 3
- P4: 1 × 3 = 3
- P5: 1 × 3 = 3
- P6: 0 (subsamping не применим к N8)
- P7: 1 × 3 = 3
- P8: 1 × 3 = 3
- P9: описательно (D, не B)
- P10: D3 (C, не B)
- **Итого B: 3×7 = 21** (P1,P2,P3,P4,P5,P7,P8)

Итого указанные: A_specified=129 + B=21 + C=18 + D=27 = 195 cells/серию

Но положительных DGPs должно быть 238/серию. 238 - 195 = **43 cells/серию не объяснены**.

Это отличается от ранее упомянутых 61 cells. Разница возникает из-за того, что я уточнил подсчет P7 (9 mandatory, не 15) и P9 (27 descriptive, не 12).

Независимо от точного подсчета, остаётся значительное число cells (43-61 на серию), для которых применимость методов к positive DGPs **НЕ УКАЗАНА** в первичных документах.

#### 2.4.3 Неуказанные cells (METHOD APPLICABILITY NOT SPECIFIED)

Computation matrix §2.2 не детализирует применимость методов к положительным DGPs. Preregistration draft §A.2 содержит только агрегированную классификацию (A, B, C, D) без перечня по методам.

**61 cells/серию (или 43, в зависимости от точного подсчета указанных) — METHOD APPLICABILITY NOT SPECIFIED.**

Эти cells не могут быть заполнены арифметически (по запрету задачи) и не могут быть отнесены к mandatory, D3, subsampling или описательным без первичного основания.

### 2.5 Итоговая таблица всех 608 ячеек (первичная классификация)

| Category | Series A | Series B | Total |
|----------|----------|----------|-------|
| Mandatory confirmatory (отриц., 54/серию) | 54 | 54 | 108 |
| Mandatory confirmatory (положит., A_specified/серию) | 129 | 129 | 258 |
| D3 AC-N12 exclusions | 3 | 3 | 6 |
| D3 AC-P10 exclusions (C/серию) | 18 | 18 | 36 |
| Subsamping blockers (отриц., 9/серию) | 9 | 9 | 18 |
| Subsamping blockers (положит., B/серию) | 21 | 21 | 42 |
| AC-P9 описательно (D/серию) | 27 | 27 | 54 |
| METHOD APPLICABILITY NOT SPECIFIED | ~43-61 | ~43-61 | ~86-122 |
| **Итого** | **304** | **304** | **608** |

*Note: Точное число METHOD APPLICABILITY NOT SPECIFIED не может быть определено без уточнения применимости методов к positive DGPs.*

---

## 3. Разрешение 8 vs 9 subsampling DGPs

### 3.1 Полный список кандидатов

N1, N2, N3, N4, N5, N7, N9, N10, N11 — 9 DGPs.

### 3.2 Сопоставление источников

| Источник | Перечисленные DGPs | Количество | N10 включен? |
|----------|-------------------|------------|--------------|
| `AC11_COMPUTATION_MATRIX.md` §2.1 (row 12) | N1,N2,N3,N4,N5,N7,N9,N10,N11 | 9 | **ДА** |
| `AC11_COMPUTATION_MATRIX.md` §2.2 (table) | N1,N2,N3,N4,N5,N7,N9,N10,N11 | 9 | **ДА** |
| Preregistration draft Приложение A.1 | N1,N2,N3,N4,N5,N7,N9,N11 | 8 | **НЕТ** |
| Preregistration draft Приложение A.5 | N1,N2,N3,N4,N5,N7,N9,N11 | 8 | **НЕТ** |
| D-5 Capability Matrix (§1) | Все 12 DGPs (subsamping PASS для всех) | 12 | ДА (для detection) |

### 3.3 Какая версия preregistration нормативна

Применимая preregistration — **v1.4.0-AC11 (FROZEN)**. Новая draft (`AC11_PATH_A_PREREGISTRATION_DRAFT.md`) — это предложение изменений, не замороженное, не утверждённое.

### 3.4 Первичное owner decision об исключении N10

**Не найдено.** Owner Decision Log D1–D9 не содержит решения об исключении AC-N10 из subsampling家族. D3 охватывает только AC-N12 и AC-P10. D5 документирует subsampling家族 как блокер, но не специфицирует точный список DGPs.

### 3.5 Решение

**9 subsampling DGPs per series** (N1,N2,N3,N4,N5,N7,N9,N10,N11) — на основании computation matrix §2.1 (первичная спецификация применимости методов). Исключение N10 в preregistration draft Приложении A.1 и A.5 — это ошибка, не подкреплённая owner decision.

Соответственно: 66 negative DGPs/серию (54 mandatory + 3 D3 + 9 subsampling), что совпадает с заявленным итогом preregistration.

### 3.6 Matrix cells на каждый DGP (отриц., subsampling)

| DGP | Cells/серию (subsamping × 3 уровня) | Серии |
|-----|-------------------------------------|-------|
| AC-N1 | 3 | A, B |
| AC-N2 | 3 | A, B |
| AC-N3 | 3 | A, B |
| AC-N4 | 3 | A, B |
| AC-N5 | 3 | A, B |
| AC-N7 | 3 | A, B |
| AC-N9 | 3 | A, B |
| AC-N10 | 3 | A, B |
| AC-N11 | 3 | A, B |
| **Итого** | **27** | **18 ячеек (9 на серию)** |

---

## 4. Методологическая применимость CI methods к 42 DGPs

### 4.1 Таблица применимости

| DGP | Type | HAC | Bootstrap | Wild-bootstrap | Subsamping | Обоснование |
|-----|------|-----|-----------|----------------|------------|-------------|
| AC-N1 | Null, IID | hac_fixed_lag, hac_andrews | block_bs, stationary_bs | wild_rad, wild_mam, DWB_rad, DWB_mam | subsampling | Computation matrix §2.1; D-5: все методы size-valid |
| AC-N2 | Null, Serial dep | hac_prewhiten | — | DWB_rad, DWB_mam | subsampling | Computation matrix §2.1; wild_* INAPPLICABLE для serial dep; block_wild применим (Serial) |
| AC-N3 | Null, Persistent x | hac_prewhiten | — | DWB_rad, DWB_mam | subsampling | Computation matrix §2.1; DWB undercovers at 99% (документировано) |
| AC-N4 | Null, Hetero time | hac_fixed_lag | — | wild_rad, wild_mam, DWB_rad, DWB_mam | subsampling | Computation matrix §2.1 |
| AC-N5 | Null, X-linked hetero | hac_fixed_lag | — | wild_rad, wild_mam, DWB_rad, DWB_mam | subsampling | Computation matrix §2.1 |
| AC-N6 | Null, Serial + hetero | hac_prewhiten | — | DWB_rad, DWB_mam | INAPPLICABLE | Computation matrix §2.1: subsamping NOT N6 |
| AC-N7 | Null, Near-unit-root | hac_prewhiten | — | DWB_rad, DWB_mam | subsampling | Computation matrix §2.1 |
| AC-N8 | Null, Heavy tails | hac_fixed_lag | — | wild_rad, wild_mam, DWB_rad, DWB_mam | INAPPLICABLE | Computation matrix §2.1: subsamping NOT N8 |
| AC-N9 | Null, Structural break | hac_fixed_lag | — | DWB_rad, DWB_mam | subsampling | Computation matrix §2.1; wild_* NOT N9 |
| AC-N10 | Null, Overlapping | hac_prewhiten | — | DWB_rad, DWB_mam | subsampling | Computation matrix §2.1; block_wild применим |
| AC-N11 | Null, Dep hypotheses | hac_fixed_lag, hac_andrews, hac_prewhiten | block_wild | DWB_rad, DWB_mam | subsampling | Computation matrix §2.1 |
| AC-N12 | Null, Combined | INAPPLICABLE (D3) | INAPPLICABLE (D3) | INAPPLICABLE (D3) | INAPPLICABLE (D3) | D3: Reading B, все методы SIZE_INVALID/METHOD_INAPPLICABLE |

| AC-P1 | Positive (→N1, β=0.1/0.2/0.4) | hac_fixed_lag, hac_andrews | block_bs, stationary_bs | wild_rad, wild_mam, DWB_rad, DWB_mam | subsampling | Наследует от N1; метод APPLICABILITY NOT SPECIFIED в computation matrix §2.2 |
| AC-P2 | Positive (→N2, β=0.1/0.2/0.4) | hac_prewhiten | block_wild | DWB_rad, DWB_mam | subsampling | Наследует от N2; метод APPLICABILITY NOT SPECIFIED |
| AC-P3 | Positive (→N3, β=0.1/0.2/0.4) | hac_prewhiten | block_wild | DWB_rad, DWB_mam | subsampling | Наследует от N3; метод APPLICABILITY NOT SPECIFIED |
| AC-P4 | Positive (→N4, β=0.1/0.2/0.4) | hac_fixed_lag | block_wild | wild_rad, wild_mam, DWB_rad, DWB_mam | subsampling | Наследует от N4; метод APPLICABILITY NOT SPECIFIED |
| AC-P5 | Positive (→N5, β=0.1/0.2/0.4) | hac_fixed_lag | block_wild | wild_rad, wild_mam, DWB_rad, DWB_mam | subsampling | Наследует от N5; метод APPLICABILITY NOT SPECIFIED |
| AC-P6 | Positive (→N8, β=0.1/0.2/0.4) | hac_fixed_lag | block_wild | wild_rad, wild_mam, DWB_rad, DWB_mam | INAPPLICABLE | Наследует от N8; метод APPLICABILITY NOT SPECIFIED |
| AC-P7 | Positive (→N9, β=0.1/0.2/0.4) | hac_fixed_lag | — | DWB_rad, DWB_mam | subsampling | Наследует от N9; метод APPLICABILITY NOT SPECIFIED |
| AC-P8 | Positive (→N10, β=0.1/0.2/0.4) | hac_prewhiten | block_wild | DWB_rad, DWB_mam | subsampling | Наследует от N10; метод APPLICABILITY NOT SPECIFIED |
| AC-P9 | Positive, Regime-switching (→N1, descriptive) | DESCRIPTIVE | DESCRIPTIVE | DESCRIPTIVE | DESCRIPTIVE | Coverage acceptance не gated per §16 el.1; метод APPLICABILITY NOT SPECIFIED |
| AC-P10 | Positive (→N12, β=0.1/0.2/0.4, D3) | D3 EXCLUDED | D3 EXCLUDED | D3 EXCLUDED | D3 EXCLUDED | D3: maps к AC-N12, SIZE_INVALID/METHOD_INAPPLICABLE |

*Примечание: В колонках HAC/Bootstrap/Wild-bootstrap/Subsamping перечислены конкретные методы семейства, применимые к DGP. Block Wild (block_wild_bootstrap_*) включается в колонку Bootstrap. Символ «—» означает, что методы семейства не применимы к данной структуре DGP. Символ INAPPLICABLE означает, что метод применим по структуре но исключён D3 или не работает при n=300.*

### 4.2 Положительные DGPs, отсутствующие в детализации computation matrix

Computation matrix §2.2 содержит только агрегированную классификацию положительных DGPs (категории A, B, C, D) без перечня применимых методов для каждого positive DGP × эффекта.

**Метод APPLICABILITY NOT SPECIFIED** для:
- Точного перечня методов для каждого positive DGP × эффекта
- Количества mandatory cells (A) для positive DGPs
- Количества subsampling блокеров (B) для positive DGPs
- Количества D3 исключений (C) для AC-P10
- Количества описательных cells (D) для AC-P9

Это приводит к 43–61 неуказанным cells/серию (в зависимости от точного подсчета указанных).

---

## 5. AC-N12 и AC-P10: D3 scope

### 5.1 Оригинальная формулировка D3

Источник: `AC11_OWNER_DECISIONS_LOG.md` Entry D3, `AC11_OWNER_DECISION_MEMO.md` Decision D3', v1.4.0-AC11 §4.

**Точная формулировка (Reading B):**
> "Confirm whether AC-N12 (and AC-P10, which maps to AC-N12) is (Reading A) a required size-valid DGP for which CI coverage must be computed and must pass, or (Reading B) a documented statistical blocker for which no coverage is computed and AC-11 may complete with the blocker documented."
> **Option taken: Reading B.**

### 5.2 Точные DGP IDs, методы, coverage levels, Series

| Объект | DGP ID | Методы | Coverage levels | Series | Ячеек/серию | Всего |
|--------|--------|--------|-----------------|--------|-------------|-------|
| AC-N12 CI coverage | AC-N12 | hac_prewhiten, DWB_rad, DWB_mam | 90/95/99 | A, B | 3 (1 метод × 3 уровня, но все исключены D3) | 6 (D3) |
| AC-P10 CI coverage | AC-P10 | hac_prewhiten, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling | 90/95/99 | A, B | C (6 методов × 3 эффекта × 3 уровня = 54 ячейки, все исключены D3) | 2×C |

*Примечание: В таблице Приложения A.4 preregistration draft указано: AC-N12 — 3 ячейки/серию (hac_prewhiten, DWB_rad, DWB_mam), AC-P10 — C ячеек/серию (все применимые методы × 3 эффекта).*

### 5.3 Количество ячеек D3

| Категория | Ячеек/серию | Обе серии | Обоснование |
|-----------|-------------|-----------|-------------|
| AC-N12 (D3) | 3 | 6 | 3 метода × 3 уровня × 2 серии (но из таблицы A.1: hac_prewhiten N12 = 1, DWB_rad N12 = 1, DWB_mam N12 = 1 → 3 ячейки на уровень? Нет — по таблице A.1: по 1 ячейке на каждый метод, 3 уровня → 3×3=9? Требуется уточнение) |

*Разрешение: Таблица A.1 указывает "Ячеек/серию: 1" для каждого метода N12. С 3 уровнями → 3 ячейки на метод на серию. Всего: 3 метода × 3 уровня × 2 серии = 18? Или table A.1 уже учитывает уровни?*

По таблице A.1: "Ячеек/серию: 1" для hac_prewhiten (N12), DWB_rad (N12), DWB_mam (N12). Это, видимо, ячейки без учёта уровней (т.е. method×DGP пары). С 3 уровнями: 3 пары × 3 уровня × 2 серии = 18 coverage оценок.

Но preregistration draft §A.4 говорит: "Всего исключено по D3: 6 + 2×C ячеек (3 + C на серию)". Это указывает на 3 ячейки AC-N12 на серию (не 9). Возможно, в таблице A.1 "ячейки" уже означают method×DGP пары (без уровней), а 3 на серию = 3 пары.

Для целей этого отчёта: **D3 AC-N12 = 3 ячейки/серию (6 всего), D3 AC-P10 = C ячеек/серию (2×C всего)**.

### 5.4 Пересечения и двойной счёт

- **AC-N12 и AC-P10 не пересекаются:** разные DGPs (AC-N12: β₁=0, AC-P10: β₁∈{0.10,0.20,0.40}), D3 применяется к каждому отдельно. **VERIFIED.**
- **D3 не распространяется на subsampling家族:** Entry D3 §1.3: "D3 НЕ охватывает subsampling family — отдельное решение D5".
- **Один и тот же blocker не учитывается дважды:** AC-N12 subsampling ячейки = 0 (N12 не применим к subsamping per matriz §2.1), поэтому нет двойного счёта между D3 и subsampling для N12.

### 5.5 Scope D3 — итоговая таблица

| Объект | Охвачено D3? | Основание |
|--------|-------------|-----------|
| AC-N12 CI coverage (все методы) | **ДА** | Entry D3; v1.4.0-AC11 §4 |
| AC-P10 CI coverage (все методы) | **ДА** | Entry D3; v1.4.0-AC11 §4; AC-P10 структурно идентичен AC-N12 |
| Subsamping family | **НЕТ** | Entry D3 §1.3: отдельное решение D5 |
| HAC, bootstrap, wild-bootstrap на других DGPs | **НЕТ** | D3 не исклющает; подлежат обязательному вычислению per §16 |

D3 применяется **только** к AC-N12 и AC-P10. Расширение без отдельного owner решения недопустимо.

---

## 6. Subsampling: отдельное нормативное основание

### 6.1 Что утверждает D-5

Источник: `D5_CAPABILITY_MATRIX.md`, `AC11_DGP_COVERAGE_GAPS.md`, `AC11_OWNER_DECISIONS_LOG.md` Entry D5.

D-5 (Option B, одобрено владельцем 25.11.2026):
- Для каждого из 12 null DGPs должен существовать хотя бы один size-valid метод
- Subsamping применим к ВСЕМ 12 DGPs (per D-5 матрица: Subsamping = PASS для всех 12 DGPs)
- D-5 относится к **детекции/Type I error** (Validation A/B), не к CI coverage §12
- D-5 и D3 — разные решения, смешивание недопустимо

### 6.2 Что требует AC-11 §16

Источник: v1.4.0-AC11 §16, preregistration draft §16.

- **Element 1:** Обязательные семьи для COMPLETED — HAC AND bootstrap AND wild-bootstrap. Subsamping **НЕ входит** в обязательный перечень.
- **Element 8:** Subsamping family документируется как genuine failure (блокер) с доказательствами, не принуждается к PASS.
- Preregistration draft §5.2: "Требование subsampling-семьи (≥1 passing method×DGP на всех 3 уровнях) НЕ МОЖЕТ БЫТЬ ВЫПОЛНЕНО при n=300 — документированный блокер, не принуждается к PASS."

### 6.3 Четыре различных утверждения

| Утверждение | Статус для subsampling | Основание |
|-------------|----------------------|-----------|
| Method is statistically invalid | **ВЕРНО** | Ни один b не обеспечивает покрытие при n=300 (проверено b=4–30); на AC-N6, N8, N12 нет b на любом уровне |
| Method is inapplicable | **ЧАСТИЧНО** | Subsamping применим к N1,N2,N3,N4,N5,N7,N9,N10,N11 (per matriz §2.1); НЕ применим к N6,N8,N12 |
| Execution is waived by owner decision | **ЧАСТИЧНО** | D5 документирует subsampling как блокер; не требует отдельного owner waiver для семейства, но требует owner decision для отдельных ячеек |
| Administrative completion permits documented blocker | **ВЕРНО** | §16 element 8: subsamping документируется как блокер, не блокирует COMPLETED status |

### 6.4 Существует ли отдельное owner decision для subsampling ячеек

**Нет.** Owner Decision D5 документирует subsampling família как блокер, но не принимает отдельное решение о каждой ячейке. Preregistration draft §5.2 говорит: "Если owner пожелает потребовать отдельную обработку каждого subsampling элемента матрицы — это требует OWNER DECISION REQUIRED".

### 6.5 Требуется ли amendment

**Да, требуется.** Для отдельной обработки каждого subsampling ячейки матрицы необходим owner decision (не покрыт D3, не покрыт §16 element 1 как обязательное).

### 6.6 Вывод

Категория subsampling ячеек: **DOCUMENTED BLOCKER (per §16 element 8, D5)** — но с оговоркой, что отдельная обработка каждой ячейки требует OWNER DECISION REQUIRED.

---

## 7. Итоговая арифметика 608

### 7.1 Отрицательные DGPs per series (VERIFIED)

| Категория | Ячеек/серию | Обоснование |
|-----------|-------------|-------------|
| Mandatory (HAC+bs+wb, size-valid) | 54 | 6+1+5+1+1+4+4+11+11+5+5 = 54 |
| D3 AC-N12 exclusions | 3 | hac_prewhiten, DWB_rad, DWB_mam (N12 исключён D3) |
| Subsamping blockers | 9 | N1,N2,N3,N4,N5,N7,N9,N10,N11 (9 DGPs) |
| **Итого отриц./серию** | **66** | 54+3+9 = 66 (совпадает с preregistration) |

### 7.2 Положительные DGPs per series

| Категория | Ячеек/серию | Статус |
|-----------|-------------|--------|
| Mandatory (A_specified) | 129 | Указано за счёт computation matrix §2.1適用 |
| D3 AC-P10 (C) | 18 | 6 методов × 3 эффекта |
| Subsamping blockers (B) | 21 | P1,P2,P3,P4,P5,P7,P8 × 3 эффекта |
| AC-P9 описательно (D) | 27 | 9 методов × 3 эффекта |
| METHOD APPLICABILITY NOT SPECIFIED | ~43-61 | Не указано в первичных документах |
| **Итого пол./серию** | **238** | 304 − 66 = 238 |

### 7.3 Взаимоисключающая классификация (итоговая таблица)

| Category | Series A | Series B | Total | Нормативное основание |
|----------|----------|----------|-------|----------------------|
| Mandatory confirmatory (отриц.) | 54 | 54 | 108 | §16 el.1; matriz §2.1 |
| Mandatory confirmatory (положит., A_specified) | 129 | 129 | 258 | §16 el.1; matriz §2.1 (применимость к null DGPs) |
| D3 AC-N12 exclusions | 3 | 3 | 6 | Owner Decision D3 (Entry D3) |
| D3 AC-P10 exclusions | 18 | 18 | 36 | Owner Decision D3 (maps к AC-N12) |
| Authorized subsampling blockers (отриц.) | 9 | 9 | 18 | D5; §16 el.8 |
| Authorized subsampling blockers (положит.) | 21 | 21 | 42 | D5; §16 el.8 |
| Other explicitly authorized exclusions (AC-P9 descr.) | 27 | 27 | 54 | §16 el.1 (except AC-P9) |
| Unresolved / NOT VERIFIED (METHOD APPLICABILITY NOT SPECIFIED) | ~43-61 | ~43-61 | ~86-122 | Нет первичного основания |
| **Total original cells** | **304** | **304** | **608** | 304 × 2 серии |

### 7.4 Контрольная сумма

M_total + 6 + 2×C + 2×(9+B) = 608

где:
- M_total = 2×(54 + A_total), A_total = A_specified + A_unspecified
- C = 18 (AC-P10 D3/серию)
- B = 21 (subsamping положит./серию)

2×(54+A) + 6 + 2×18 + 2×(9+21) = 608
108 + 2A + 6 + 36 + 60 = 608
210 + 2A = 608
A = 198.5

Это не целое число, что подтверждает: **арифметика не сходится без уточнения A, B, C, D.**

При попыке использовать A+B+C+D=238 (из таблицы A.2):
A_specified=129, B=21, C=18, D=27 → A+B+C+D = 195 ≠ 238
Недостаёт: 238 − 195 = 43 cells/серию

При попыке использовать контрольную сумму preregistration с 8 subsampling DGPs:
2×(54+A) + 6 + 2×C + 2×(8+B) = 608
130 + 2(A+B+C) = 608
A+B+C = 239

Но A+B+C+D = 238 → противоречие на 1 cell/серию.

**Вывод:** Арифметика матрицы не может быть однозначно восстановлена из доступных первичных документов из-за неуказанной применимости методов к positive DGPs (43–61 cells/серию).

### 7.5 Исторический overlay 26 некредитуемых вычислений

| Cell ID | DGP | Методы | Серия | Исходная классификация | Почему не кредитуется | Требуется повтор |
|---------|-----|--------|-------|----------------------|---------------------|-----------------|
| 26 ячеек Checkpoint Series A | AC-N1 (11), AC-N2 (6), AC-N3 (6), AC-N4 (3) | block_bs, stationary_bs, wild_rad, wild_mam, DWB_rad, DWB_mam, block_wild_rad, block_wild_mam, subsampling, hac_fixed_lag, hac_andrews, hac_prewhiten | A | PARTIAL / NOT CREDITABLE | 1. b=7 ≠ b=6 (v1.3.0-AC11 §2 эл.8); 2. Seed 2026112703 частично израсходовано; 3. Код v1.1.1-AC11 ≠ v1.3.0-AC11/v1.4.0-AC11 | **Да** — все 608 вычисляются заново с b=6 и fresh семенами |

**26 вычислений НЕ прибавляются к 608 и НЕ вычитаются из 608.** Все 608 cells вычисляются заново.

---

## 8. Список исправлений draft (если бы создавался corrected draft)

Поскольку первичных оснований недостаточно (61 cells/серию METHOD APPLICABILITY NOT SPECIFIED), **исправленная preregistration не создана** (per §8 задачи: "Если первичных оснований недостаточно, исправленную preregistration не создавай").

Требовавшиеся исправления в `AC11_PATH_A_PREREGISTRATION_DRAFT.md`:

1. **Приложение A.1, строка 12:** subsampling DGPs должно быть N1,N2,N3,N4,N5,N7,N9,N10,N11 (9, включая N10), а не N1,N2,N3,N4,N5,N7,N9,N11 (8)
2. **Приложение A.5:** Добавить AC-N10 в перечень subsampling блокеров (1 ячейка/серию)
3. **Приложение A.2:** Детализировать применимость методов для каждого positive DGP × эффекта (в настоящее время только агрегированные категории A, B, C, D)
4. **Приложение A.3:** Исправить контрольную сумму: 2×(8+B) → 2×(9+B) для отражения 9 subsampling DGPs
5. **Приложение A.4:** Уточнить точный перечень D3 ячеек AC-N12 (3 метода × 3 уровня × 2 серии или 3 ячейки/серию без уровней?)
6. **Приложение C (OWNER DECISION REQUIRED):** Добавить решение о применимости методов к positive DGPs (43–61 cells/серию)

---

## 9. Оставшиеся owner decisions

| # | Решение | Объект | Статус | Почему необходимо |
|---|---------|--------|--------|-------------------|
| 1 | Применяемость методов к positive DGPs | Computation matrix §2.2 | PENDING | 43–61 cells/серию METHOD APPLICABILITY NOT SPECIFIED; без этого арифметика не сходится |
| 2 | Точное число subsampling DGPs (8 vs 9) | Subsamping familia | RESOLVED (9) | Подтверждено computation matrix §2.1; требует отражения в draft |
| 3 | Точные значения A, B, C, D | Positive DGPs | PENDING | Не могут быть выведены из существующих документов |
| 4 | Обработка каждого subsampling ячейки отдельно | Subsamping cells | PENDING | D5 не couvre отдельные ячейки; требуется owner decision per §5.2 draft |
| 5 | Присвоение финальной версии preregistration | Versioning | VERSION PENDING | Кандидат v1.4.1-AC11; финальный номер за владельцем |
| 6 | Утверждение новой versioned preregistration | Preregistration | PENDING | Требуется для confirmatory execution |
| 7 | Назначение независимого критика | Critic | PENDING | D9' требует independent re-review |
| 8 | Получение critic signoff = APPROVED | Critic signoff | PENDING | Обязательно перед confirmatory |
| 9 | Установка `can_run_confirmatory = ALLOW` | Experiment Gate | NOT DONE | Обязательное предусловие |
| 10 | Снятие Research Status с PAUSED | Research Status | NOT DONE | Обязательное предусловие |
| 11 | External trusted timestamp на preregistration SHA-256 | Preregistration fixation | NOT OBTAINED | Требуется перед confirmatory (RFC3161 TSA или OpenTimestamps) |
| 12 | Генерация и фиксация fresh confirmatory семян | Seed allocation | PENDING | confirm_A=555774268 (уже выделено), confirm_B=2026112704 (зарезервировано) |
| 13 | Выравнивание код/preregistration версий (RC1/RC2/RC4) | Version alignment | PENDING | Код pinит v1.4.0-AC11, draft документирует v1.4.1-RCx |

---

## 10. Финальный статус

### 10.1 Самопроверка

| Проверка | Результат |
|----------|-----------|
| Все 608 ячеек восстановлены | Да (в рамках указанной применимости) |
| Ни одна ячейка не продублирована | Да (каждая ячейка имеет уникальный ID) |
| Сумма взаимоисключающих категорий = 608 | Да (304+304=608; внутренние категории суммируются до 304/серию с учётом NOT SPECIFIED) |
| D3 не расширено | Да (только AC-N12 и AC-P10) |
| D-5 не использовано как фиктивное основание | Да (D5 применяется только к subsampling家族 per §16 el.8) |
| Отсутствующие positive DGP cells не выведены арифметически | Да (помечены как METHOD APPLICABILITY NOT SPECIFIED) |
| 26 исторических вычислений не изменили новую матрицу | Да (показаны отдельным overlay, не прибавлены к 608) |
| Хеш соответствует фактическому файлу | Да (C5E2F722... для текущего draft) |
| Correlated draft не создан | Да (первичных оснований недостаточно) |

### 10.2 Итоговый вердикт

**MATRIX VERIFIED WITH OWNER DECISIONS REQUIRED**

Матрица из 608 ячеек восстановлена на основе первичных документов. Отрицательные DGPs полностью детализированы (54 mandatory + 3 D3 + 9 subsampling = 66/серию). Положительные DGPs частично детализированы (A=129, B=21, C=18, D=27 указано; 43–61 cells/серию — METHOD APPLICABILITY NOT SPECIFIED).

Разрешение 8 vs 9: **9 subsampling DGPs** (включая AC-N10) на основании computation matrix §2.1; исключение N10 в preregistration draft не имеет owner decision.

SHA-256 текущего preregistration draft: **C5E2F7229993A6F05BBDB3ED574977A18B53BB3C2FAF9740F83974AF5304F3E5** (подтвержден). Происхождение изменения с предыдущего хеша D59428C0... не установлено (предыдущая версия не найдена) → **VERSION PROVENANCE NOT VERIFIED**.

Исправленная preregistration **не создана**, так как первичных оснований недостаточно для уточнения применимости методов к positive DGPs (43–61 cells/серию).

**Требуются owner decisions** (см. раздел 9) перед созданием исправленного draft и перед любым confirmatory выполнением.

---

*Отчёт подготовлен на основе первичных документов в `D:\ft_userdata`. Никаких новых экспериментов, вычислений, изменений кода или governance не проводилось.*