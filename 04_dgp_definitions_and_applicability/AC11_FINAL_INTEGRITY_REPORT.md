# AC-11 — ИТОГОВЫЙ ОТЧЁТ (v1.4.1, после устранения противоречий)

**Дата:** 2026-11-29  
**Рабочая копия:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\`  
**Режим:** EXPLORATORY_ONLY; Research Status = PAUSED; stop files = STOP

---

## 1. Final verdict: coherent

После проведённых исправлений документ, код, манифест, release-lock, сайдбар и политика múltiples testing являются **взаимосогласованными (coherent)**. Циклическая зависимость SHA-256 устранена, самоссылка preregistration отсутствует, multiple-testing policy разделена на Variant A (Diagnostic-only) и Variant B (Claim-bearing), наследование size-validity положительными контролей честно ограничено (P9 не наследует), все comp_seed вызовы проверены, модульный счёт манифеста соответствует факту (9 executable modules), статус timestamp согласован (NOT OBTAINED), governance остаётся fail-closed.

Preregistration остаётся **DRAFT — NOT FROZEN**. Critic approval = PENDING. `can_run_confirmatory ≠ ALLOW`. AC-11 не объявлен COMPLETED.

---

## 2. Список исправленных несоответствий

| # | Несоответствие | Где исправлено | Суть исправления |
|---|----------------|----------------|------------------|
| 1 | **Циклическая зависимость SHA-256** (prereg → `_manifest_hash` → манифест → `ac11_runner_common.py` → `PREREGISTRATION_PINNED_SHA256` → prereg) | Новый файл `AC11_RELEASE_LOCK.json`; `ac11_runner_common.py` (+`verify_release_lock`); §0, §14, §18 prereg | Введён отдельный acyclic release-lock, связывающий prereg SHA-256, source manifest hash, code version, protocol version, task manifest hash, seed allocation identity. Lock НЕ входит в хешируемый набор исходных модулей (отсутствует в `AC11_SOURCE_MANIFEST_SHA256.json`). Проверка lock выполняется зафиксированной версией кода (`verify_release_lock`, fail-closed). Самоссылки нет: ни документ, ни манифест не содержат хэш замка; оба хэша записаны во внешний сайдбар `AC11_PREREGISTRATION_SHA256.txt`. |
| 2 | **Самохэш preregistration** (подозрение, что документ содержит свой SHA) | §14 prereg; сайдбар | Проверено фактические байты: документ НЕ содержит строку `CAEE9145…` и не содержит своего полного SHA-256 (самохэш отсутствует). SHA-256 документа reproducible из точных байт: `92ce9ada…`. Записан во внешний сайдбар. |
| 3 | **Противоречие multiple-testing policy** (§10 диагностика vs §2/§9/§17 acceptance/PASS/COMPLETED) | §2(el.12), §6, §9, §10, §17, §20, §21 prereg | Разделены две политики: **Variant A (Diagnostic-only)** — MC bands = скрининговые индикаторы, covered/total, точные биномиальные Clopper–Pearson интервалы (per-cell, без simultaneous family-wise coverage), запрещены family-level PASS / equivalence / validity claims; статусы `DIAGNOSTIC_RUN_COMPLETED` (не активирует `STATISTICAL_VALIDATION_APPROVED`). **Variant B (Claim-bearing)** — δ заранее, семья F, TOST, family-wise error control, без post-hoc отбора. Owner decision = PROPOSED/PENDING (не записано от имени владельца). |
| 4 | **Неверное заявление о наследовании size-validity положительными contrôle** (§6) | §6 prereg | Проверено по коду `dgp_ac.py`: AC-P1…P8 и AC-P10 структурно идентичны своим null-контролям (только β₁ меняется); студентизированный pivot-интервал эквивариантен к постоянному сдвигу β₁ → size-validity при β₁=0 переносится на β₁>0 для этих ячеек. **AC-P9 (regime-switching β₁(t)) — другая структура, НЕ наследует, требует отдельного обоснования** (descriptive only). |
| 5 | **Проверка всех comp_seed call sites** | run_ac11_confirmatory.py:239, 725–816; run_ac11_confirmatory_parallel.py:429, 907–1003, 1187, 1376 | Все вызовы передают реальное `beta1_true` (через `cfg["beta1_true"]`). Serial и parallel используют одинаковые аргументы и идентичную формулу. Семена различаются для эффектов 0.10/0.20/0.40 (btag=100/200/400). Коллизий нет: 278 задач, 278 уникальных comp_seed в каждой серии, пересечение A/B = 0, пересечение с базовыми/историческими семенами = 0. **Код НЕ содержит SeedSequence hierarchy**: `comp_seed` — закрыто-формулярное целое, передаваемое напрямую в `np.random.default_rng(int(seed))`; утверждение о SeedSequence hierarchy устранено из документа (§1, §2 el.20). |
| 6 | **Расхождение модульного счёта манифеста** (DRAFT: 10 executable modules; §14: 9) | §0, §6 header, §14, §18 prereg | Исправлено: **9 executable modules** + `_manifest_hash` (self-hash манифеста, не executable module). Оба JSON-манифеста (`SHA256_MANIFEST.json` и `AC11_SOURCE_MANIFEST_SHA256.json`) приведены к идентичному содержимому и соответствуют фактическим исходникам (все 9 хешей модулей сверены с файлами). |
| 7 | **Противоречие timestamp** (§15 vs §21) | §15, §18, §21 prereg | Статус внешнего trusted timestamp = **NOT OBTAINED**. Два владельческих варианта: (1) обязательный внешний TSA/OpenTimestamps timestamp; (2) явный owner waiver с документированием остаточного риска. Waiver не выбран за владельца. Фиктивный `AC11_TIMESTAMP_PROOF.md` не создан. Локальное время не выдаётся за TSA-фиксацию. |
| 8 | **Ложное утверждение "NumPy SeedSequence hierarchy"** (§1, §2 el.20) | §1, §2 el.20 prereg | Заменено на достоверное: `default_rng(int(seed))` напрямую от комп-сеида; иерархии SeedSequence в коде нет. |

---

## 3. Список оставшихся owner decisions (PROPOSED/PENDING, не принимались от имени владельца)

1. **Принятие Variant B (Claim-bearing)** вместо Variant A — owner decision остаётся PROPOSED/PENDING. Эквивалентный маржин δ для TOST не изобретён и не подогнан под результаты.
2. **Внешний trusted timestamp** — вариант 1 (обязательный TSA/OpenTimestamps) или вариант 2 (явный owner waiver с документированием остаточного риска) — выбирает owner. Пока статус = NOT OBTAINED.
3. **FREEZE preregistration v1.4.1-RC3-DRAFT** + запись SHA-256 — пока NOT DONE (документ DRAFT).
4. **Research Status lifted from PAUSED** — NOT DONE.
5. **`can_run_confirmatory = ALLOW`** — NOT DONE.
6. **Independent critic signoff = APPROVED** — PENDING (внешний критик).
7. **Пере-pinning `PREREGISTRATION_VERSION` в `ac11_runner_common.py`** с v1.4.0-AC11 на v1.4.1-RC3-DRAFT — требует отдельного согласованного действия управления (пока v1.4.0-AC11 остаётся governance anchor; release-lock является ациклическим мостом к RC3).

---

## 4. Точный список изменённых файлов

| Файл | Действие |
|------|----------|
| `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3/code/ac11_runner_common.py` | Изменён: добавлены константы `RELEASE_LOCK_FILENAME/VERSION/PROTOCOL`, `_manifest_content_hash()`, `verify_release_lock()` (fail-checked). Аддитивно, существующее поведение не изменено. |
| `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3/code/AC11_SOURCE_MANIFEST_SHA256.json` | Изменён: хеш `ac11_runner_common.py` (511b7e4c…→444338fd…), `_manifest_hash` (6d60b3fc…→e86c052e…). |
| `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3/code/SHA256_MANIFEST.json` | Изменён: приведен к идентичному с `AC11_SOURCE_MANIFEST_SHA256.json`. |
| `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3/AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` | Изменён: §0, §1, §2(el.20), §6, §9, §10 (Variant A/B), §14 (хеши, release-lock, 9 модулей), §15 (timestamp), §17 (PASS/COMPLETED split), §18 (changelog), §20, §21. |
| `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3/AC11_RELEASE_LOCK.json` | **Создан**: ациклический integrity anchor (prereg SHA, source manifest hash, code version, protocol version, task manifest hash, seed allocation identity). |
| `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3/AC11_PREREGISTRATION_SHA256.txt` | Изменён: записан SHA preregistration (92ce9ada…) + SHA lock (ea3582a8…). |
| `research_staging/AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3/tests/test_provenance.py` | Изменён: добавлены 3 теста release-lock (`test_release_lock_exists`, `test_release_lock_verifies_ok`, `test_release_lock_blocks_prereg_change`) + импорт `DGP_SIZE_VALID_CI, CONFIG`. |
| `tmp_ac11/comp_seed_audit.py` | Создан (вспомогательный скрипт аудита comp_seed, не часть релиза). |

**Не изменены:** `AC11_PREREGISTRATION_V1_4_0_AC11.md` (v1.4.0-AC11, FROZEN, SHA `f79afaf6…` unchanged), governance state, stop-файлы, Experiment Gate, owner permissions, исторический код.

---

## 5. Diff ключевых изменений

### `code/ac11_runner_common.py` (аддитивное)
```
+RELEASE_LOCK_FILENAME = "AC11_RELEASE_LOCK.json"
+RELEASE_LOCK_VERSION = "v1.4.1-rc3"
+RELEASE_LOCK_PROTOCOL = "v1.4.1-RC3-DRAFT"
+def _manifest_content_hash(manifest_path): ...  # пересчёт _manifest_hash над значениями модулей
+def verify_release_lock(lock_path, preregistration_path, manifest_path, ...):  # fail-closed верификация замка
```

### `AC11_SOURCE_MANIFEST_SHA256.json`
```
- "ac11_runner_common.py": "511b7e4cf09e3eb51205080bd5f7b5c016c3ef6f80bad490dc2056beb163e16a"
+ "ac11_runner_common.py": "444338fd6741f55c0ac32a1e70df0683fed795e2a51f1de775acaf094b2b1e03"
- "_manifest_hash": "6d60b3fc8ee3b78ae95bf0b530393fbd3d1fb7a58939baed0354bfb7267f0d29"
+ "_manifest_hash": "e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b"
```

### prereg §10 (фрагмент Variant A)
```
- Старая §10: "Cell-level coverage ... reported as diagnostic; the family-level claim is ... each have ≥1 passing method×DGP" (смешанное)
+ Новая §10: Variant A (Diagnostic-only) — MC bands = screening, covered/total, Clopper–Pearson per-cell, нет family-level PASS; Variant B (Claim-bearing) — δ, F, TOST, FWER, owner PROPOSED/PENDING.
```

### prereg §6 (фрагмент наследования)
```
- "Positive controls inherit size-validity from the corresponding null DGP"
+ "AC-P1…P8 and AC-P10 structurally identical to null counterparts (only β₁ changed); studentized-pivot CI equivariant to constant β₁ shift → size-validity at β₁=0 carries to β₁>0. AC-P9 (regime-switching) does NOT inherit — separate justification required."
```

---

## 6. Полный SHA-256 preregistration и sidecar

**SHA-256 preregistration** `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` (точные байты, воспроизводимо):
```
92ce9adaa119624b3143e61c89d72e4f08d1cd8b0a079c9c3554ab71436799d7
```

**PowerShell command + полный результат:**
```
PS> $bytes = [System.IO.File]::ReadAllBytes("D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md")
PS> ([System.Security.Cryptography.SHA256]::Create().ComputeHash($bytes) | ForEach-Object { $_.ToString("x2") }) -join ""
92ce9adaa119624b3143e61c89d72e4f08d1cd8b0a079c9c3554ab71436799d7
```
Совпадение с `AC11_PREREGISTRATION_SHA256.txt`: **да** (записано `92ce9ada…`). Документ не содержит своего собственного SHA (самохэш отсутствует).

**Sidecar `AC11_PREREGISTRATION_SHA256.txt`** записывает также:
- SHA-256 lock `AC11_RELEASE_LOCK.json`: `ea3582a81598327c868b57ee51383af2e5a692a3cd97883a5dee51836dfd546c`
- v1.4.0-AC11 (FROZEN, не изменён): `f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e`

---

## 7. Полный source manifest identity

`AC11_SOURCE_MANIFEST_SHA256.json` ≡ `SHA256_MANIFEST.json` (байтово идентичны).

| Module | SHA-256 | Сверено с файлом |
|--------|---------|------------------|
| ac11_runner_common.py | 444338fd6741f55c0ac32a1e70df0683fed795e2a51f1de775acaf094b2b1e03 | MATCH |
| dev_tasks.py | 0088ce796f4b4f25e054a6f2a92ee63cfa922b7aaa3405abde47ee3dd2e56a47 | MATCH |
| dgp_ac.py | dd2aa58c279e5a5fb6c7f8c85f8513361a8f642c3d3b473340b47698d0644e82 | MATCH |
| hypothesis_registry.py | ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61 | MATCH |
| run_ac11_confirmatory.py | ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f | MATCH |
| run_ac11_confirmatory_parallel.py | 6b1897858d944dc7d9f534bc7e7f5a41014b428cd28a304f3a473fec3ede809d | MATCH |
| run_main_wrapper.py | 52d234be034c2b639c5cdf941f3e6058b0a6c2c5dc17aeb04e6b8d22872c8345 | MATCH |
| stats_ac.py | f04913420cf597217c52a53ecab2780c296d9304d3e9cdd827a0fcfb1ec1dace | MATCH |
| stats_ac_ci.py | e242a2947c577787141f5135abc2b3605e5df48fefd31819ef5301153140027f | MATCH |
| `_manifest_hash` (self-hash, не модуль) | e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b | MATCH (пересчёт над значениями модулей) |

**Модулей executable: 9.** `_manifest_hash` не считается executable module. Оба манифеста идентичны и соответствуют фактическим исходникам.

---

## 8. Результат проверки циклических зависимостей

**До (цикл):** prereg `_manifest_hash` → манифест включает `ac11_runner_common.py` → файл содержит `PREREGISTRATION_PINNED_SHA256` (prereg SHA) → изменение prereg меняет хэш кода → меняет манифест → меняет `_manifest_hash` → меняет prereg SHA.

**После (ациклично):**
```
prereg doc  → свой SHA (сайдбар, не внутри документа)
lock файл   → свой SHA (сайдбар, не внутри замка)
lock        → {prereg SHA, source manifest hash, code version, protocol version, task manifest hash, seed allocation identity}
source manifest → {хеши модулей}  (lock НЕ включён)
code        → verify_release_lock(lock) — fail-closed
```
Цикл разорван: lock не хэшируется ни одним модулем/манифестом; код верифицирует содержимое замка против текущих файлов.

**Проверка предфлайта (в任何 изменение источника или preregistration вызывает отказ):**
- `verify_release_lock` → OK для подлинного комплекса (prereg + манифест + версии + семена + task manifest hash).
- Подмена prereg SHA в копии замка → **BLOCK** (mismatch).
- Отсутствующий замок → **BLOCK** (fail-closed).
- Неверная code_version → **BLOCK**.
- Изменение любого source модуля → меняется `_manifest_hash` манифеста → не совпадает с замком → **BLOCK** (fail-closed preflight).

---

## 9. Результат comp_seed collision audit (Task 5)

Машинно проверяемый отчёт (скрипт `tmp_ac11/comp_seed_audit.py`):

| Показатель | Значение |
|------------|----------|
| Всего задач (task keys, полный манифест) | 278 |
| Уникальных comp_seed (Series A) | 278 |
| Уникальных comp_seed (Series B) | 278 |
| Коллизий внутри Series A | 0 |
| Пересечение comp_seed A ∩ B | 0 |
| Совпадения A==B для одной и той же ячейки | 0 |
| Пересечения с базовыми/историческими семенами (2026112501/02/03, 2026112701/02/03/04, 555774268) | 0 |
| Положительные контрольные вызовы передают реальный beta1_true | Да (все call sites: `cfg["beta1_true"]`) |
| Serial и parallel одинаковые аргументы | Да |
| Семена отличаются для эффектов 0.10/0.20/0.40 | Да (btag=100/200/400) |
| SeedSequence hierarchy в коде | **Нет** — `default_rng(int(seed))` напрямую |

Примеры семян (AC-P1, block_bootstrap_studentized, Series A / Series B):
- β₁=0.0: 725041264 / 173661318
- β₁=0.10: 725041364 / 173661418
- β₁=0.20: 725041464 / 173661518
- β₁=0.40: 725041664 / 173661718
(AC-N1, β₁=0: A=725029264, B=173649318)

---

## 10. Результат positive-control invariance review (Task 4)

Проверено по коду `dgp_ac.py`:

| Положительный контроль | Основа | Только β₁ меняется? | Наследует size-validity? | Примечание |
|------------------------|--------|---------------------|--------------------------|------------|
| AC-P1 | `dgp_AC_N1_iid` | Да | Да | студентизированный pivot эквивариантен к сдвигу β₁ |
| AC-P2 | `dgp_AC_N2_ar1_errors` | Да | Да | ошибки независимы от β₁ |
| AC-P3 | `dgp_AC_N3_persistent_x` | Да | Да | x и eps независимы от β₁ |
| AC-P4 | `dgp_AC_N4_hetero_time` | Да | Да | σ(t) не зависит от β₁ |
| AC-P5 | `dgp_AC_N5_x_dependent_variance` | Да | Да | σ(|x|) не зависит от β₁ |
| AC-P6 | `dgp_AC_N8_heavy_tails` | Да | Да | t₅ innovations не зависят от β₁ |
| AC-P7 | `dgp_AC_N9_structural_break` | Да | Да | структурный разрыв не зависит от β₁ |
| AC-P8 | `dgp_AC_N10_overlapping` | Да | Да | MA-ошибки не зависят от β₁ |
| AC-P9 | `dgp_AC_P9_regime_effect` (самостоятельная) | **Нет** | **Нет** | regime-switching β₁(t), другая структура — требует отдельного обоснования |
| AC-P10 | `dgp_AC_N12_combination` | Да | Да (formally), но AC-N12 — SIZE_INVALID (Reading B) | покрытие не вычисляется (блокер) |

**Вывод:** наследование size-validity обосновано для AC-P1…P8 и формально для AC-P10 (через эквивариантность студентизированного pivot CI к сдвигу β₁). **AC-P9 помечено как требующее отдельного обоснования/проверки** — утверждение о наследовании не представлено как установленный факт.

---

## 11. Результат всех релевантных тестов и preflight checks

```
pytest tests/ -q
141 passed in ~3.3 s
```
Включая:
- `test_preflight.py` (STOP-файл, Experiment Gate, critic, owner auth, prereg identity v1.4.0-AC11, манифест, семена, коллизии, 4-тупл task identity, fail-closed checkpoint, зависимости)
- `test_seed_routing.py` (серии A/B/dev, блокировка 2026112703, формулы derive_dgp_seed/comp_seed, коллизии внутри серии)
- `test_manifest_gate.py` (DEFECT-015 манифест, все executable modules, source hash включает ac11_runner_common, Experiment Gate BLOCK без одобрения)
- `test_provenance.py` (хэш модулей, блокировка при изменении модуля, отсутствующий манифест, import_provenance_manifest, prereg SHA pinned, **3 новых теста release-lock**)

Preflight (fail-closed): изменение любого source модуля или preregistration → несовпадение хэшей манифеста/замка → BLOCK. Подтверждено тестами `test_release_lock_blocks_prereg_change` и `test_module_change_blocked`.

---

## 12. Точный текущий статус Gate, Research Status и STOP

| Элемент | Статус |
|---------|--------|
| Research Status | **PAUSED** (не sollevato) |
| `user_data/autonomous_stop.txt` | **STOP** (не изменён) |
| `user_data/data_acquisition_stop.txt` |存在 (STOP) |
| `can_run_confirmatory` | **≠ ALLOW** (`BLOCKED` в `exploratory_only_state.json`) |
| Critic approval (independent) | **PENDING** (внешний критик не APPROVED) |
| Preregistration v1.4.1-RC3-DRAFT | **DRAFT — NOT FROZEN** (SHA `92ce9ada…` записан в сайдбар) |
| External trusted timestamp | **NOT OBTAINED** (вариант owner: TSA или waiver, не выбран) |
| Experiment Gate | `can_run_confirmatory` возвращает BLOCK без critic APPROVED |
| Confirmatory A / B | **Не запущены** (запрещено п.0 задачи) |
| Monte Carlo перезапуск | **Не выполнялся** (запрещено п.0 задачи) |
| Новые семена | **Не генерировались** (запрещено п.0 задачи) |
| Семя 2026112703 | **Не использовано** (CONSUMED, запрещено) |
| v1.4.0-AC11 | **Не изменён** (SHA `f79afaf6…` unchanged) |

**Governance остаётся fail-closed.** Этап AC-11 завершён как согласованный кандидат v1.4.1 для независимой критической проверки. Confirmatory A/B не запускались, governance не менялся.
