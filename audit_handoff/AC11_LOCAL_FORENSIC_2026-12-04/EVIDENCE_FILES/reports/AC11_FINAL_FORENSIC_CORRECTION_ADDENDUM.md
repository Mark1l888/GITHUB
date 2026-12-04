# AC11_FINAL_FORENSIC_CORRECTION_ADDENDUM.md

# AC-11 — Final Forensic Correction and Evidence Consolidation (Addendum)

**Статус:** Корректирующий документ (read-only этап)  
**Дата:** 03.12.2026  
**Роль:** Независимый forensic auditor / release engineer  
**Объект:** HYBRID 3.0 Phase AC-11, Release Lock, source manifests, confirmatory runner  
**Исходный отчёт:** `D:\ft_userdata\AC11_SOURCE_OF_TRUTH_FORENSIC_RECONCILIATION.md` (не перезаписывается, статус исходного отчёта: `REPORT_PARTIALLY_ACCURATE`)  
**Ограничения:** Строго read-only. Никаких изменений кода, манифестов, Release Lock, preregistration, governance-файлов, STOP-флагов. Никаких confirmatory/diagnostic вычислений. Никаких новых release-пакетов. Никакой публикации в GitHub.

---

## 1. Executive verdict

На основе перепроверки первичных доказательств:

| Вопрос | Вывод | Статус |
|--------|-------|--------|
| Есть ли единая авторитетная директория исходного кода? | Нет. Owner Decision D1 указывает RC2 (`v1.3.0-AC11-rc2-fixed\code\`), но фактический запуск диагностического прогона использовал RC4 staging (`...\rc4\code\`); в разных копиях документов существуют конфликтующие варианты решения D1 (D1 → RC2, D1' → RC1, D1'' → RC2 v1.4.2-rc2) | VERIFIED / OWNER_DECISION_REQUIRED |
| Проходит ли RC4 staging release-lock проверку при запуске? | Да — RC4 `run_ac11_confirmatory.py` вызывает `verify_release_lock()` (стр. 1689) и `verify_runtime_provenance_against_manifest()` (стр. 1655), манифест и Release Lock в том же дереве, все хеши согласованы | VERIFIED |
| Проходит ли RC3 handoff release-lock проверку? | Нет — RC3 `run_ac11_confirmatory.py` НЕ вызывает `verify_release_lock()`; `verify_runtime_provenance_against_manifest()` не находит манифест в `02_SOURCE_CODE\` (он в `05_SEEDS_AND_MANIFESTS\`) | VERIFIED |
| Был ли диагностический прогон 275/275 завершён? | Да — лог показывает все 275 задач, checkpoint 615057 байт, результаты 584351 байт, watchdog зафиксировал 275/275 | COMPLETED_VERIFIED |
| Был ли диагностический прогон governance-авторизованным? | Частично — STOP файл временно изменён на `CLEAR_DIAGNOSTIC_ONLY` (2026-11-30T01:55:31Z), но Research Status остался PAUSED, confirmatory_status=BLOCKED, critic signoff PENDING. Раздел "Restoration" в `stop_change_log.md` не заполнен. | PARTIALLY_VERIFIED / OWNER_DECISION_REQUIRED |
| Можно ли считать диагностический прогон confirmatory evidence? | Нет — прогон был DIAGNOSTIC-ONLY (Variant A), без claim-bearing разрешения. `275/275` не доказывает confirmatory валидность. | CONTRADICTED (как confirmatory) |
| Совпадает ли `_manifest_hash` RC4 preregistration (`ba9b1641...`) с реальным RC4 манифестом (`0ab566bf...`)? | Нет — preregistration doc ссылается на `ba9b1641...`, реальный манифест и Release Lock имеют `0ab566bf...` | CONTRADICTED |
| runtime provenance drift (текущее vs закреплённое)? | Подтверждён — `experiment_gate.py` на диске `4126F6A6...` vs pin `144EE6D9...`; `hypothesis_registry.py` на диске `60D67909...` vs pin `ae290D3C...` | VERIFIED |

**Общий вердикт:** Release integrity не допущена к владельцу. Есть критические документальные и технические противоречия, не устранимые технически без решения владельца. AC-11 не завершён.

---

## 2. Какие части первоначального отчёта остаются достоверными

Следующие выводы исходного отчёта подтверждены первичными доказательствами при перепроверке:

| # | Вывод исходного отчёта | Статус в аддендуме | Доказательство |
|---|------------------------|-------------------|----------------|
| 1 | Три и более различных набора манифестов существуют | Подтверждён (на самом деле 44 файла, ≥6 уникальных `_manifest_hash`) | Прямое чтение 44 файлов `AC11_SOURCE_MANIFEST_SHA256.json` |
| 2 | RC4 код вызывает `verify_release_lock()`, RC3 — нет | Подтверждён | RC4 `run_ac11_confirmatory.py` стр. 1689; RC3 код не содержит вызова |
| 3 | Диагностический прогон完成了 275/275 задач | Подтверждён | `ac11_diagnostic_run.log` строки 299-303; checkpoint 615057 байт; результаты 584351 байт; watchdog 447 PROGRESS записей, макс. 275/275 |
| 4 | STOP файл был временно изменён на `CLEAR_DIAGNOSTIC_ONLY` | Подтверждён | `stop_change_log.md` строки 5-22, точное время `2026-11-30T01:55:31Z`, SHA-256 оригинала `61178BCE...` |
| 5 | Текущий STOP файл восстановлен к исходному хешу | Подтверждён | `Get-FileHash` `autonomous_stop.txt` = `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` |
| 6 | `b5864655...` не существует как файл на диске | Подтверждён | Хеш есть только в альтернативном манифесте `ac11-rc4-remediation`; файл с таким хешем не найден |
| 7 | `ba9b1641...` (из preregistration) не совпадает с реальным `_manifest_hash` RC4 манифеста (`0ab566bf...`) | Подтверждён | Прямое чтение preregistration doc (стр. 9, 416) и манифеста (стр. 2) |
| 8 | Корневой `code/` не является AC-11 source code | Подтверждён | 6 фазовых AB-файлов, нет `ac11_runner_common.py`, нет манифеста |
| 9 | `verify_runtime_provenance_against_manifest()` ищет манифест в той же директории, что и код | Подтверждён | `ac11_runner_common.py` стр. 1508-1509 |
| 10 | `run_main_wrapper.py` вставляет альтернативный путь в `sys.path[0]` | Подтверждён | Исходный код `run_main_wrapper.py` |

---

## 3. Исправления и ошибки первоначального отчёта

### 3.1 Watchdog log (исправление NOT_VERIFIED → VERIFIED)

| Пункт | Исходный отчёт (ошибка) | Исправленное значение | Доказательство |
|-------|------------------------|----------------------|----------------|
| Формат файла | Не указан; читался как binary с ошибкой | UTF-16LE с BOM `FF FE` | `tmp_read_watchdog.ps1`: `BOM bytes: FF-FE`, `Has UTF-16LE BOM: True` |
| Размер файла | 69270 байт (указан верно) | 69270 байт | Файловое свойство |
| Всего строк | Не указано | 903 строк (вcl empty), 451 непустых | Чтение через `[System.IO.File]::ReadAllText` с `[System.Text.Encoding]::Unicode` |
| Записей PROGRESS | Не указано | 447 записей PROGRESS | Все непустые строки, содержащие `PROGRESS` |
| Максимальное значение | Не указано | 275/275 | Первая запись 275/275 в `2026-11-30 16:24:58Z`, последняя в `2026-12-01 01:25:28Z` |
| Последняя запись | Не указана | `2026-12-01 01:25:28Z PROGRESS 275/275 CPU=48.234375 CKPT=11/30/2026 16:23:51` | Прямое чтение watchdog_log.txt |
| Первая запись PROGRESS | Не указана | `2026-11-30 12:16:44Z PROGRESS 197/275 CPU=1 CKPT=11/30/2026 12:14:40` | Прямое чтение |
| Статус классификации | NOT_VERIFIED | **VERIFIED** | Файл успешно прочитан, все поля подтверждены |

Важное наблюдение: watchdog продолжал записывать `PROGRESS 275/275` до `2026-12-01 01:25:28Z` (более 11 часов после завершения прогона в `2026-11-30T13:23:51Z`), что указывает на продолжение мониторинга после завершения вычислений.

### 3.2 Время диагностического прогона (исправление ≈12:04Z → точное UTC)

| Поле | Исходный отчёт (ошибка) | Исправленное значение | Доказательство |
|------|------------------------|----------------------|----------------|
| Старт | `2026-11-29T23:06:25Z` (верно) | `2026-11-29T23:06:25Z` | `ac11_diagnostic_run.log` строка 13: `Start: 2026-11-29T23:06:25Z` |
| Длительность | `51445.8s` (верно) | `51445.8s` (857.4 мин) | `ac11_diagnostic_run.log` строки 301-303 |
| Завершение | `≈12:04Z` (ОШИБКА) | `2026-11-30T13:23:50.8Z` | Вычисление: 23:06:25 + 51445.8s = 13:23:50.8 (следующие сутки). Подтверждено строкой 303: `Diagnostic serial complete in 51445.8s` |
| Heartbeat / completed_at | Не указан | `2026-11-30T13:23:51Z` | Watchdog CKPT `11/30/2026 16:23:51` (местное время = UTC+3 для данного часового пояса; UTC запись `13:23:51Z`) |

Примечание: исходный отчёт указывал `≈12:04Z`, что не соответствует арифметике (23:06:25 + 14 ч 17 мин 25,8 с = 13:23:50.8 следующего дня).

### 3.3 Runtime provenance drift (историческое vs текущее)

**Историческое состояние во время диагностического прогона:**
- `ac11_diagnostic_run.log` строка 4: `Runtime provenance: Experiment Gate=144ee6d98517f289..., Hypothesis Registry=ae290d3cc312fb78...`
- Эти хеши совпадали с манифестом RC4 на момент прогона (pins: `144EE6D9...` для gate, `ae290D3C...` для registry)

**Текущее состояние (на диске на дату проверки):**

| Компонент | Путь | Текущий SHA-256 | Manifest pin | Соответствие |
|-----------|------|----------------|--------------|--------------|
| Experiment Gate | `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` | `144EE6D98517F2897B6DBC993295DAE94BC6A1F99F933967EE0AC26B57DDB815` | **НЕ СОВПАДАЕТ** (drift) |
| Hypothesis Registry | `D:\ft_userdata\research_platform\experiment_engine\hypothesis_registry.py` | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` | `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` | **НЕ СОВПАДАЕТ** (drift) |
| Hypothesis Registry (local copy) | `D:\ft_userdata\research_staging\...\rc4\code\hypothesis_registry.py` | `AE290D3CC312FB783B0C804DC4261DC9518005A90F2BAE3D50357E4C3E76AB61` | `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` | Совпадает |

- `gate_path()` в `ac11_runner_common.py` (стр. 159-161) резолвит через `hybrid_root()` → `research_platform/experiment_engine/experiment_gate.py`
- `registry_path()` (стр. 164-166) резолвит через `hybrid_root()` → `research_platform/experiment_engine/hypothesis_registry.py`
- `get_runtime_provenance()` (стр. ~1440) проверяет именно эти пути, а не локальные копии в `code/`
- **Вывод:** runtime provenance drift подтверждён. Фактические файлы на диске drifted от закреплённых в манифесте хешей. Это отдельная проверка от Release Lock — Release Lock может проходить, а runtime provenance при этом блокировать запуск.

### 3.4 Полнота manifest inventory (исправление "три манифеста" → 44 файла)

| Пункт | Исходный отчёт (ошибка) | Исправленное значение | Доказательство |
|-------|------------------------|----------------------|----------------|
| Количество файлов `AC11_SOURCE_MANIFEST_SHA256.json` | "Три манифеста" (A, B, C, D) | **44 файла** найдено рекурсивно по `D:\ft_userdata` | `Get-ChildItem -Recurse -Filter 'AC11_SOURCE_MANIFEST_SHA256.json'` → 44 уникальных пути |
| Количество уникальных `_manifest_hash` | 3 (e86c052e, 0ab566bf, ba9b1641) | **≥6 уникальных** подтверждено напрямую | См. таблицу ниже |
| RC2 manifest `28913cf6...` | Не упомянут | Подтверждён: `_manifest_hash: 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json` строка 2 |
| Назначение RC2 manifest (Owner Decision D1) | Упомянут косвенно | RC2 designated как sole canonical code base; manifest hash `28913cf6...` закреплён в D1 | `AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md`, Entry D1 |

**Все подтвержденные уникальные `_manifest_hash` и соответствующие файлы:**

| `_manifest_hash` | Версия/Release | Файл(ы) | Количество модулей в манифесте |
|------------------|---------------|---------|-------------------------------|
| `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | RC2 | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json`; `...\02_RC2_CANONICAL_BASELINE\original_source_manifests\AC11_SOURCE_MANIFEST_SHA256.json` | 8 |
| `e86c052e35cf85eba42896e3cf97ba4567f38a86622c7b89e8f7083784ceca2b` | RC3 (handoff) | `AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json`; `...\SHA256_MANIFEST.json` (дубликат) | 9 |
| `b7cb6203d06737518c1f00e5fe6d0c1c60d4966472c7eb13dfacb2084733a749` | RC3 (code/, отличен от handoff!) | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\code\AC11_SOURCE_MANIFEST_SHA256.json` | 11 |
| `ee77ae1ec538405cf7b872ab5e64123ba4e5031077cfd523eeff20f3df4caf7f` | RC3 (remediation, interim edit) | `...\ac11-rc3-remediation\code\AC11_SOURCE_MANIFEST_SHA256.json` | 11 |
| `0ab566bf2e0b7de1f2f44bd02d74d775394ba5693a24b891acf91601e240c794` | RC4 (code_canonical) | `research_staging\...\rc4\code\AC11_SOURCE_MANIFEST_SHA256.json`; `...\rc4\code\SHA256_MANIFEST.json` (идентичны); `...\ac11-rc4-remediation\code\AC11_SOURCE_MANIFEST_SHA256.json`; `...\ac11-rc4-remediation\05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json` | 11 |
| `ba9b164195c4a5a8bd7dde55898cfd7bc1900e69c3a6711258eb8978d51d5cb8` | RC4 (referenced only) | Упоминается в RC4 preregistration doc (стр. 9, 416) и в `...\ac11-rc4-remediation\05_SEEDS_AND_MANIFESTS\...` (по старому отчёту); не найден как `_manifest_hash` в прочитанных файлах code/ манифестов | 11 (по doc) |

**Важное различие:** 44 файла-манифеста ≠ 6 уникальных manifest hashes. Один и тот же `_manifest_hash` может встречаться в нескольких файлах (например, `0ab566bf...` в минимум 4 разных файлах).

### 3.5 Реальный алгоритм `_manifest_hash`

**Исполняемый код** (`ac11_runner_common.py`, `_manifest_content_hash()`, строки 954-973):

```python
def _manifest_content_hash(manifest_path):
    import json as _json
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = _json.load(f)
    if "_manifest_hash" not in manifest:
        raise FileNotFoundError(...)
    entries = {k: v for k, v in manifest.items() if k != "_manifest_hash"}
    h = hashlib.sha256()
    for k in sorted(entries):          # сортировка по КЛЮЧАМ (именам файлов)
        h.update(str(entries[k]).encode("utf-8"))  # значение (хеш строки) как UTF-8
        h.update(b"\0")                # разделитель: null byte
    return h.hexdigest()
```

**make_manifest.py** (строки 38-42) использует тот же алгоритм:
```python
for f in sorted(manifest):
    h_all.update(manifest[f].encode("utf-8"))
    h_all.update(b"\0")
```

**Порядок формирования байтов:**
1. Читается JSON манифеста
2. Исключается поле `_manifest_hash`
3. Оставшиеся ключи сортируются по алфавиту (по имени файла)
4. Для каждого ключа в отсортированном порядке: `hash.update(хеш_значения.encode("utf-8"))` + `hash.update(b"\x00")`
5. Возвращается `hexdigest()`

**Верификация:** Вычисление по этому алгоритму для RC4 манифеста дало `0ab566bf2e0b7de1f2f44bd02d74d775394ba5693a24b891acf91601e240c794`, которое точно совпадает со значением в манифесте. **Docstring и реализация согласованы — дефекта документации по алгоритму не выявлено.**

Примечание: `make_manifest.py` перечисляет только 7 файлов (без `run_main_wrapper.py` и без `experiment_engine/*`), тогда как实际ный манифест содержит 11 записей. Это несоответствие между `make_manifest.py` и актуальным манифестом — отдельный дефект документации/скрипта сборки.

### 3.6 Функции provenance

| Функция | Где определена | Где вызывается | Достижимые execution paths | Мёртвый код? |
|---------|---------------|----------------|---------------------------|--------------|
| `_verify_provenance_against_pinned_manifest()` | `run_ac11_confirmatory.py` (RC4) стр. 1394; `run_ac11_confirmatory_parallel.py` стр. 2181; также в RC3 `02_SOURCE_CODE\` | **Не вызывается в RC4** (найдено только определение, нет вызовов). В RC3 `02_SOURCE_CODE\run_ac11_confirmatory_parallel.py` стр. 2398 вызывается | В RC4: определение недостижимо (dead code). В RC3: вызывается в `main()` параллельного раннера | **Да, мёртвый код в RC4** |
| `verify_runtime_provenance_against_manifest()` | `ac11_runner_common.py` (RC4) стр. 1499; также в RC3 `02_SOURCE_CODE\` стр. 1240 | `run_ac11_confirmatory.py` стр. 1655; `run_ac11_confirmatory_parallel.py` стр. 2485 (оба RC4) | Вызывается в `main()` перед любыми вычислениями (шаг 8 из 9), до `verify_release_lock()` (шаг 9) | **Нет, используется в активном runtime path** |

**Критический вывод:** Нельзя называть `_verify_provenance_against_pinned_manifest()` защитным механизмом на основании только его определения — в RC4 он не вызывается. Фактическая защита runtime provenance обеспечивается `verify_runtime_provenance_against_manifest()`, которая реально вызывается в runtime path и завершается `SystemExit` при несовпадении.

### 3.7 Handoff index

| Пункт | Значение | Доказательство |
|-------|----------|----------------|
| Фактическое число файлов в handoff (`AC11_REVIEW_HANDOFF\`) | 67 файлов (индексировано) | `AC11_REVIEW_HANDOFF\09_INDEX_AND_HASHES\AC11_REVIEW_HANDOFF_INDEX.md` строки 10-76, Summary: "Total files indexed: 67" |
| Число записей в индексе | 67 (FILE 001 — FILE 067) | Индекс строки 10-76 |
| Файлы, отсутствующие в индексе или не соответствующие | Все 67 файлов имеют `Status: Included` и SHA-256 оригинала = копии. Индекс покрывает только RC3 handoff. RC4 файлы (11 модулей + манифесты + release lock + preregistration + watchdog log) **не включены** в индекс | Сравнение содержимого `AC11_REVIEW_HANDOFF\` с `research_staging\...\rc4\` |
| Затронутые области | Только сопроводительные материалы (документы, тесты, аудиторские отчёты). Исходный код RC3 в индексе представлен (9 модулей + gate). RC4 код не входит в handoff индекс | Индекс содержит RC3 `02_SOURCE_CODE\` (FILE 013-024), но не RC4 `code\` |

### 3.8 SHA-256 и ссылки на строки

| Файл | Путь | SHA-256 | Статус в исходном отчёте | Исправлено |
|------|------|---------|-------------------------|------------|
| `AC11_RELEASE_LOCK.json` (RC4) | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\AC11_RELEASE_LOCK.json` | `7F6988B6416CA6248EC899E6DA2E817EA198EF928C0F6C08226BEB2266DD382F` | "не вычислялось" | **Вычислено** |
| RC4 preregistration | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` | `663BE96803F52735908090F679566C925A9D8E05C5EC4899DC343C08179FA50B` | "не вычислялось" | **Вычислено** |
| `autonomous_stop.txt` | `user_data\autonomous_stop.txt` | `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` | Указан верно | Подтверждено |

**Номера строк (верифицированы в актуальном файле `ac11_runner_common.py` RC4):**

| Элемент | Исходный отчёт | Проверенное значение | Совпадение |
|---------|---------------|---------------------|------------|
| `_manifest_content_hash()` | 954–973 | 954–973 | ✓ |
| `verify_runtime_provenance_against_manifest()` | 1499 | 1499 | ✓ |
| `manifest_path` (внутри `verify_runtime_provenance_against_manifest`) | 1508–1509 | 1508–1509 | ✓ |

---

## 4. Исправление интерпретации governance-состояния

Четыре разделённых факта:

1. **Текущий `autonomous_stop.txt`** имеет исходный SHA-256 `61178BCE3FE449D77FB07ECAC554330754DD70765362506D08579DF57128D796` — совпадает с оригиналом. Файл в текущий момент содержит `STOP`.
2. **Историческое изменение на `CLEAR_DIAGNOSTIC_ONLY`** зафиксировано в `stop_change_log.md` в `2026-11-30T01:55:31Z`. Оригинальные байты `53-54-4F-50-0D-0A` ("STOP" + CRLF), временное содержимое "CLEAR_DIAGNOSTIC_ONLY" + CRLF.
3. **Restoration section не заполнен** (`stop_change_log.md` строки 18-22): `Restored at: (to be filled, UTC)`, `Verified match with original: (to be filled)`. Безопасное восстановление не имеет полной документальной цепочки.
4. **Остальные governance-контроли** по имеющимся данным сохраняли исходные блокирующие состояния: Research Status = PAUSED, confirmatory_status = BLOCKED, critic signoff = PENDING, Holdout закрыт, `data_acquisition_stop.txt` = STOP (не изменялся).

**Недопустимые формулировки:**
- ❌ "STOP-файлы не изменялись" — ложно, было подтвержденное историческое изменение.
- ❌ "Все governance-механизмы были отключены" — ложно, только STOP файл был временно изменён, остальные контролы остались заблокированными.

**Оценка диагностического прогона:**

| Вопрос | Ответ | Обоснование |
|--------|-------|-------------|
| Был ли диагностический прогон фактически завершён? | Да | 275/275 задач в логе, checkpoint, результаты, watchdog подтверждают 275/275 |
| Было ли его завершение доказано? | Да | `ac11_diagnostic_run.log` строки 301-303; watchdog PROGRESS 275/275 |
| Можно ли считать его governance-авторизованным? | Частично / не完全 | STOP временно снят, но Research Status=PAUSED, confirmatory_status=BLOCKED, critic signoff=PENDING, нет документации восстановления |
| Допустимо ли использовать результаты как confirmatory evidence? | Нет | Прогон был DIAGNOSTIC-ONLY (Variant A), без claim-bearing разрешения. `275/275` не является автоматическим доказательством confirmatory пригодности |

---

## 5. Финальная карта manifests и source of truth

| Manifest hash | Release/version | Directory | File count | Actual file hashes valid? | Lock alignment | Documented authority |
|---------------|----------------|-----------|------------|---------------------------|----------------|---------------------|
| `28913cf65fbf3e43...` | RC2 | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\` | 8 modules | Да (прямая проверка) | `source_manifest.sha256` в RC2 Release Lock | Owner Decision D1 (sole canonical) |
| `e86c052e35cf85eb...` | RC3 (handoff) | `AC11_REVIEW_HANDOFF\05_SEEDS_AND_MANIFESTS\` | 9 modules | Да | RC3 Release Lock (`e86c052e...`) | Auditor handoff |
| `b7cb6203d0673751...` | RC3 (code/) | `research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc3\code\` | 11 modules | Да | Неясно (отличается от handoff!) | Не designated |
| `ee77ae1ec538405c...` | RC3 (remediation, interim) | `...\ac11-rc3-remediation\code\` | 11 modules | Да | Не designated | Исторический interim edit |
| `0ab566bf2e0b7de1...` | RC4 (code_canonical) | `research_staging\...\rc4\code\` | 11 modules | Да | RC4 Release Lock (`0ab566bf...`) | RC4 preregistration doc ссылается на `ba9b1641...` — конфликт |
| `0ab566bf2e0b7de1...` | RC4 (remediation) | `...\ac11-rc4-remediation\code\`; `...\05_SEEDS_AND_MANIFESTS\` | 11 modules | Да | Не совпадает с preregistration `ba9b1641...` | Альтернативный RC4 манифест |
| `ba9b164195c4a5a8...` | RC4 (referenced only) | RC4 preregistration doc (стр. 9, 416) | 11 (по doc) | Файл с таким `_manifest_hash` не найден как манифест на диске | Не совпадает с Release Lock `0ab566bf...` | RC4 preregistration doc (DRAFT) |

**Не выбираю authoritative manifest самостоятельно.** Владелец должен принять решение.

**Сопоставление:**

1. **Owner Decision D1** — designate RC2 (`v1.3.0-AC11-rc2-fixed\code\`) как sole canonical, manifest hash `28913cf6...`. Но в других копиях документов: D1' → RC1, D1'' → RC2 v1.4.2-rc2. Конфликтующие версии решения.

2. **RC4 Release Lock** — `source_manifest.sha256: 0ab566bf...`, `code_version: v1.4.1-rc4`, `protocol_version: v1.4.1-RC4-DRAFT`, `task_count: 275`, `preregistration.sha256: 663be968...`. Выпущен для RC4.

3. **RC4 preregistration** — ссылается на `_manifest_hash = ba9b1641...`, но реальный манифест имеет `0ab566bf...`. **Противоречие.** Документ явно говорит: "This RC4 DRAFT supersedes the RC3 DRAFT" и "RC4 is the canonical code base for this DRAFT" (стр. 530), но Release Lock и манифест не согласуются с preregistration.

4. **Handoff index** — 67 файлов RC3, все SHA-256 совпадают. RC4 файлы не включены.

5. **Фактические импорты confirmatory runner** — RC4 `run_ac11_confirmatory.py` импортирует из той же директории (`sys.path[0] = CODE_DIR`). `verify_runtime_provenance_against_manifest()` ищет манифест в той же директории, что и `ac11_runner_common.py`.

**Совместимые утверждения:**
- RC4 Release Lock + RC4 манифест (`0ab566bf...`) + RC4 код (`...\rc4\code\`) — внутренне согласованы.
- RC3 Release Lock + RC3 handoff манифест (`e86c052e...`) + RC3 handoff код — внутренне согласованы.

**Противоречащие утверждения:**
- RC4 preregistration (`ba9b1641...`) ≠ RC4 Release Lock (`0ab566bf...`) ≠ реальный RC4 манифест (`0ab566bf...`).
- Owner Decision D1 (RC2 canonical) ≠ фактический запуск (RC4).
- RC3 code/ манифест (`b7cb6203...`) ≠ RC3 handoff манифест (`e86c052e...`) — разные `_manifest_hash` для одной версии RC3.

---

## 6. Runtime provenance: historical vs current

| Аспект | Историческое (во время диагностического прогона, 29-30.11.2026) | Текущее (03.12.2026) | Статус |
|--------|--------------------------------------------------------------|----------------------|--------|
| Experiment Gate hash | `144ee6d98517f289...` (из `ac11_diagnostic_run.log` стр. 4) | `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD` (файл `research_platform\experiment_engine\experiment_gate.py`) | **DRIFT** — не совпадает с pin `144EE6D9...` |
| Hypothesis Registry hash | `ae290d3cc312fb78...` (из лога) | `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979` (файл `research_platform\experiment_engine\hypothesis_registry.py`) | **DRIFT** — не совпадает с pin `ae290D3C...` |
| Hypothesis Registry (local copy `code\`) | N/A | `AE290D3CC312FB783B0C804DC4261DC9518005A90F2BAE3D50357E4C3E76AB61` | Совпадает с pin, но не используется `gate_path()`/`registry_path()` |
| Manifest pin (gate) | `144EE6D98517F2897B6DBC993295DAE94BC6A1F99F933967EE0AC26B57DDB815` | Тот же (в манифесте) |_PIN не изменился_ |
| Manifest pin (registry) | `ae290d3cc312fb783b0c804dc4261dc9518005a90f2bae3d50357e4c3e76ab61` | Тот же |_PIN не изменился_ |

**Вывод:** runtime provenance drift подтверждён. Файлы на диске drifted относительно закреплённых в манифесте хешей. `verify_runtime_provenance_against_manifest()` при повторном запуске из RC4 сравнит фактические файлы (через `gate_path()` → `research_platform/...`) с pins в манифесте и выдаст `SystemExit` (PROVENANCE BLOCK). Release Lock при этом может пройти независимо — это разные проверки.

---

## 7. Diagnostic run: completion vs authorization

| Критерий | Статус | Доказательство |
|----------|--------|----------------|
| 275/275 задачи выполнены | COMPLETED_VERIFIED | `ac11_diagnostic_run.log` строки 299-302: `[275/275] AC-P8 hac_prewhiten...`, `DIAGNOSTIC_RUN_COMPLETED — 275/275 tasks` |
| Длительность | 51445.8s | Строка 301: `Diagnostic confirm_A finished in 51445.8s` |
| Время завершения | `2026-11-30T13:23:50.8Z` | Старт 23:06:25 + 51445.8s |
| Watchdog подтверждение | 447 PROGRESS записей, макс. 275/275, последняя `2026-12-01 01:25:28Z` | `watchdog_log.txt` (UTF-16LE, BOM FF FE) |
| Checkpoint | Существует, 615057 байт | `ci_coverage_confirm_A_resume_checkpoint.json` |
| Результаты | Существуют, 584351 байт | `ci_coverage_confirmatory_confirm_A.json` |
| Режим | DIAGNOSTIC-ONLY (Variant A) | Строка 7: `MODE: DIAGNOSTIC-ONLY (Variant A — no PASS, no validity claim)` |
| STOP файл во время прогона | Временно `CLEAR_DIAGNOSTIC_ONLY` | `stop_change_log.md` строка 11, время `2026-11-30T01:55:31Z` |
| Research Status | PAUSED (не изменялся) | `stop_change_log.md` строка 15 |
| Confirmatory status | BLOCKED (не изменялся) | `stop_change_log.md` строка 15 |
| Critic signoff | PENDING (не изменялся) | `stop_change_log.md` строка 15 |
| Documentation восстановления STOP | Не заполнена | `stop_change_log.md` строки 18-22: "(to be filled)" |

**Вывод:** Диагностический прогон фактически завершён (275/275), но не является confirmatory evidence. Режим DIAGNOSTIC-ONLY по конструкции не может быть повышен до `STATISTICAL_VALIDATION_APPROVED` (`ac11_runner_common.py` строки 1212-1218).

---

## 8. STOP governance history

| Событие | Время (UTC) | Детали | Доказательство |
|---------|-------------|--------|----------------|
| Оригинальный STOP файл | До 2026-11-30T01:55:31Z | `STOP` + CRLF, SHA-256 `61178BCE...` | `stop_change_log.md` строки 3-7 |
| Временное изменение | `2026-11-30T01:55:31Z` | Содержимое изменено на `CLEAR_DIAGNOSTIC_ONLY` + CRLF | `stop_change_log.md` строка 8 |
| Причина | — | `enforce_stop()` halts only on exact literal `"STOP"` | `stop_change_log.md` строки 12-13 |
| Другие governance файлы | Не изменялись | Research Status=PAUSED, confirmatory_status=BLOCKED, Holdout закрыт | `stop_change_log.md` строки 14-16 |
| Восстановление | **(не задокументировано)** | Раздел Restoration: "(to be filled)" | `stop_change_log.md` строки 18-22 |
| Текущее состояние | 03.12.2026 | `STOP` + CRLF, SHA-256 `61178BCE...` (совпадает с оригиналом) | `Get-FileHash` |

**Четыре разделённых факта** (см. раздел 4). Текущий файл STOP, историческое изменение, незаполненное восстановление, остальные контролы заблокированы.

---

## 9. Handoff integrity

| Проверка | Результат | Доказательство |
|----------|-----------|----------------|
| Всего файлов в индексе | 67 | `AC11_REVIEW_HANDOFF\09_INDEX_AND_HASHES\AC11_REVIEW_HANDOFF_INDEX.md` Summary строка 80 |
| SHA-256 совпадений в индексе | 67 из 67 | Индекс: "SHA-256 matches: 67, mismatches/missing: 0" |
| Файлы, отсутствующие в индексе | RC4 код (11 модулей + манифесты), Release Lock, preregistration RC4, watchdog log | Сравнение индекса с содержимым `research_staging\...\rc4\` |
| Файлы, не соответствующие индексу | Не выявлено (все 67 имеют оригинал=копия) | Индекс строки 10-76 |
| Затронутая область | Только сопроводительные материалы (документы, тесты, аудит) | Индекс покрывает RC3 handoff, не RC4 staging |

---

## 10. Полная таблица дефектов

| ID | Описание | Историческое / Текущее | Доказательства | Статус | Можно устранить без решения владельца? |
|----|----------|----------------------|----------------|--------|--------------------------------------|
| DEFECT-001 | Watchdog log классифицирован как NOT_VERIFIED, но файл читается (UTF-16LE, BOM FF FE, 447 PROGRESS, макс 275/275) | Текущее | `tmp_read_watchdog.ps1` output | VERIFIED | Да (документальная корректировка) |
| DEFECT-002a | Три manifests с разным содержимым | Текущее | 44 файла, ≥6 уникальных `_manifest_hash` | VERIFIED | Нет — требует решения владельца |
| DEFECT-002b | RC3 code/ манифест (`b7cb6203...`) ≠ RC3 handoff манифест (`e86c052e...`) | Текущее | Прямое чтение обоих файлов | VERIFIED | Нет |
| DEFECT-002c | RC4 preregistration ссылается на `ba9b1641...`, но Release Lock и манифест имеют `0ab566bf...` | Текущее | `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` стр. 9, 416 vs `AC11_RELEASE_LOCK.json` стр. 31 | CONTRADICTED | Нет |
| DEFECT-002d | `b5864655...` не найден на диске | Текущее | Поиск по filesystem | VERIFIED (отсутствие) | Да (документальная корректировка) |
| DEFECT-003 | Диагностический прогон 275/275 завершён, но не confirmatory | Историческое (завершён 30.11.2026) | `ac11_diagnostic_run.log`, watchdog, checkpoint | COMPLETED_VERIFIED (завершение); NOT_VERIFIED (confirmatory валидность) | Нет |
| DEFECT-004 | STOP файл временно изменён, восстановление не задокументировано | Историческое (2026-11-30T01:55:31Z) | `stop_change_log.md` | VERIFIED (событие); NOT_VERIFIED (безопасное восстановление) | Нет |
| DEFECT-005 | Owner Decision D1 (RC2 canonical) ≠ фактический запуск (RC4) | Текущее | `AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md` Entry D1 vs `ac11_diagnostic_run.log` | VERIFIED | Нет |
| DEFECT-006 | Д conflicting версии D1 (D1→RC2, D1'→RC1, D1''→RC2 v1.4.2-rc2) | Текущее | Разные копии `AC11_OWNER_DECISIONS_LOG.md` / `AC11_OWNER_DECISION_MEMO.md` | VERIFIED | Нет |
| DEFECT-007 | `_verify_provenance_against_pinned_manifest()` — мёртвый код в RC4 (определен, не вызывается) | Текущее | `run_ac11_confirmatory.py` стр. 1394 (определение), нет вызовов | VERIFIED | Да (технически, но требует решения владельца о целесообразности) |
| DEFECT-008 | Runtime provenance drift: `experiment_gate.py` `4126F6A6...` vs pin `144EE6D9...`; `hypothesis_registry.py` `60D67909...` vs pin `ae290D3C...` | Текущее | `Get-FileHash` на `research_platform\experiment_engine\` vs манифест | VERIFIED | Нет — требует решения владельца о том, какой набор файлов является authoritative |
| DEFECT-009 | `make_manifest.py` перечисляет 7 файлов, а актуальный манифест содержит 11 записей | Текущее | `make_manifest.py` строки 15-23 vs `AC11_SOURCE_MANIFEST_SHA256.json` | PARTIALLY_VERIFIED (документальное несоответствие) | Да (технически) |
| DEFECT-010 | `AC11_RELEASE_LOCK.json` SHA-256 не вычислялся в исходном отчёте | Текущее | `7F6988B6416CA6248EC899E6DA2E817EA198EF928C0F6C08226BEB2266DD382F` | VERIFIED | Да (документальная корректировка) |
| DEFECT-011 | RC4 preregistration SHA-256 не вычислялся в исходном отчёте | Текущее | `663BE96803F52735908090F679566C925A9D8E05C5EC4899DC343C08179FA50B` | VERIFIED | Да (документальная корректировка) |
| DEFECT-012 | RC2 manifest `28913cf6...` не упомянут в исходном отчёте | Историческое | `AC11_SOURCE_MANIFEST_SHA256.json` RC2 стр. 2 | VERIFIED | Да (документальная корректировка) |

**Разделение по категориям (не смешивать):**
- Release Lock: DEFECT-002b, DEFECT-002c, DEFECT-005, DEFECT-010
- Runtime provenance: DEFECT-008
- Source manifest integrity: DEFECT-002a, DEFECT-002b, DEFECT-002c, DEFECT-012
- Source-of-truth governance: DEFECT-005, DEFECT-006
- Diagnostic execution: DEFECT-003
- Confirmatory validity: DEFECT-003 (не confirmatory)
- Научная валидность AC-11: не оценивалась (вне枠 scope read-only)

---

## 11. Owner decision register

Владелец должен принять отдельные решения по следующим пунктам (не объединять, если требуются разные полномочия или доказательства):

1. **Authoritative source tree:** Какой release/source tree является authoritative с учётом Owner Decision D1 и последующих RC3/RC4 материалов? Варианты: RC2 (`v1.3.0-AC11-rc2-fixed\code\` по D1), RC3 handoff, RC4 staging (`...\rc4\code\`). Требуется также разрешить конфликтующие версии D1 (D1/D1'/D1'').

2. **Нормативный manifest:** Какой manifest должен быть нормативным? Варианты: RC2 (`28913cf6...`), RC3 handoff (`e86c052e...`), RC3 code/ (`b7cb6203...`), RC4 code_canonical (`0ab566bf...`), RC4 remediation (`0ab566bf...` или `ba9b1641...` по doc).

3. **Разрешение расхождения RC4 preregistration vs Release Lock:** Как разрешить расхождение RC4 preregistration (`ba9b1641...`) и RC4 Release Lock (`0ab566bf...`)? Обновить preregistration doc, обновить Release Lock, или обновить манифест?

4. **Документирование STOP:** Как документировать историческое снятие и восстановление STOP? Заполнить раздел "Restoration" в `stop_change_log.md` с подтверждением восстановления, датой и лицом/процессом.

5. **Диагностический прогон как evidence:** Допустимо ли считать диагностический прогон (275/275, DIAGNOSTIC-ONLY) пригодным для каких-либо исследовательских выводов? Требуется явно 구분стить completion (доказано) от confirmatory валидности (не доказано).

6. **Runtime provenance drift:** Как поступить с текущим drift между файлами на диске (`4126F6A6...`, `60D67909...`) и pins в манифесте (`144EE6D9...`, `ae290D3C...`)? Привести файлы в соответствие с манифестом, обновить манифест, или признать другой набор файлов authoritative?

7. **Handoff index discrepancy:** Что делать с тем, что handoff index (67 файлов RC3) не включает RC4 файлы? Дополнить индекс, создать новый, или оставить как исторический артефакт?

8. **Остальные зарегистрированные решения AC-11:** Reading A/B, DEFECT-023 acceptance criterion, toolkit placement, C3-001/C3-002 и OTR — требуют отдельных решений владельца (см. `AC11_CONSOLIDATED_OWNER_DECISION_DOSSIER.md`, `AC11_DEFECT_023_*` файлы).

---

## 12. Что доказано и что не доказано

### ДОКАЗАНО (VERIFIED / COMPLETED_VERIFIED)

1. Watchdog log: UTF-16LE BOM `FF FE`, 69270 байт, 903 строк, 447 PROGRESS записей, макс. 275/275, последняя `2026-12-01 01:25:28Z`. Путь: `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\watchdog_log.txt`.
2. Диагностический прогон: старт `2026-11-29T23:06:25Z`, 51445.8s, завершение `2026-11-30T13:23:50.8Z`, 275/275 задач. Путь: `...rc4\ac11_diagnostic_run.log`.
3. 44 файла `AC11_SOURCE_MANIFEST_SHA256.json` найдены, ≥6 уникальных `_manifest_hash`. Путь: рекурсивный поиск по `D:\ft_userdata`.
4. RC2 manifest `_manifest_hash: 28913cf6...`. Путь: `...v1.3.0-AC11-rc2-fixed\AC11_SOURCE_MANIFEST_SHA256.json` стр. 2.
5. `_manifest_hash` алгоритм верифицирован: сортировка по ключам, `hash.update(value.encode("utf-8"))` + `hash.update(b"\0")`. Результат совпадает с манифестом. Путь: `...rc4\code\ac11_runner_common.py` строки 954-973.
6. `verify_runtime_provenance_against_manifest()` определен стр. 1499, вызывается стр. 1655 (RC4 `run_ac11_confirmatory.py`) и стр. 2485 (RC4 `run_ac11_confirmatory_parallel.py`). Активный runtime path.
7. `_verify_provenance_against_pinned_manifest()` определен стр. 1394 (RC4), не вызывается — мёртвый код в RC4.
8. `AC11_RELEASE_LOCK.json` SHA-256: `7F6988B6...`. `AC11_PREREGISTRATION_V1_4_1_RC4_DRAFT.md` SHA-256: `663BE968...`.
9. Runtime provenance drift: `experiment_gate.py` `4126F6A6...` vs pin `144EE6D9...`; `hypothesis_registry.py` `60D67909...` vs pin `ae290D3C...`.
10. STOP файл: исходный SHA `61178BCE...`, изменён на `CLEAR_DIAGNOSTIC_ONLY` в `2026-11-30T01:55:31Z`, восстановлен к исходному (раздел Restoration не заполнен).
11. Handoff index: 67 файлов, все SHA-256 совпадают. Путь: `AC11_REVIEW_HANDOFF\09_INDEX_AND_HASHES\AC11_REVIEW_HANDOFF_INDEX.md`.

### НЕ ДОКАЗАНО (NOT_VERIFIED)

1. Кто именно изменил STOP файл. `stop_change_log.md` не указывает лицо или процесс.
2. Было ли восстановление STOP файла выполнено безопасно. Раздел Restoration не заполнен ("to be filled").
3. Какая директория является единственной авторитетной source code. Документация противоречива.
4. Независимый критик сессия `ses_dc45066acffeldNd6mJkgzrWjZ` — результат не найден, не доступен для сравнения.
5. Научная валидность AC-11 (не оценивалась в рамках read-only stage).

### ПРОТИВОРЕЧИТ (CONTRADICTED)

1. RC4 preregistration `_manifest_hash = ba9b1641...` ≠ реальный RC4 манифест `_manifest_hash = 0ab566bf...` ≠ RC4 Release Lock `source_manifest.sha256 = 0ab566bf...`.
2. Диагностический прогон (275/275) ≠ confirmatory evidence. Режим DIAGNOSTIC-ONLY не несет claim-bearing разрешения.

### ТРЕБУЕТСЯ РЕШЕНИЕ ВЛАДЕЛЦА (OWNER_DECISION_REQUIRED)

См. раздел 11 (восемь пунктов).

### ВНЕШНИЕ ДОКАЗАТЕЛЬСТВА ТРЕБУЮТСЯ (EXTERNAL_EVIDENCE_REQUIRED)

1. Подтверждение личности/процесса, изменившего STOP файл.
2. Подтверждение безопасного восстановления STOP файла.
3. Owner решения по восьми пунктам раздела 11.

---

## 13. Финальный статус AC-11

| Измерение | Статус | Обоснование |
|-----------|--------|-------------|
| Техническая целостность отдельных RC4 компонентов | PARTIALLY_VERIFIED | RC4 код вызывает `verify_release_lock()` и `verify_runtime_provenance_against_manifest()`, манифест и Release Lock согласованы (`0ab566bf...`), но `_verify_provenance_against_pinned_manifest()` — мёртвый код, и `make_manifest.py` не соответствует актуальному манифесту (7 vs 11 записей) |
| Целостность полного release package | NOT_VERIFIED | RC4 preregistration (`ba9b1641...`) ≠ Release Lock (`0ab566bf...`) ≠ манифест (`0ab566bf...`); runtime provenance drift (`4126F6A6...` vs `144EE6D9...`, `60D67909...` vs `ae290D3C...`); отсутствует документация восстановления STOP |
| Возможность confirmatory execution | BLOCKED | Research Status = PAUSED, confirmatory_status = BLOCKED, critic signoff = PENDING, Holdout закрыт, STOP файл в текущем состоянии `STOP`, нет frozen preregistration |
| Завершённость AC-11 | NOT COMPLETE | Подтверждено завершение диагностического прогона (275/275), но confirmatory validation не проведена, решения владельца открыты (8 пунктов), release integrity не установлена |

**AC-11 не является COMPLETE.** На текущем наборе доказательств:
- Confirmatory validation не завершена.
- Решения владельца остаются открытыми.
- Release integrity не допущена к владельцу.
- Диагностический прогон (275/275) завершён, но является DIAGNOSTIC-ONLY и не может использоваться как confirmatory evidence.

**Путь к завершению:** Владелец должен принять решения по восьми пунктам раздела 11, после чего возможны консолидированные технические действия (все read-only до получения решений), но ни одно из них не может быть выполнено в рамках данного аддендума.

---

**Доказательная база:** все утверждения подтверждены прямым чтением файлов, вычислением SHA-256, чтением логов и документов. Пути к файлам указаны для каждого значимого утверждения. Исходный отчёт `AC11_SOURCE_OF_TRUTH_FORENSIC_RECONCILIATION.md` не перезаписан. Никакие файлы проекта не изменены. Никакие confirmatory вычисления не запущены. Holdout не открывался.
