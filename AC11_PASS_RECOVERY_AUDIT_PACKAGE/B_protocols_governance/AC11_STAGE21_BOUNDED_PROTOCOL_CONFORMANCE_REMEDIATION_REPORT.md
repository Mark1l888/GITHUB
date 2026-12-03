# HYBRID 3.0 — AC-11: ОТЧЁТ STAGE 21 О ГРАНИЧЕННОЙ РЕМЕДИАЦИИ СООТВЕТСТВИЯ ПРОТОКОЛУ

**Проект:** HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
**Стадия:** 21 — BOUNDED PROTOCOL-CONFORMANCE REMEDIATION (ограниченная ремедиация A-P)  
**Владелец:** явное распоряжение владельца (OD-A … OD-F)  
**Дата:** 2026-12-03  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; `user_data/autonomous_stop.txt` = STOP; `can_run_confirmatory` = NOT ALLOW; critic signoff = PENDING  
**Отчёт (GitHub target):** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE21_BOUNDED_PROTOCOL_CONFORMANCE_REMEDIATION_REPORT.md`  
**Рабочая копия (ремедиация):** `D:\ft_userdata\AC11_STAGE21_WORK\code\` (отдельная копия T1; T1 НЕ изменён)  
**Канонический T1 (D1):** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`  
**Frozen preregistration:** v1.4.0-AC11, SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`  
**Frozen RC2 manifest aggregate:** `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` (8 файлов)  
**Статус аудита:** `PARTIALLY_REMEDIATED` (A-P выполнено в рамках авторизации; A-M/A-G/A-H отложены владельцем)

---

## 1. Исходная T1 identity и её сохранность

### 1.1 Каноническая идентификация (D1)
Owner Decision D1 назначает `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` (RC2) единственной канонической кодовой базой. T1 является external to git, не имеет git-блоба, но все восемь его raw LF-байт точно совпадают с зафиксированным манифестом `28913cf6…`.

### 1.2 Сохранность T1 (проверено после ремедиации)
T1 не был изменён, не переписан и не затронут какими-либо правками. Все исходные SHA-256 восьми файлов T1 идентичны манифесту и зафиксированы ниже.

| # | Файл | Исходный SHA-256 (T1) | Совпадает с манифестом `28913cf6…`? |
|---|---|---|---|
| 1 | `ac11_runner_common.py` | `df4ca44cd03b13cdf6060959b3f0616971725ba29fa855f1e1edbb9716197da2` | ДА |
| 2 | `dev_tasks.py` | `0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47` | ДА |
| 3 | `dgp_ac.py` | `dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82` | ДА |
| 4 | `run_ac11_confirmatory.py` | `f9601335ae5c56be0e6df4899203f0fd3766d9d0e3cee9a12e67cd33c4f353ec` | ДА |
| 5 | `run_ac11_confirmatory_parallel.py` | `88e1d4f4ccff43dcd8bf5732b523b4df7626a799f4ed2c22aad21df8760ee9f0` | ДА |
| 6 | `run_main_wrapper.py` | `52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345` | ДА |
| 7 | `stats_ac.py` | `f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace` | ДА |
| 8 | `stats_ac_ci.py` | `c2840c370518109c43d58e69a2ac214d32c8469e58c9dbd9ae82c8c0e6c2436e` | ДА |
| — | `_manifest_hash` (агрегат) | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | ДА |

`make_manifest.py` исключён из манифеста за D1/D7 (legacy-вспомогательный, не импортируется раннерами).

Вывод: **исходная T1 identity сохранена полностью**; все восемь файлов не изменены; манифест не переписан.

---

## 2. Исходные и изменённые SHA-256 файлов

Ремедиация выполнена на отдельной рабочей копии `D:\ft_userdata\AC11_STAGE21_WORK\code\`. Изменены только файлы, в которых доказаны дефекты A-P (версионные пины, семя confirm_A, имя preregistration, data_version/protocol в вызове Gate, пути обёртки, цель `source_content_hash_preregistration()`). Остальные 5 файлов не изменены.

| # | Файл | SHA-256 до (T1) | SHA-256 после (рабочая копия) | Изменён? |
|---|---|---|---|---|
| 1 | `ac11_runner_common.py` | `df4ca44c…` | `df4ca44c…` (без изменений) | НЕТ |
| 2 | `dev_tasks.py` | `0088ce79…` | `0088ce79…` (без изменений) | НЕТ |
| 3 | `dgp_ac.py` | `dd2aa58c…` | `dd2aa58c…` (без изменений) | НЕТ |
| 4 | `run_ac11_confirmatory.py` | `f9601335…` | `ece7f8de9f306666fc2ccfdb2de371c45206de9287b02a21663d56de70bf1820` | ДА |
| 5 | `run_ac11_confirmatory_parallel.py` | `88e1d4f4…` | `fa38590a8bb89ee12062e405da4aa1abbe29bb0989db8c3a6b2ab98def344ab4` | ДА |
| 6 | `run_main_wrapper.py` | `52d234be…` | `c0d9a600c61ab6c77ca21eb5ca4c7e938aca1ef8dc5bb1f929dbe558d2e8c` | ДА |
| 7 | `stats_ac.py` | `f0491342…` | `f0491342…` (без изменений) | НЕТ |
| 8 | `stats_ac_ci.py` | `c2840c37…` | `c2840c37…` (без изменений) | НЕТ |

**Важно:** `code\SHA256_MANIFEST.json` в рабочей копии **не перегенерирован** и по-прежнему содержит исторический агрегат `28913cf6…` со старыми хешами. Это намеренно: изменение манифеста/create новой идентичности относится к OD-C (новое кодовое identity после финального freeze), который отложен владельцем. Несоответствие манифеста и изменённых файлов задокументировано как известное состояние (§9, §10).

---

## 3. Список обнаруженных дефектов (A-P)

Ниже перечислены только те дефекты, которые доказаны как непосредственно нарушающие frozen preregistration v1.4.0-AC11 / Owner Decisions D1–D9. Каждому дефекту сопоставлен первичный источник требования, затронутые файлы и ожидаемое исправление. То, что не доказано как дефект, не исправлено.

| ID | Дефект (суть нарушения) | Первичный источник требования | Затронутые файлы | Ожидаемое исправление | Статус в рабочей копии |
|---|---|---|---|---|---|
| **P-1** | Неверные версионные пины: код ссылается на `v1.3.0-AC11` / `v1.1.1-AC11` вместо замороженной `v1.4.0-AC11` (CONFIG `phase`, `code_version`, `schema_version`). | Frozen preregistration v1.4.0-AC11 §0, §2, §18 (версионирование); D2 (v1.4.0-AC11 активна); D1 (RC2) | `run_ac11_confirmatory.py` (строки 116, 145, 146); `run_ac11_confirmatory_parallel.py` (124, 149, 150) | Пин `code_version`/`schema_version` → `v1.4.0-AC11-rc2`; `phase` → `v1.4.0-AC11` | ИСПРАВЛЕНО |
| **P-2** | Встроено consumed семя `confirm_A = 2026112703` (физически израсходовано, повтор запрещён) вместо выделенного D6 `555774268`. `confirm_B = 2026112704` верно (зарезервировано). | Frozen preregistration v1.4.0-AC11 §2 элемент 14, §19 (запрет повторного использования); D6 (seed allocation); §20 #7 | `run_ac11_confirmatory.py` (126, 1183); `run_ac11_confirmatory_parallel.py` (153, 1810–1830); `dev_tasks.py` (DEV_SEED=2026112701 — dev/cal, не_confirmatory, не тронут) | `confirm_A` → `555774268`; `confirm_B` оставить `2026112704`; `2026112703` не использовать | ИСПРАВЛЕНО |
| **P-3** | Неверное имя протокольного документа в вызове Gate: `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` вместо замороженного `AC11_PREREGISTRATION_V1_4_0_AC11.md`. | Frozen preregistration v1.4.0-AC11 §0 (имя документа), §20 (протокол); D2 | `run_ac11_confirmatory.py` (1154); `run_ac11_confirmatory_parallel.py` (1902) | `protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md"` | ИСПРАВЛЕНО |
| **P-4** | `source_content_hash_preregistration()` хэширует суперсидированный `AC11_PREREGISTRATION_V1_3_0_AC11.md` вместо замороженного v1.4.0-AC11 (§13 вызывает функцию в main(); §14 фиксирует хеш v1.4.0-AC11 до вычислений). Файл v1.3.0 существует в корне T1, v1.4.0 — нет. | Frozen preregistration v1.4.0-AC11 §13, §14; D7 | `run_ac11_confirmatory_parallel.py` (318–331; импортируется в serial через строку 64–68) | Цель функции → замороженный v1.4.0-AC11; 후보-пути; fail-closed при отсутствии | ИСПРАВЛЕНО (хэш теперь = `F79AFAF6…`, совпадает с frozen) |
| **P-5** | Неверный `data_version="v1.3.0-AC11"` в вызове Gate вместо `v1.4.0-AC11`. | Frozen preregistration v1.4.0-AC11 (data_version должна совпадать с активной версией); D2 | `run_ac11_confirmatory.py` (1148); `run_ac11_confirmatory_parallel.py` (1896) | `data_version="v1.4.0-AC11"` | ИСПРАВЛЕНО |
| **P-6** | `run_main_wrapper.py` жёстко задаёт пути вне T1 (`AC11_CI_COVERAGE_STAGING\code`, `HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code`), ни один из которых не является T1. Обёртка — запись #6 статического манифеста. | Stage 18 §4 A3 (Path correction); D1 (T1 каноничен); §14 (кодовый манифест ≡ реальным файлам) | `run_main_wrapper.py` (3–4) | Пути производятся от `__file__` (каталог обёртки = код T1) | ИСПРАВЛЕНО |
| **P-7** | `ExperimentGate()` конструируется без Registry и без `permitted_data_sources` → по умолчанию `registry=None`, пустое множество источников; `data_source="synthetic"` не проходит проверку #8. Статический прогноз: BLOCK (проверки 1,2,3,4,5,8). Gate не вызывался, runtime-вердикта нет. | Frozen §20 #3; D9; Stage 18 §7 (Audit D) | `run_ac11_confirmatory.py` (1145–1164); `run_ac11_confirmatory_parallel.py` (1893–1912) | Требуется OD-D (авторитетный Gate/Registry, `permitted_data_sources=["synthetic"]`) — **вне枠 A-P** | НЕ ИСПРАВЛЕНО (OD-D, см. §9) |
| **P-8** | Разнобой версий между serial и parallel раннерами (разные `code_version`/`schema_version`), нарушает §3.5 identical protocol parameters. | Frozen §3.5 (serial/parallel консистентность параметров) | `run_ac11_confirmatory.py` (145–146); `run_ac11_confirmatory_parallel.py` (149–150) | Единый пин `v1.4.0-AC11-rc2` в обоих раннерах | ИСПРАВЛЕНО |
| **P-9** | `source_content_hash_manifest()` хэшит 6 модулей (включая dev-only `dev_tasks`), опускает `run_main_wrapper.py` (который есть в статическом манифесте #6), не сравнивает результат с `28913cf6…`; Gate/Registry/hypotheses.jsonl не в runtime-хэше. | D7 (актуальные хеши импортируемых модулей); Stage 18 §4 A1/A2; §14 | `run_ac11_confirmatory_parallel.py` (268–315) | Включение обёртки в runtime-хэш — A-M/D7 (отложено, OD-D); сравнение с манифестом —後 freeze | НЕ ИСПРАВЛЕНО (A-M/D7, см. §9) |
| **P-10** | Устаревшая path-зависимая функция `source_hash()` вызывается для печати (стр. 1989 parallel), ссылается на копии в AC2025_CODE. | Гигиена происхождения (ND-P1-4); не используется для валидации | `run_ac11_confirmatory_parallel.py` (243–265, 1989) | Оставить как есть (не используется в валидации) — документовано как наблюдение | НЕ ИСПРАВЛЕНО (не является дефектом протокола) |

**Всего дефектов:** 10 (P-1…P-10), из них исправлено 8 (P-1…P-6, P-8; частично P-4 через цель функции). P-7, P-9 требуют OD-D/A-M и не входят в рамки A-P авторизации. P-10 не является дефектом протокола.

---

## 4. Точные ссылки на frozen requirements

| Требование | Положение | Суть | Связь с дефектами |
|---|---|---|---|
| Preregistration v1.4.0-AC11 §0 | ФИЗИЧЕСКИ frozen, SHA-256 фиксирован до вычислений | Документ утверждён, не является черновиком | P-1, P-3, P-4, P-5 |
| §2 элемент 14 | Семена: `confirm_A=555774268` (NEW), `confirm_B=2026112704` (RESERVED), `2026112703` CONSUMED, повтор запрещён | P-2 |
| §2 элемент 20 | `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2^31−1)` | Контекст семени (не тронут) |
| §13 | Checkpoint/resume: fail-closed валидация seed, source-code SHA-256, preregistration SHA-256; `source_content_hash_preregistration()` вызывается в main() | P-4 |
| §14 (строки 266–272) | SHA-256 preregistration v1.4.0-AC11 записано до вычислений; кодовый манифест ≡ реальным RC2 файлам; top-level манифест консистентен; proof of timestamp | P-1, P-4, P-6 |
| §16 | Девять конъюнктивных условий COMPLETED; #5 (SHA-256) и #6 (RC2) DONE; #1–#4, #7 NOT/UNCERTAIN | Контекст (не изменяется) |
| §20 | Семь предусловий; #5 (prereg SHA) DONE, #6 (RC2) DONE, #7 (семена) DONE формально; #1–#3 NOT DONE, #4 PENDING | P-2, P-3, P-5, P-7 |
| Owner Decision D1 | T1 канонический RC2, манифест `28913cf6…` | Контекст (не переоткрыт) |
| Owner Decision D2 | v1.4.0-AC11 новаяプリрегистрация, заменяет v1.3.0-AC11 | P-1, P-3, P-4, P-5 |
| Owner Decision D6 | Семена: 2026112703 consumed, 2026112704 reserved, 555774268 new Series A | P-2 |
| Owner Decision D7 | Hash всех импортируемых модулей, конфигураций, зависимостей раннера; fix хешей до вычислений | P-4, P-9 |
| Owner Decision D8 | Conditional confirmatory authorization (не ремедиация) | Контекст |
| Owner Decision D9 | Independent critic signoff APPROVED, self-approval barred | P-7 (контекст Gate) |

---

## 5. Исправления и обоснование каждого изменения

Все исправления применены **только** к рабочей копии `D:\ft_userdata\AC11_STAGE21_WORK\code\`. T1 нетронут. Каждое изменение направлено на приведение кода в соответствие с frozen preregistration v1.4.0-AC11 и Owner Decisions D1, D2, D6, D7. Статистические критерии, DGP-инвентарь, acceptance rules, семя-распределение (D6) и сам frozen preregistration **не изменены**.

### P-1 — Версионные пины (оба раннера)
- `run_ac11_confirmatory.py`: `"phase": ... (v1.1.1-AC11)` → `(v1.4.0-AC11)`; `"code_version": "v1.3.0-AC11-rc1"` → `"v1.4.0-AC11-rc2"`; `"schema_version": "v1.3.0-AC11-rc2"` → `"v1.4.0-AC11-rc2"`.
- `run_ac11_confirmatory_parallel.py`: `"phase": ... (parallel, v1.3.0-AC11-parallel-r1)` → `(parallel, v1.4.0-AC11)`; `"code_version"`/`"schema_version"` → `"v1.4.0-AC11-rc2"`.
Обоснование: код должен ссылаться на активную замороженную версию (D2), а не на суперсидированную v1.3.0-AC11 / v1.1.1-AC11.

### P-2 — Семя confirm_A (оба раннера)
- `"confirm_A": 2026112703` → `"confirm_A": 555774268` в CONFIG обоих раннеров; docstring семени и docstring `resolve_confirmatory_base_seed` приведены к актуальным значениям; `confirm_B = 2026112704` оставлен без изменений (зарезервировано).
Обоснование: `2026112703` физически израсходовано (D6, §2 эл.14, §19); повтор запрещён. Исправление align'ит код к уже выделенным D6 семенам — это не перераспределение семян, а устранение нарушения протокола.

### P-3 — Имя протокола в Gate (оба раннера)
- `protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md"` → `"AC11_PREREGISTRATION_V1_4_0_AC11.md"`.
Обоснование: Gate должен ссылаться на замороженный документ v1.4.0-AC11 (D2, §20).

### P-4 — Целевой документ `source_content_hash_preregistration()` (parallel, используется serial)
- Функция теперь ищет `AC11_PREREGISTRATION_V1_4_0_AC11.md` по кандидатам: `STAGING_WORKSPACE/...` и абсолютный путь к аудит-пакету `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md`; fail-closed (FileNotFoundError) если ни один не найден.
Проверено: функция возвращает `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` = frozen v1.4.0-AC11 SHA-256 `F79AFAF6…` (регистр не важен).
Обоснование: §13/§14 требуют хешировать именно v1.4.0-AC11; ранее хэшировался суперсидированный v1.3.0-AC11.

### P-5 — `data_version` в Gate (оба раннера)
- `data_version="v1.3.0-AC11"` → `data_version="v1.4.0-AC11"`.
Обоснование: версия данных должна совпадать с активной preregistration (D2).

### P-6 — Пути обёртки `run_main_wrapper.py`
- Убраны жёсткие пути `D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code` и `...\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code`; вместо них `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))` — каталог обёртки (код T1).
Обоснование: Stage 18 §4 A3 требует коррекции путей; обёртка должна импортировать раннер из дерева T1, а не из внешних рабочих директорий.

### P-8 — Serial/parallel консистентность версий
- Оба раннера теперь используют одинаковый `code_version` = `schema_version` = `v1.4.0-AC11-rc2`.
Обоснование: §3.5 требует идентичных протокольных параметров между serial и parallel.

### P-7, P-9, P-10 — не исправлены (см. §9, §10)
- P-7 (Gate без Registry/`permitted_data_sources`) требует OD-D — вне枠 A-P.
- P-9 (runtime-хэш обёртки, сравнение с манифестом) требует A-M/D7 — отложено.
- P-10 (декредитированный `source_hash()` для печати) не используется в валидации; не является дефектом протокола.

---

## 6. Полный diff review

Полный unified diff между T1/original и рабочей копией/remediated представлен ниже. Изменены только три файла: `run_ac11_confirmatory.py` (56 строк диффа), `run_ac11_confirmatory_parallel.py` (89 строк), `run_main_wrapper.py` (13 строк). Пять файлов (`ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `stats_ac.py`, `stats_ac_ci.py`) не изменены (диффа нет).

```
===== DIFF: run_ac11_confirmatory.py (56 diff lines) =====
--- T1/original/run_ac11_confirmatory.py
+++ work-copy/remediated/run_ac11_confirmatory.py
@@ -5,7 +5,7 @@
 (per v1.1.1-AC11 preregistration) on size-valid DGPs with constant β₁.


   Two independent confirmation series:

 -  Confirmatory A: seed 2026112703

 +  Confirmatory A: seed 555774268

    Confirmatory B: seed 2026112704

 ...
@@ -113,7 +113,7 @@
 # Configuration (v1.1.1-AC11 preregistration)
 ...
 -    "phase": "AC-11 CI-only confirmatory validation (v1.1.1-AC11)",
 +    "phase": "AC-11 CI-only confirmatory validation (v1.4.0-AC11)",
 ...
@@ -123,7 +123,7 @@
 ...
 -        "confirm_A": 2026112703,
 +        "confirm_A": 555774268,
          "confirm_B": 2026112704,
 ...
@@ -142,8 +142,8 @@
 ...
 -    "code_version": "v1.3.0-AC11-rc1",
 -    "schema_version": "v1.3.0-AC11-rc2",
 +    "code_version": "v1.4.0-AC11-rc2",
 +    "schema_version": "v1.4.0-AC11-rc2",
 ...
@@ -1145,13 +1145,13 @@
     gate = ExperimentGate()
     verdict = gate.can_run_confirmatory(
         hypothesis_id="AC-11-CI-COVERAGE",
-        data_version="v1.3.0-AC11",
+        data_version="v1.4.0-AC11",
         ...
         data_source="synthetic",
-        protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md",
+        protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
         ...

===== DIFF: run_ac11_confirmatory_parallel.py (89 diff lines) =====
--- T1/original/run_ac11_confirmatory_parallel.py
+++ work-copy/remediated/run_ac11_confirmatory_parallel.py
@@ -121,7 +121,7 @@
 # Configuration (v1.3.0-AC11, b=6 corrected)
 ...
 -    "phase": "AC-11 CI-only confirmatory validation (parallel, v1.3.0-AC11-parallel-r1)",
 +    "phase": "AC-11 CI-only confirmatory validation (parallel, v1.4.0-AC11)",
 ...
 -    # Development seed only — NOT confirmatory seeds 2026112703/2026112704
 +    # Development seed only — dev_seed (2026112701) is never a confirmatory
 +    # seed; confirmatory seeds are confirm_A=555774268, confirm_B=2026112704.
 ...
 -    "code_version": "v1.3.0-AC11-parallel-rc1",
 -    "schema_version": "v1.3.0-AC11-parallel-rc2",
 +    "code_version": "v1.4.0-AC11-rc2",
 +    "schema_version": "v1.4.0-AC11-rc2",
 ...
 -        "confirm_A": 2026112703,
 +        "confirm_A": 555774268,
         "confirm_B": 2026112704,
 ...
@@ -322,8 +323,21 @@
 ...
 -    # Locate preregistration v1.3.0-AC11 in the staging workspace.
 -    prereg_path = os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_3_0_AC11.md")
 +    # Locate frozen preregistration v1.4.0-AC11 (candidate locations, first existing wins).
 +    _prereg_candidates = [
 +        os.path.join(STAGING_WORKSPACE, "AC11_PREREGISTRATION_V1_4_0_AC11.md"),
 +        r"D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\B_protocols_governance\AC11_PREREGISTRATION_V1_4_0_AC11.md",
 +    ]
 +    prereg_path = None
 +    for _candidate in _prereg_candidates:
 +        if os.path.exists(_candidate):
 +            prereg_path = _candidate
 +            break
 +    if prereg_path is None:
 +        raise FileNotFoundError(
 +            "source_content_hash_preregistration: frozen preregistration v1.4.0-AC11 "
 +            "not found in any candidate location: " + "; ".join(_prereg_candidates)
 +        )
     if not os.path.exists(prereg_path):
 ...
@@ -1807,9 +1821,9 @@
 ...
 -    Per preregistration v1.3.0-AC11 §6 and §13, confirmatory series seeds
 -    come EXCLUSIVELY from CONFIG["seeds"][series]:
 -      confirm_A = 2026112703, confirm_B = 2026112704.
 +    Per frozen preregistration v1.4.0-AC11 §2 element 14 and §13,
 +    confirmatory series seeds come EXCLUSIVELY from CONFIG["seeds"][series]:
 +      confirm_A = 555774268, confirm_B = 2026112704.
 ...
@@ -1893,13 +1907,13 @@
     gate = ExperimentGate()
     ...
-        data_version="v1.3.0-AC11",
+        data_version="v1.4.0-AC11",
         ...
         data_source="synthetic",
-        protocol="AC11_PREREGISTRATION_V1_3_0_AC11.md",
+        protocol="AC11_PREREGISTRATION_V1_4_0_AC11.md",
         ...

===== DIFF: run_main_wrapper.py (13 diff lines) =====
--- T1/original/run_main_wrapper.py
+++ work-copy/remediated/run_main_wrapper.py
@@ -1,6 +1,8 @@
 """Wrapper to run run_ac11_confirmatory.main()."""
 import sys

-sys.path.insert(0, r'D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code')
-sys.path.insert(0, r'D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code')
+import os
+# Add the directory containing this wrapper (the canonical RC2 code dir) so the
+# staged runner is imported from this tree, not from an external workspace.
+sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

 import run_ac11_confirmatory
 run_ac11_confirmatory.main()
```

Полный дифф сохранён в `D:\ft_userdata\stage21_diff.txt`.

---

## 7. Выполненные тесты, команды и результаты

Все проверки статические и read-only. Никаких confirmatory-вычислений, численных эквивалентностей, вызовов Gate или доступа к holdout не выполнялось.

### 7.1 Проверка целостности T1 (до и после)
Команда: `Get-FileHash -Algorithm SHA256` для всех 8 файлов T1 и рабочей копии.
Результат: все 8 файлов T1 совпадают с манифестом `28913cf6…`; T1 не изменён; рабочая копия идентична T1 до правок.

### 7.2 Синтаксическая компиляция (все 8 файлов рабочей копии)
Команда: `py -m py_compile` (Python 3.12.10) для всех 8 `.py` файлов.
Результат: **ALL FILES COMPILE OK** — синтаксически корректны.

### 7.3 Read-only импорт-тест раннеров (без main(), без вызова Gate, без семян)
Скрипт: импорт `run_ac11_confirmatory_parallel.py` и `run_ac11_confirmatory.py` через `importlib.util` (рабочая копия), без вызова `main()` и `can_run_confirmatory`.
Результат:
- `parallel_CODE_VERSION = 'v1.4.0-AC11-rc2'` ✓
- `parallel_SCHEMA_VERSION = 'v1.4.0-AC11-rc2'` ✓
- `parallel_confirm_A = 555774268` ✓ (было 2026112703)
- `parallel_confirm_B = 2026112704` ✓
- `serial_CODE_VERSION = 'v1.4.0-AC11-rc2'` ✓
- `serial_SCHEMA_VERSION = 'v1.4.0-AC11-rc2'` ✓
- `serial_confirm_A = 555774268` ✓ (было 2026112703)
- `serial_confirm_B = 2026112704` ✓
- **ALL ASSERTIONS PASSED**

### 7.4 Проверка целевого хеша preregistration
Скрипт: вызов `source_content_hash_preregistration()` (рабочая копия).
Результат: `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e` = frozen v1.4.0-AC11 `F79AFAF6…` ✓ (регистр hex не важен). Ранее функция хэшировала суперсидированный v1.3.0-AC11.

### 7.5 Проверка отсутствия запрещённых значений
Греп по рабочей копии на `2026112703`, `v1.3.0-AC11` (в CONFIG/коде), `AC11_PREREGISTRATION_V1_3_0`: **нет совпадений** — оставшиеся вхождения только в исторических комментариях (указаны в §3, дефект P-1/P-2 комментарии, не влияют на выполнение).

---

## 8. Тесты, которые НЕльзя было безопасно запустить

Следующие наборы тестов не запущены, потому что их безопасность не доказана и/или они запрещены заданием:

| Тест / проверка | Причина отказа |
|---|---|
| `run_ac11_confirmatory.py` / `run_ac11_confirmatory_parallel.py` (вызов `main()`) | Вызывает `enforce_stop(STOP_FILE)` (остановится на `STOP`) и `ExperimentGate().can_run_confirmatory(...)` (вызов Gate; запрещён §5). Запуск initiate'ровал бы confirmatory-поток. |
| Числовая эквивалентность serial vs parallel (бэнчмарк `rtol=1e-12`, `atol=1e-15`) | Явно запрещён §5 ("Monte Carlo или numerical-equivalence computations") и §3.5 (статическое совпадение ≠ доказанная числовая эквивалентность). |
| Любые вычисления Confirmatory A/B | Запрещены §5; семена `555774268` / `2026112704` зарезервированы и не израсходованы. |
| Вызов Gate / `can_run_confirmatory` | Запрещён §5; Gate не запускался, runtime-вердикта нет. |
| Доступ к Protected Holdout / Phase G | Запрещён §5 и preregistration §1. |
| Запуск `can_run_confirmatory` / изменение `can_run_confirmatory` | Запрещён §5; значение NOT ALLOW сохранено. |
| Тесты из репозитория, нацеленные на `GITHUB_CLONE/code` или RC3-ожидания | Не применимы к T1 (разные деревья, Stage 18 §4 A3 / BLK-10); запуск потребует изменения тестов (вне A-P). |

---

## 9. D7 dependency inventory и незакрытые зависимости

D7 требует актуальные хеши импортируемых модулей, конфигураций и зависимостей раннера, но **не требует** автоматического включения всего в восьмифайловый immutable-манифест (mutable Registry-данные и среда не вставляются в манифест, §8 E1–E4, Stage 18 §8).

### 9.1 Разделение компонентов

| Категория | Компоненты | В восьмифайловом манифесте? | Статус учёта |
|---|---|---|---|
| Immutable RC2 executable code (8 модулей) | `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`, `stats_ac.py`, `stats_ac_ci.py` | ДА (все 8) | Учёт полный, хеши совпадают |
| Imпортируемые executable зависимости (раннеры) | `ac11_runner_common`, `dgp_ac`, `stats_ac_ci`, `stats_ac`, `dev_tasks`, `run_ac11_confirmatory_parallel` (+conditionally `run_ac11_confirmatory` в serial) | НЕТ (в манифесте только как файлы; runtime-хэш `source_content_hash_manifest()` охватывает их через `sys.modules`) | Частично — runtime-хэш есть, но не сравнивается с `28913cf6…` (P-9) |
| Gate (внешний, загружается T1) | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py`, SHA `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | НЕТ | Не учтён в раннере; требует OD-D |
| Registry (внешний) | `...\experiment_engine\hypothesis_registry.py`, SHA `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` | НЕТ | Не учтён; требует OD-D |
| Data store Registry | `...\experiment_engine\hypotheses.jsonl`, SHA `e4f031c3…`, 56 строк, нет записи `AC-11-CI-COVERAGE`, 0 APPROVED | НЕТ (mutable, не в immutable-манифест) | Требует OD-D |
| `gate_token` (загружается Gate内部) | External `8e62a5e3…`; tracked `173dbe49…` | НЕТ | Статус не определён; требует OD-D (под-решение OD-D (d)) |
| Конфигурации | CONFIG в раннерах (версии, семена, параметры) | Частично (в коде) | Учтено в §2 (P-1, P-2, P-5) |
| Runtime пакеты/среда | Python, NumPy, SciPy, env vars | НЕТ | Пробел E2 (Stage 18 §8 E2); не требуется §14 |
| Mutable Registry-данные | critic-записи, статус гипотезы | НЕТ (явно не в immutable-манифест, Stage 18 §8 E4) | Не в манифест |
| Execution/review artifacts | чекпоинты, результаты, рецензия критика | НЕТ | Arтефакты выполнения, не код |

### 9.2 Незакрытые зависимости (требуют будущих решений владельца)

1. **OD-D** — авторитетный Gate/Registry/data store/`gate_token` для T1; значение `permitted_data_sources=["synthetic"]`; регистрация гипотезы `AC-11-CI-COVERAGE` (data mutation, не фейк-ревью). Без OD-D нельзя закрыть P-7 (Gate wiring).
2. **OD-C** — решение о новом кодовом identity после финального freeze и регенерация манифеста (сейчас манифест `28913cf6…` не совпадает с изменёнными файлами).
3. **D7 полное замыкание** — runtime-хэш должен включать обёртку (уже в статическом манифесте, отсутствует в runtime) и Gate/Registry (требует OD-D); сравнение runtime-хэша с манифестом до запуска (`verify_runtime_provenance_against_manifest()` отсутствует в T1, есть только в T3).
4. **Среда (E2)** — Python/NumPy/SciPy версии не зафиксированы ни в каком манифесте (пробел E2, не требуется §14).

---

## 10. Статус по осям owner-решений (OD-A … OD-H)

| Ось | Решение владельца (из задания) | Статус ремедиации Stage 21 | Статус (эталон) |
|---|---|---|---|
| **A-P** — protocol-conformance corrections | AUTHORIZED | Все доказанные дефекты P-1…P-6, P-8 исправлены; P-4 подтверждён хэшем frozen preregistration | `REMEDIATION_COMPLETE_WITHIN_AUTHORIZED_SCOPE` |
| **A-M** — прочие изменения manifest-файлов | DEFERRED (кроме строго необходимого для A-P) | Путь обёртки (P-6) исправлен как строго необходимый для A-P; runtime-хэш обёртки (P-9) не тронут | `BLOCKED_BY_DEFERRED_OWNER_DECISION` |
| **A-G** — Gate / Registry / data store / provenance wiring | DEFERRED | Не тронут; P-7 задокументирована как зависимость OD-D | `BLOCKED_BY_DEFERRED_OWNER_DECISION` |
| **A-H** — optional hardening | DEFERRED | Не начато | `BLOCKED_BY_DEFERRED_OWNER_DECISION` |

**Общий статус Stage 21:** `PARTIALLY_REMEDIATED` — A-P выполнено в рамках авторизации; A-M/A-G/A-H отложены владельцем и не iniciрованы.

---

## 11. Оставшиеся §14 / §15 obligations

### §14 (SHA-256 fixation) — выполнено частично (локально)
- ✅ Preregistration SHA-256 v1.4.0-AC11 `F79AFAF6…` зафиксировано и подтверждено (Blob `aa61b566…`).
- ✅ Кодовый SHA-256 манифест `code\SHA256_MANIFEST.json` ≡ реальным RC2 файлам (T1 все 8 LF-байт совпадают).
- ✅ Top-level `AC11_SOURCE_MANIFEST_SHA256.json` консистентен с кодовым манифестом.
- ✅ Proof of timestamp записан (`AC11_TIMESTAMP_PROOF.md`, локальный; external TSA **NOT obtained** — не требуется §14 без реального подтверждения).
- ⚠️ После ремедиации рабочей копии манифест **не перегенерирован** (мешаетmodified файлам) — регенерация и новое identityawait OD-C после финального freeze.

### §15 (Independent reproduction) — НЕ выполнено (и не должно быть на Stage 21)
- ❌ Clean-room independent reproduction (отдельный ревьюер/аудитор, другая модель) — не начато.
- ❌ External pre-results timestamp на preregistration — не получен (локальный есть, external TSA не требуется §14, но §15 предполагает external fixation; решение владельца).
- ❌ Independent aggregate recomputation из per-DGP файлов — не начато.
- ❌ Фактическая serial/parallel numerical equivalence — не подтверждена (статическая консистентность есть, §12 ниже).

§15 не является предусловием Stage 21 и не запускался (§3.6, §5).

---

## 12. Аудит serial/parallel source parity (без заявления о numerical equivalence)

Статическая проверка исходников подтверждает **implementation parity** (не числовую эквивалентность):

| Элемент | Serial | Parallel | Статус |
|---|---|---|---|
| `ci_methods` (9 идентификаторов) | Идентичны | Идентичны | VERIFIED |
| `hac_methods` (3) | Идентичны | Идентичны | VERIFIED |
| `n_rep=10000`, `n=300`, `alpha=0.05` | Идентичны | Идентичны | VERIFIED |
| `n_bootstrap=2000`, `block_len=11`, `subsample_b=6` | Идентичны | Идентичны | VERIFIED |
| `ci_levels=[0.90,0.95,0.99]` | Идентичны | Идентичны | VERIFIED |
| `comp_seed` формула | Идентична | Идентична | VERIFIED |
| `code_version`/`schema_version` | `v1.4.0-AC11-rc2` | `v1.4.0-AC11-rc2` | VERIFIED (после исправления P-8) |
| DGP_SIZE_VALID_CI карта | Идентична | Идентична | VERIFIED |
| Кодовые формулы (stats_ac / stats_ac_ci) | Общие/дублируются | Импортируются неизменённо | VERIFIED (статически) |
| Checkpoint/result schema | Идентичны | Идентичны | VERIFIED (статически) |
| Coded equivalence assertion (rtol=1e-12, atol=1e-15) | Присутствует в бэнчмарке | Присутствует в бэнчмарке | Присутствие исходников VERIFIED |
| **Фактическая numerical equivalence (выполненный бэнчмарк)** | **Не запускался** | **Не запускался** | **NOT VERIFIED** (§3.5, §5: не запускать) |

Вывод: статический serial/parallel source parity **VERIFIED**; фактическая числовая эквивалентность **NOT VERIFIED** и не заявляется (требуется отдельно autoriséный запуск, не в рамках Stage 21).

---

## 13. Что требуется для OD-C, OD-D, OD-E и последующего release

### OD-C (новое кодовое identity)
- Требуется после финального freeze рабочей копии: регенерировать манифест (агрегат изменится, т.к. 3 файла изменены), назначить новое кодовое identity явно, archive'ить старый `28913cf6…` как исторический RC2. Не делать до финального freeze и владельческого решения.

### OD-D (авторитетный Gate/Registry/data store/gate_token)
- Требует Solutions: (a) точный путь + хеш авторитетного Gate; (b) путь + хеш Registry; (c) путь + правило снимка `hypotheses.jsonl`; (d) статус `gate_token`; (e) явное `permitted_data_sources=["synthetic"]`; (f) авторизация регистрации гипотезы `AC-11-CI-COVERAGE` (data mutation). Без OD-D нельзя закрыть P-7 и нельзя передать раннеру валидный Gate.

### OD-E (независимый критик)
- Назначение именованного независимого критика **после** финального freeze и регенерации манифеста; материал ревью: финальная байт-идентичность, манифест, frozen preregistration v1.4.0-AC11 `F79AFAF6…`, OD-D идентичность, пути доказательств. Владелец не выдаёт и не faixasnt verdict; critic записывает `critic_id`+`verdict`+`comment`+`timestamp`.

### Последующий release (после Stage 21, не в рамках Stage 21)
- Финальный source freeze → регенерация манифеста → OD-C identity → self-audit (§16 #6) → OD-E критик → проверка provenience рецензии → Release Lock `v1.4.0-AC11` + RC2 манифест → 6 предусловий pre-Gate → реальный Gate evaluation (§20 #3) → 7-условная post-Gate проверка → отдельные autoriséия Confirmatory A (`555774268`) и B (`2026112704`) → финальная аддикуация §16 (все 9 условий).
- Release Lock для `v1.4.0-AC11`+RC2 отсутствует (существуют только RC3/RC4 DRAFT, Release authority = BLOCKED).

---

## 14. Self-review и compliance statement (обязательная самопроверка)

Проверено перед публикацией:

1. **T1 не изменён** — все 8 исходных SHA-256 совпадают с манифестом; nenhuma правка в `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\`.
2. **Исходный RC2 manifest не переписан** — `SHA256_MANIFEST.json` содержит исторический агрегат `28913cf6…`.
3. **Frozen preregistration не изменена** — `AC11_PREREGISTRATION_V1_4_0_AC11.md` (Blob `aa61b566…`, SHA `F79AFAF6…`) нетронута.
4. **Семена не израсходованы** — `555774268` и `2026112704` зарезервированы и не использованы; `2026112703` остаётся consumed/prohibited.
5. **Gate не запускался** — `ExperimentGate` только загружается как определение класса при импорте; `can_run_confirmatory` не вызывался; runtime-вердикта нет.
6. **Registry не изменён** — `hypotheses.jsonl` не modifié; нет записи `AC-11-CI-COVERAGE`, 0 APPROVED.
7. **Нет незапрошенных изменений** — в рабочей копии исправлены только доказанные дефекты A-P (P-1…P-6, P-8); A-M/A-G/A-H не iniciрованы.
8. **Никакой critic signoff / critic_id / owner signature не сфабриковано**.
9. **Нет нового кодового identity** — OD-C не наступил.
10. **Research Status / STOP не изменены** — PAUSED / STOP сохранены.
11. **Release Lock не создан** — Release authority остаётся BLOCKED.
12. **Confirmatory A/B не запущены**; Monte Carlo / numerical equivalence не выполнялись.

Все утверждения в отчёте подтверждены первичными источниками: кодом T1/рабочей копии, frozen preregistration v1.4.0-AC11, Owner Decisions Log D1–D9, отчётами Stage 18–20, пересчётом SHA-256, компиляцией и read-only импорт-тестом.

**Итоговый статус аудита:** `PARTIALLY_REMEDIATED` — A-P выполнено в рамках авторизации OD-A; remaining obligations (OD-C, OD-D, OD-E, release, §15) ожидают будущих решений владельца.

*End of Stage 21 report.*
