# HYBRID 3.0 — STAGE 20: CROSS-DOCKET AUTHORITY SCOPE, NORMATIVE REQUIREMENTS AND PROVENANCE RECONCILIATION

**Режим: STRICT READ-ONLY. Никакой ремедиации, исполнения, Gate evaluation или принятия решений владельца.**

Проект: HYBRID 3.0 — Phase AC-11 CI Coverage Confirmatory Validation  
Рабочая директория: `D:\ft_userdata`  
Базовый коммит: `origin/main` = Stage 19 `227c979b1e08e728a64027bfaaa82364c0773ee2`  
Родитель Stage 19: Stage 18 `ec751971624a4656b62ef56bb01a74525800ff68`  
Путь отчёта: `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE20_CROSS_DOCKET_AUTHORITY_SCOPE_AND_PROVENANCE_RECONCILIATION.md`  
Дата: 2026-12-03  
Режим проекта: EXPLORATORY_ONLY; Research Status = PAUSED; `user_data/autonomous_stop.txt` = STOP; `can_run_confirmatory` = NOT ALLOW; critic signoff = PENDING; Release authority = BLOCKED; `OWNER_AUTHENTICITY` = NOT ESTABLISHED; `family_size = 633` = unapproved candidate.

---

## 1. Executive conclusion

Stage 19 завершён со статусом `BLOCKED_BY_UNRESOLVED_AUTHORITY`. Статус описательно верен: действительно存在тся нерешённая совокупность полномочий (Owner Trust Root E.1–E.11, Release authority BLOCKED, `OWNER_AUTHENTICITY` = NOT ESTABLISHED, `family_size = 633` unapproved candidate, OD-A–OD-F). Однако Stage 19 **не доказал**, что все эти обстоятельства являются блокерами одного и того же этапа жизненного цикла AC-11, и в нескольких пунктах преувеличил область их действия.

Основные поправки Stage 20 к Stage 19:

1. **E.1–E.5 (криптографический корень доверия)** — все одиннадцать остаются `OWNER DECISION`, ни одно не реализовано. Они **не требуются** для владельческо-авторизованной технической ремедиации, не требуются для §14 (SHA-256 фиксации) и не являются предусловием Release Lock. Они требуются только если владелец выберет путь Owner Trust Root для Confirmatory выполнения (путь C в модели A/B/C §8 Owner Trust Root пакета).
2. **E.6a–E.6d (методологический блок)** — отделены от криптографической безопасности. `family_size = 633` **не является** частью замороженной AC-11家族 (frozen v1.4.0-AC11); это unapproved candidate из Owner Trust Root approval payload (candidate_family_manifest.json, внешний staging, не в git), основанный на RC4 release lock (v1.4.1-rc4 DRAFT). Документ, связывающий этот candidate manifest с замороженным AC-11 task inventory, отсутствует. E.6d (утверждение новой versioned preregistration) при выборе владельцем **конфликтует** с целью получить исходный PASS по замороженной v1.4.0-AC11.
3. **E.7–E.11 (архитектура исполнения)** — все `OWNER DECISION`, не развёрнуты (trusted bootstrap, broker, consumed-ID ledger, runtime authenticated time, revocation — NOT ESTABLISHED). Требуются только на пути Confirmatory выполнения (если владелец реализует архитектуру), не блокируют ремедиацию.
4. **OD-F** — корректно классифицирован Stage 19 как optional hardening. §14 (фундаментальный текст) требует только: preregistration SHA-256, кодовый манифест (8 модулей RC2), консистентность top-level манифеста, timestamp proof. Environment identity, Registry snapshot, runtime dependency closure hash, CRLF Guard, signed artifacts, review↔manifest hash binding **не требуются §14**. BLK-08 (Stage 18 §11) указывает на реальный пробел provenience (нет environment identity,mutable registry не snapshotted), но это пробел E2/E4/E5 (усиление provenience), а не §14-предусловие PASS.
5. **Release authority = BLOCKED** — подтверждено: не существует Release Lock для `v1.4.0-AC11` / RC2. Существуют только RC3 (`v1.4.1-rc3` DRAFT, source_manifest `e86c052e…` = T3) и RC4 (`v1.4.1-rc4` DRAFT, `confirmatory_use_prohibited=true`, диагностический). D1 (T1 canonical RC2, манифест `28913cf6…`) остаётся действительным и **не аннулируется** отсутствием Release Lock.
6. **Stage 19 §2.1** утверждал, что `origin/main` = Stage 18 (`ec75197…`) и коммитов после Stage 18 нет. На момент проверки **текущий `origin/main` = Stage 19** (`227c979b…`); Stage 19 — лист без потомков. Утверждение Stage 19 устарело (написано до пуша Stage 19), но не является дефектом его первичных доказательств.

Итоговый статус Stage 20: **PARTIALLY_RECONCILED** — область действия большинства требований и стадий их применения установлена; часть (точный состав семьи F по E.6c, необходимость E.6d, вопрос о runtime dependency closure, выбор владельцем пути Owner Trust Root) остаётся неопределённой, так как зависит от будущих решений владельца, которых Stage 20 не принимает.

---

## 2. Git/repository state and source identity

### 2.1 Проверка первичных git-фактов (Section 2 требования Stage 20)

| # | Проверка | Результат | Источник |
|---|---|---|---|
| 1 | Stage 19 опубликован в `main` | **VERIFIED**: `origin/main` = `227c979b1e08e728a64027bfaaa82364c0773ee2` (точ Stage 19) | `git rev-parse origin/main` |
| 2 | Blob Stage 19 отчёта соответствует коммиту `227c979…` | **VERIFIED**: blob `bb0234f73dc42f511a2d0e8eeca6d4cc808aa578` находится в дереве Stage 19 по пути `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE19_OWNER_DECISION_MATRIX_AND_AUTHORIZATION_READINESS.md` | `git ls-tree -r 227c979b…` |
| 3 | SHA-256 отчёта (фактические байты файла) | `DF6DB8A19B8D037955E6C351C1DED0551CADACE39510A054AAB9A05659C04CEA` — совпадает с заявленным в задаче (байты файла на диске, CRLF checkout). Сырой blob (LF) хэшируется иначе: `A2031E9C81163441926E09AF9E012AD45CC8F057DE5A3858FA13A9D8EA476799`. Различие — line endings (core.autocrlf=true, `* text=auto`), описано Stage 19 §2.2. | `Get-FileHash` файла на диске; `git cat-file -p blob` |
| 4 | Stage 18 — родитель Stage 19 | **VERIFIED**: родитель `227c979b…` = `ec751971624a4656b62ef56bb01a74525800ff68` | `git cat-file -p 227c979b…` |
| 5 | Между Stage 18 и Stage 19 добавлен только один отчёт | **VERIFIED**: `git diff --stat ec75197… 227c979b…` → 1 файл, 378 строк вставок (`…STAGE19_OWNER_DECISION_MATRIX_AND_AUTHORIZATION_READINESS.md`), иначе ничего | `git diff --stat` |
| 6 | Нет новых Owner Decisions после Stage 19 | **VERIFIED**: `227c979b…` — лист без потомков (`git rev-list --children` показывает только родителя `ec75197…`, детей нет). OD Log blob `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` неизменен с Stage 18. | `git rev-list --children --all`; `git ls-tree` |
| 7 | Frozen preregistration, manifest, OD Log, STOP, Research Status не изменились между 18 и 19 | **VERIFIED**: между коммитами изменён только один отчётный файл; frozen preregistration blob `aa61b566debe3bf24114a0176e39f7f90df54167` (SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`), RC2 манифест `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` unchanged | `git diff --stat`; Stage 19 §2.2 |

### 2.2 Source identity (T1 / T2 / T3)

| Tree | Путь | Git-identitaet | RC2 манифест `28913cf6…`? | Статус |
|---|---|---|---|---|
| **T1** (D1 canonical RC2) | `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.3.0-AC11-rc2-fixed\code\` | нет (external to git) | **YES** — все 8 raw LF байт совпадают с манифестом | Канонический по D1 |
| **T2** (tracked mirror) | `…\D_code_technical\rc2_canonical_code\` | tracked, CRLF checkout | YES — LF-normalized = манифест | Зеркало, не канонично само по себе |
| **T3** | `…\02_SOURCE_CODE\` (+ `05_SEEDS_AND_MANIFESTS\AC11_SOURCE_MANIFEST_SHA256.json`, `e86c052e…`) | tracked | NO — 4 из 8 файлов расходятся | Другая идентичность; ссылается RC3/RC4 Release Lock, не D1/D7 |

Двенадцать RC2-модулей (восемь исполняемых + общие): `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py` (entry #6 статического манифеста, отсутствует в runtime `sys.modules` хэше), `stats_ac.py`, `stats_ac_ci.py`. `make_manifest.py` исключён (legacy helper, не импортируется раннерами). Агрегат `_manifest_hash` = `28913cf6…` воспроизводится в памяти по алгоритму `make_manifest.py`.

External Gate / Registry (реально загружаются T1, но не owner-designated):
- External Gate `D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py` SHA-256 `4126F6A68C89DAEFEA8BE8C5A107A4DA351CAB80098FCD64F7A3DE4C72F739CD`
- External Registry `…\hypothesis_registry.py` SHA-256 `60D679092055BCD0774FCF8864139E76799022C2912917F6403FFF2CAE737979`
- Data store `…\hypotheses.jsonl` SHA `e4f031c3…`, 56 строк, нет записи `AC-11-CI-COVERAGE`, 0 APPROVED рецензий

Tracked Gate/Registry (auditable, не автоматически авторитетны для T1):
- Tracked Gate `d906f28ba455ed4d49e58bacbb3a81efb2c3e1d509bc7d0bf56de9abbeed54d0`
- Tracked Registry `776257065e1647a62aa04c92bf7bd7182943adf5e54ce99ff215557dc7f61b08`

### 2.3 Уточнение относительно утверждения Stage 19 §2.1

Stage 19 §2.1 сообщает `origin/main` = Stage 18 и отсутствие коммитов после Stage 18. Это было верно **на момент написания отчёта** (до пуша Stage 19). На момент Stage 20 `origin/main` = Stage 19 (`227c979b…`). Это хронологический артефакт отчётности, а не дефект первичных доказательств Stage 19. Упоминается для точностиSection 2.

---

## 3. Primary-source inventory (первичные источники)

Все пути приведены относительно дерева коммита Stage 19 `227c979b…` (git), за исключением внешних staging-путей, указанных явно.

| # | Артефакт | Путь (репозиторий Stage 19) | Git blob | Релевантные строки/разделы |
|---|---|---|---|---|
| P1 | Stage 19 отчёт | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE19_OWNER_DECISION_MATRIX_AND_AUTHORIZATION_READINESS.md` | `bb0234f73dc42f511a2d0e8eeca6d4cc808aa578` | Все разделы (файл SHA-256 `DF6DB8A1…`) |
| P2 | Stage 18 отчёт | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_STAGE18_STAGE17_ERRATA_AND_OWNER_DECISION_READINESS_AUDIT.md` | — (commit `ec75197…`) | §8 E1–E5 (проvenience слои); §11 BLK-01…BLK-15, BLK-08; §10 OD-A–OD-F matrix; §11.1 §16 матрица; §11.2 §20 матрица; §6 C2–C3 последовательность |
| P3 | Frozen preregistration v1.4.0-AC11 | `01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_0_AC11.md` | `aa61b566debe3bf24114a0176e39f7f90df54167` | §0 (цель, D1–D6); §2 (элементы, в т.ч. #14 семена); §5 (классификации); §6 (матрица); §10 (multiple testing); §11 (seed policy); §13 (checkpoint/provenance); **§14 (SHA-256 fixation, строки 266–272)**; §15 (reproduction); **§16 (9 условий COMPLETED, строки 285–309)**; §17 (changelog); §20 (7 предусловий, строки 362–374) |
| P4 | Owner Decisions Log (operative) | `01_PREREGISTRATION/AC11_OWNER_DECISIONS_LOG.md` (также `04_GOVERNANCE/`, `B_protocols_governance/`) | `337bae45428ce7e3ca09e20cca56c5bc576d2aaf` | **D1** строки 19–36 (T1 canonical RC2); **D6** 110–129 (семена); **D7** 133–147 (SHA-256, "Include all imported modules…"); **D8** 151–164 (conditional confirmatory authorization); **D9** 168–182 (critic signoff); summary таблица строки 186–201 |
| P5 | Multiple Testing Policy | `01_PREREGISTRATION/AC11_MULTIPLE_TESTING_POLICY.md` | — | §1 (claim-bearing family F); §2 (cell vs family); §4 (false acceptance, TOST, δ — open item); §6 (formal claim-bearing rule); §7 (open items); §8 (versioning) |
| P6 | Owner Trust Root — Owner Decision Briefing (E.1–E.11) | `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` (корень worktree Stage 19) | — | STATUS ZERO (стр. 8–22); §1.1 источники; §1.2 категории (исправленные противоречия P1–P4, нереализованные контроли, NOT ESTABLISHED, BLOCKED U5–U10); **§2 E.1–E.5**; **§3 E.6a–E.6d**; **§4 E.7–E.11**; §6 итоговая таблица E.1–E.11; §7 итоговый вердикт (7.3 блокеры U5–U10, 7.4 что потребуется после E.1–E.11, 7.5 почему E.1–E.11 ≠ разрешение на Confirmatory); §8 self-review; §9 READ-ONLY |
| P7 | Owner Trust Root — Final Decision Package | `AC11_OWNER_TRUST_ROOT_FINAL_DECISION_PACKAGE.md` | — | §2 verified baseline (OWNER_AUTHENTICITY NOT ESTABLISHED, пустой реестр, Gate параметры, нет подписи владельца); **§6 Canonical approval protocol** (полезная нагрузка одобрения: `family_manifest_sha256`, `family_size` = 633 candidate); **§8 A/B/C authorization model** (A≠B≠C, Gate правило AND); §10 Owner decision sheet (E.1–E.6d); §11 Implementation acceptance criteria; **§12 Explicit blockers** (B1–B5, RC1/RC2/RC4 несоответствие); §13 conclusion |
| P8 | Owner Trust Root — Final Consistency Erratum | `AC11_OWNER_TRUST_ROOT_FINAL_CONSISTENCY_ERRATUM.md` | — | P0 Gate vs trusted-state writer (Gate read-only, broker sole writer); **U4** (output integrity PROPOSED, NOT ESTABLISHED); **U7** (условен от E.3/E.8); U3 runtime-время NOT ESTABLISHED; fail-closed BLOCK без authenticated time; OWNER_AUTHENTICITY NOT ESTABLISHED |
| P9 | Release Lock `v1.4.1-rc3` | `01_PREREGISTRATION/AC11_RELEASE_LOCK.json` (и `B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK.json`, `AC11_RELEASE_LOCK_RC3.json`) | — | code_version `v1.4.1-rc3`, preregistration `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` (DRAFT), source_manifest `e86c052e…` (T3), task_count 278 |
| P10 | Release Lock `v1.4.1-rc4` | `B_protocols_governance/release_lock_seed_provenance/AC11_RELEASE_LOCK_RC4.json` | — | code_version `v1.4.1-rc4`, `confirmatory_use_prohibited=true`, `diagnostic_variant_A`, `single_use=true`, preregistration `…_RC4_DRAFT.md`, source_manifest `0ab566bf…`, task_count 275 |
| P11 | Preregistration SHA-256 fixation sidecar | `05_SEEDS_AND_MANIFESTS/AC11_PREREGISTRATION_SHA256.txt` | — | Записано `F79AFAF6…` (v1.4.0-AC11 frozen, не используется черновиком RC3); external TSA NOT obtained; `AC11_TIMESTAMP_PROOF.md` не фальсифицировано |
| P12 | Timestamp proof (v1.4.0-AC11) | `05_SEEDS_AND_MANIFESTS/AC11_TIMESTAMP_PROOF.md` | `6ee3a8137f4d8fa44717135fef9cd7e5d30043c9` | Локальный timestamp 2026-11-29; external TSA **NOT obtained**; §14 proof of timestamp requirement |
| P13 | Seed history | `05_SEEDS_AND_MANIFESTS/AC11_SEED_HISTORY.md` | — | Seed inventory: `2026112703` consumed/prohibited, `555774268` fresh Series A, `2026112704` reserved Series B; §6 cross-series independence (153 cells) |
| P14 | Source manifest (T3/RC3) | `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` | — | `_manifest_hash = e86c052e…` (T3, 9 записей incl. `hypothesis_registry.py`), не RC2 |
| P15 | Final Preflight Report | `05_SEEDS_AND_MANIFESTS/AC11_FINAL_PREFLIGHT_REPORT.md` | — | 13 fail-closed проверок; overall BLOCKED (checks 1,2,4,5,6 fail); §5 что должно измениться (owner/governance/critic действия) |
| P16 | Candidate family manifest (внешний staging, НЕ в git) | `D:\ft_userdata\AC11_48H_STAGING\manifests\candidate_family_manifest.json` | — (вне git) | `candidate_family_cells_candidate = 633`; `basis = rc4_release_lock_v1.4.1-rc4`; `code_literal_version = v1.4.1-rc3`; `unverified_exclusions_count = 29` (NOT VERIFIED); `source_version = rc4_release_lock_v1.4.1-rc4` |
| P17 | Owner Decision Request (предложения D1–D13, иная нумерация) | `AC11_PASS_RECOVERY_AUDIT_PACKAGE/B_protocols_governance/AC11_OWNER_DECISION_REQUEST.md` | — | Предложения, не решения; D5 (версия preregistration), D6 (утверждение новой versioned preregistration), D12 (семена) — из отдельного Path A трека, не Owner Decisions Log D1–D9 |

Примечание: `candidate_family_manifest.json` не найден в git-дереве Stage 19 (`git ls-tree -r 227c979b… --name-only` — пусто по этому пути); он Located во внешнем staging-каталоге `AC11_48H_STAGING`, вне репозитория, как и T1.

---

## 4. Normative authority hierarchy (нормативная иерархия власти)

Stage 20 различает семь уровней'autorité (обязательности), что предотвращает ложное слияние:

| Уровень | Наименование | Статус в AC-11 | Комментарий |
|---|---|---|---|
| L1 | **Frozen requirements** (замороженные требования) | Обязательны | v1.4.0-AC11 (§14 SHA fixation, §16 девять условий, §20 семь предусловий), D1–D9 (записанные owner decisions), Multiple Testing Policy (формальное правило). Не могут быть изменены Stage 20. |
| L2 | **Operative Owner Decisions** (действующие owner decisions) | Обязательны | D1–D9 из Owner Decisions Log (append-only, не редактируются). D1=T1, D2=v1.4.0-AC11 frozen, D3=Reading B, D4=12 методов, D5=блокеры документированы, D6=семена, D7=SHA-256, D8=conditional confirmatory authorization, D9=critic signoff APPROVED. |
| L3 | **Accepted governance requirements** (принятые governance требования) | Обязательны | Research Status = PAUSED, STOP = STOP, `can_run_confirmatory` = NOT ALLOW, critic signoff = PENDING, `autonomous_stop.txt` = STOP, seed reservation/consumption. |
| L4 | **Owner Decision Briefing** (отчёт о решениях владельца) | **Не является** принятой политикой | Документирует E.1–E.11 как `OWNER DECISION`, ожидающие явного выбора владельца. Сам по себе не принимает решений от имени владельца (Briefing §1.2, §7.1, §9). |
| L5 | **Proposed architecture** (предлагаемая архитектура) | Предложение, не реализовано | Owner Trust Root Final Decision Package (Option A, trusted bootstrap, broker, consumed-ID ledger, TSA, sig verification). Все механизмы NOT ESTABLISHED / PROPOSED. |
| L6 | **Auditor recommendations** (рекомендации аудитора) | Необязательны | Рекомендации Stage 18/19 (например, OD-F F3 defer, OD-B B1) — не авторизация. |
| L7 | **Technical constraints** (технические ограничения аудита) | Факты, не авторизация | Отсутствие owner trust anchor, пустой реестр, нехэшированный раннер, Release Lock отсутствует в staging, RC1/RC2/RC4 несоответствие. |

**Принцип:** наличие документа с названием `OWNER DECISION BRIEFING` не доказывает, что его предложения уже приняты владельцем как обязательная политика. Если документ прямо устанавливает условие для Confirmatory, это показывается со ссылкой на источник и статусом принятия (все E.1–E.11 — `OWNER DECISION`, не выбраны автоматически).

---

## 5. E.1–E.11 scope analysis (область действия решений владельца)

E.1–E.11 **не объединяются** в одну категорию "нерешённые полномочия". Разбиение:

### 5.1 E.1–E.5 — Ownership Trust Root (криптографический корень доверия)

Источники: Briefing §2; Decision Package §2, §3, §5, §6, §7, §9, §10.1, §11; Erratum.

Все пять решений — `OWNER DECISION`, вариант не выбран автоматически. Никакой компонент не реализован:

| Решение | Вопрос | Варианты | Где обязательно | Где НЕ обязательно | Статус |
|---|---|---|---|---|---|
| E.1 | Корень доверия для Ownership Approval | Option A (Ed25519, файл-якорь) / Option B (HSM/KMS) | Confirmatory путь C (если OTTR реализован) | Ремедиация, Release Lock, §14 | OWNER DECISION, не выбрано |
| E.2 | Расположение открытого ключа (якорь) | Вне кода и вне staging | Confirmatory путь C | Ремедиация, Release Lock | OWNER DECISION, якорь отсутствует (§2.5 Decision Package) |
| E.3 | Создание/хранение приватного ключа | 5.1 отдельная учётная запись / 5.2 офлайн / 5.3 HSM | Confirmatory путь C | Ремедиация, Release Lock | OWNER DECISION, ключ отсутствует |
| E.4 | Формат подписи | Ed25519 detached | Confirmatory путь C | Ремедиация, Release Lock | OWNER DECISION, Ed25519 не реализовано в коде |
| E.5 | Отзыв ключа / ротация / Design Approvals | Revocation list, ротация без подписи старого ключа | Confirmatory путь C | Ремедиация, Release Lock | OWNER DECISION, механизм PROPOSED, не реализован |

**Важное уточнение:** отсутствие реализованной криптографической подписи **не запрещает** read-only исследование и не запрещает владельческо-авторизованную техническую ремедиацию. Такого запрета нет в действующем обязательном источнике (фундамент L1–L3 не требует Owner Trust Root для ремедиации). Gate в текущем состоянии **не реализует** верификацию подписи владельца (нет `owner_public_key`, `trust_anchor`, `approval_signature`, `signature_file`, `key_id`, вызова Ed25519 — Decision Package §2.2); Gate требует только `approval_status == "APPROVED"` + независимые предусловия управления.

**Право OwnCode выполнять изменения по прямому письменному распоряжению владельца:** Stage 20 устанавливает требования и границы, но **не создаёт** такую авторизацию. Владелец может издать письменное распоряжение (это прерогатива владельца); Owner Trust Root архитектура (E.1–E.5) — отдельная, более сильная гарантия подлинности, необходимая для Confirmatory пути C, но не для самой возможности издать распоряжение. Отсутствие OWNER_AUTHENTICITY не является универсальным запретом на read-only или явно разрешённую владельцем remediation без соответствующего источника запрета.

### 5.2 E.6a–E.6d — Methodological Owner Decisions (отдельный блок)

Источники: Briefing §3, §6 (таблица); Decision Package §10.2; Multiple Testing Policy §4, §7; Preregistration §10, §14.

Это **отдельный методологический блок**, не криптографические решения, не часть Owner Authenticity. Ни одно из E.6a–E.6d не утверждено владельцем.

| ID | Вопрос | Варианты | Связь с frozen v1.4.0-AC11 | Статус |
|---|---|---|---|---|
| E.6a | Режим S-01 | descriptive-only / claim-bearing TOST+FWER / simultaneous bands | Меняет структуру семьи F и интерпретацию claim-bearing; Multiple Testing Policy §4: эквивалентность не предварительно зарегистрирована | OWNER DECISION, не утвержден |
| E.6b | Эквивалентный маржин δ | Числовое значение + обоснование (если B/C) | Требуется для процедур эквивалентности; не зарегистрировано в v1.4.0-AC11 | OWNER DECISION, значение не утверждено |
| E.6c | Точный состав claim-bearing семьи F | Состав F, утверждённый владельцем | Привязывается к `family_manifest_sha256` и `family_size` в подписанной полезной нагрузке (Decision Package §6.1) | **family_size = 633 unapproved candidate; `family_manifest_sha256` не определено** |
| E.6d | Утверждение новой versioned preregistration | Новая versioned preregistration документ | Меняет `preregistration_sha256` в подписи; **конфликтует с целью исходного PASS по frozen v1.4.0-AC11** если выбран | OWNER DECISION, не утвержден; M-01 timestamp не получен |

Ответы на пять вопросов Stage 20 §4.2:

1. **Является ли `family_size = 633` частью текущей AC-11 CI-coverage experimental family?** — **НЕТ.** Frozen v1.4.0-AC11 §2 определяет DGP-список, методы, семена, но не содержит `family_size`. Семейство F определяется Multiple Testing Policy §1 как (method × DGP × confidence-level) клетки с AC-N1…N11, AC-P1…P8, 12 методами, 3 уровнями — без числа 633.
2. **Или это кандидат размера отдельной claim-bearing family из Owner Trust Root approval payload?** — **ДА.** `candidate_family_cells_candidate = 633` из `candidate_family_manifest.json` (внешний staging, не в git), figure `family_size = 633` (candidate, не утверждён) в Decision Package §6.1 approval payload.
3. **Есть ли документ, связывающий этот candidate manifest с frozen AC-11 task inventory?** — **НЕТ.** Никакого документа не найдено. Candidate manifest основан на RC4 release lock (`basis = rc4_release_lock_v1.4.1-rc4`, `code_literal_version = v1.4.1-rc3`), содержит `unverified_exclusions_count = 29` (NOT VERIFIED), и не совпадает по идентификаторам/составу/назначению/SHA-256 с замороженным AC-11 инвентарем (RC2 манифест `28913cf6…`, 8 модулей, Reading B).
4. **Есть ли совпадение идентификаторов, состава family, назначения и SHA-256?** — **НЕТ совпадения.** Разные версии (v1.4.1-rc4 vs v1.4.0-AC11), разные манифесты (`e86c052e…` vs `28913cf6…`), разные цели.
5. **Обязателен ли `family_size = 633` для исходного AC-11 PASS?** — **НЕТ.** Не требуется §16, §20, D1–D9, Multiple Testing Policy. Может стать актуальным только если владелец выберет E.6c/E.6d путь (новая preregistration + новая claim-bearing family).
6. **Может ли E.6d потребовать новую preregistration, противоречащую цели исходного PASS по frozen v1.4.0-AC11?** — **МОЖЕТ.** E.6d меняет `preregistration_sha256` (уже зафиксировано `F79AFAF6…`). Если владелец утвердит новую versioned preregistration, исходный PASS по frozen v1.4.0-AC11 больше не будет целевым. Это выбор владельца, не решения Stage 20.

### 5.3 E.7–E.11 — Execution Trust Architecture

Источники: Briefing §4, §6; Decision Package §4, §10.1; Erratum.

| ID | Вопрос | Что существует | Что предложено | Что реализовано | Что требуется от владельца | Что требуется технически | Этап обязательности |
|---|---|---|---|---|---|---|---|
| E.7 | Bootstrap / broker deployment | Ничего (раннер не хэширован, `EXPECTED_RUNNER_SHA256` absent) | Внешний доверенный бутстреп на носителе владельца + отдельный principal брокера | Не реализовано | Выбрать вариант (1/2/3), настроить ACL/носитель | Реализовать бутстреп, broker под отдельным principal, IPC boundary | Confirmatory (путь C) |
| E.8 | Owner identity / signing interaction | Никакого owner key material | Offline signing / отдельная учётная запись / HSM | Не реализовано | Выбрать вариант, организовать подписание | Подпись полезной нагрузки (§6 поля) | Confirmatory (путь C, Owner Approval A) |
| E.9 | Отдельный Execution Authorization | Никакого `execution_authorization_id` | Одноразовый UUID v4, отличный от `design_approval_id` | Не реализовано | Выдать отдельное разрешение | Consumed-ID ledger, атомарный CAS, fsync | Confirmatory (путь C) |
| E.10 | Trusted-state / replay ledger | Пустой `ac11_design_registry.jsonl` (0 строк, append-only по соглашению) | Внешнее trusted-state хранилище под отдельным principal | Не реализовано | Выбрать модель доступа | Ledger с внешним чекпоинтом, запрет записи `hybrid_research` | Confirmatory (путь C) |
| E.11 | Runtime time, expiry, revocation | Локальный timestamp proof только; external TSA NOT obtained | RFC 3161 TSA / high-water mark / revocation list | Не реализовано | Обеспечить authenticated время или принять fail-closed BLOCK | TSA, high-water mark, machine-enforced revocation | Confirmatory (путь C, fail-closed BLOCK без времени) |

**Разделение механизмов (не объединять в один флаг "approval"):**
- **Design Approval** (A) — подлинность решения владельца, авторизует ничего сама по себе (Decision Package §8.1).
- **Execution Authorization** (E.9) — отдельное одноразовое разрешение на запуск Confirmatory A+B, не заменяет `can_run_confirmatory == ALLOW`.
- **Gate `can_run_confirmatory`** — независимое предусловие управления (сейчас NOT ALLOW).
- **Independent critic APPROVED** (D9) — отдельное требование (сейчас PENDING).
- **Release Lock** — отдельная release identity (раздел 6).
- **STOP / Research Status** — governance (сейчас STOP / PAUSED), не меняются пакетом E.1–E.11 (Briefing STATUS ZERO).

---

## 6. Release authority analysis

### 6.1 Первичные артефакты Release Lock

| Файл | code_version / lock_version | preregistration (SHA) | source_manifest SHA | task_count | task_manifest_hash | Примечание |
|---|---|---|---|---|---|---|
| `AC11_RELEASE_LOCK.json` | `v1.4.1-rc3` | `AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md` `92ce9ada…` | `e86c052e…` (T3) | 278 | `37ac882e…` | DRAFT, не v1.4.0-AC11 |
| `AC11_RELEASE_LOCK_RC3.json` | `v1.4.1-rc3` | `…_RC3_DRAFT.md` `01b9982a…` | `b7cb6203…` | 278 | `37ac882e…` | DRAFT, не v1.4.0-AC11 |
| `AC11_RELEASE_LOCK_RC4.json` | `v1.4.1-rc4` | `…_RC4_DRAFT.md` `663be968…` | `0ab566bf…` | 275 | `959504f0…` | **DRAFT, `confirmatory_use_prohibited=true`, `diagnostic_variant_A`, `single_use=true`** |

### 6.2 Выводы Release Authority

- **Release authority = BLOCKED подтверждено:** не существует Release Lock для `v1.4.0-AC11` (замороженной версии) и не существует Release Lock, связывающего RC2 манифест `28913cf6…` (T1, D1) с preregistration `F79AFAF6…`.
- Существующие RC3/RC4 блокировки относятся к черновикам `v1.4.1-rc3` / `v1.4.1-rc4` (DRAFT, не FROZEN), привязаны к T3 манифесту `e86c052e…`, а не к RC2/T1. RC4 явно помечен `confirmatory_use_prohibited=true` (только диагностический запуск Variant A).
- **D1 (T1 canonical RC2) не аннулируется отсутствием Release Lock.** D1 — уже принятое назначение T1 как канонического RC2 (Owner Decisions Log D1). Отсутствие Release Lock не делает D1 недействительным, но и не делает D1 достаточным для release или Confirmatory.
- **Release Lock — отдельная release identity**, не тождественна D1, не тождественна owner authenticity, не тождественна execution authorization.
- **Необходимые owner decisions для выпуска правильного Release Lock:** OD-C (новый кодовый identity после финального freeze), OD-D (авторитетный Gate/Registry), завершение OD-A/OD-B (область и цель ремедиации), OD-E (critic appointment + APPROVED verdict), release-bundle alignment (RC1/RC2/RC4 несоответствие, Decision Package §12 B2). Release Lock должен появиться **после** финального source freeze, манифест-регенерации, независимого критика и проверки provenience рецензии (Stage 18 §6 C3 шаги 8–9), **до** шести условий пред-Gate ревью и реального Gate evaluation.
- Зависимость: Release Lock зависит от OD-C/OD-D (кодовая и Gate/Registry identity), от финального source freeze и от critic review/provenance. Он **не зависит** от E.1–E.5 (Owner Trust Root crypto) и **не зависит** от OD-F (optional hardening).

---

## 7. OD-F / BLK-08 / D7 / §14 provenance reconciliation

### 7.1 Точный текст §14 (frozen preregistration, строки 266–272)

> SHA-256 этого preregistration документа (v1.4.0-AC11) вычисляется и записывается **до** любого confirmatory расчёта, хранятся в execution manifest (`AC11_PREREGISTRATION_SHA256.txt`) и в SHA-256 манифесте.
> Кодовый SHA-256 манифест (`code\SHA256_MANIFEST.json`) соответствует реальным RC2 исходным файлам (проверено `test_manifest_gate.py`). Top-level `AC11_SOURCE_MANIFEST_SHA256.json` консистентен с `code\SHA256_MANIFEST.json` (RC2 устранил остаточный DEFECT-015). Все 8 исполняемых модулей покрыты, включая `ac11_runner_common.py` и оба раннера.
> Доказательство времени записано в `AC11_TIMESTAMP_PROOF.md` (сгенерировано при фиксации, до любого confirmatory расчёта). External fixation не утверждается без реального подтверждения.

**§14 требует только:**
1. Preregistration SHA-256 записано (исполнение: `AC11_PREREGISTRATION_SHA256.txt` + SHA-256 манифест) — **DONE** (§20 #5).
2. Кодовый манифест соответствует реальным RC2 файлам (8 модулей) — **DONE** (T1 все 8 LF-байт совпадают).
3. Top-level манифест консистентен с кодовым манифестом — **DONE**.
4. Proof of timestamp записан (`AC11_TIMESTAMP_PROOF.md`, локальный, external TSA NOT obtained) — записан.

**§14 НЕ требует:** environment identity, environment lock, Registry snapshot, runtime dependency closure хэш, CRLF/LF normalization guard, signed artifacts, review↔code/prereg/manifest hash binding, Gate/Registry в immutable eight-file манифесте.

### 7.2 D7 (Owner Decisions Log строки 133–147)

Точная формулировка D7: *"Include all imported modules, configurations and runner dependencies. Fix final preregistration hash and code hash before computations."*

Разбор компонентов (не автоматически все в immutable eight-file манифесте):

| Компонент | Относится к | Требует ли D7 inclusion в eight-file манифест? |
|---|---|---|
| Исполняемый исходный код (8 модулей RC2) | Executable source | **Да** — все 8 покрыты |
| Импортируемые исполняемые зависимости | Imported executable dependencies | D7 требует актуальных хэшей, но Gate/Registry **не в eight-file манифесте**; требуют OD-D перед включением (Stage 18 §8 E1) |
| Конфигурация | Configuration | Часть E3 experimental configuration; покрыта frozen prereg §2/§5/§6 + checkpoint хэши |
| Runtime пакеты/среда (Python, NumPy, SciPy, env vars) | Runtime packages/environment | **Не требуется §14**; пробел E2 (Stage 18 §8 E2), не захвачено ни в каком манифесте |
| Mutable Registry данные (`hypotheses.jsonl`, критик записи) | Mutable Registry data | **Явно НЕ в eight-file манифесте** (Stage 18 §8 E4: версия реестра со снимком/хэшем, не вставка в immutable манифест) |
| Review artifact (критик) | Review artifact | Не требуется §14; часть E5 release/execution identity (рекомендуется, не обязательна) |
| Execution manifest | Execution manifest | Хранит preregistration SHA + code hash (§14) |

### 7.3 Frozen §14 — что обязательно, что нет

| Вопрос | Ответ по §14 | Источник |
|---|---|---|
| Какие хэши обязательны | Preregistration SHA-256 + кодовый манифест (8 модулей) | §14 строки 268–270 |
| Какие файлы в восьми RC2 модулях | `ac11_runner_common.py`, `dev_tasks.py`, `dgp_ac.py`, `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`, `stats_ac.py`, `stats_ac_ci.py` | §14; D1/D7; Stage 18 §4 A1 таблица |
| Что означает manifest match | Кодовый манифест ≡ реальным RC2 файлам; top-level ≡ кодовому манифесту | §14 строка 270 |
| Требуется ли хэш полного runtime dependency closure | **Нет** — не требуется §14; полное замыкание — часть E5/E1 при полном provenience, не §14-предусловие | §14 не упоминает runtime closure |
| Требуется ли environment lock | **Нет** — не требуется §14; E2 пробел (Stage 18 §8 E2, BLK-11) | §14 не упоминает environment lock |
| Требуется ли Registry snapshot | **Нет** — mutable, явно не в eight-file манифесте (Stage 18 §8 E4) | Stage 18 §8 E4 |
| Где фиксируется governance state | В версии реестра с версионным снимком/хэшем + review artifact identity, не в immutable манифесте | Stage 18 §8 E4, E5 |
| Требуется ли сравнение runtime hash с манифестом до запуска | **Не требуется §14** — runtime хэш-функции T1 не сравниваются с `28913cf6…`; функция `verify_runtime_provenance_against_manifest()` отсутствует в T1 (есть только в T3) | Stage 18 §4 A2 |

### 7.4 Разделение OD-F на элементы (таблица)

| Элемент OD-F | Явное требование или optional hardening? | Источник | Статус для §16/§20 |
|---|---|---|---|
| Review ↔ code/prereg/manifest hash binding | **Optional hardening** — не требуется §14 | Stage 18 §8 E5 ("Optional hardening"), §10 OD-F optional; Stage 19 §5 OD-F | NOT REQUIRED |
| Signed critic artifacts | **Optional hardening** (часть Owner Trust Root E.1–E.5, не §14) | Briefing E.1–E.5; Stage 19 §5 OD-F | NOT REQUIRED |
| Environment identity | **Provenance gap (E2), не §14 mandat** — реальный пробел (BLK-08, BLK-11), но не предусловие PASS | Stage 18 §8 E2, §11 BLK-08; §14 не требует | NOT REQUIRED для §14/PASS; REQUIRED для полного E5 provenience (CONDITIONAL) |
| Executable runtime dependency closure | D7 требует актуальных хэшей импортируемых модулей, **не** требует полного runtime closure в immutable манифесте; Gate/Registry требуют OD-D | Stage 18 §8 E1; §14; D7 | CONDITIONAL (зависит от OD-D/выбора владельца) |
| Runtime fail-closed hash guard | Где предписано: D7/§14 для кодового манифеста (для 8 модулей); runtime fail-closed guard **не предписан §14** | §14, D7; Stage 18 §4 A2 (вердикт отсутствует в T1) | CONDITIONAL (только где явно предписано) |
| Mutable Registry snapshot | **Obligatory execution provenance?** Нет — mutable, явно не в eight-file манифесте (Stage 18 §8 E4) | Stage 18 §8 E4 | NOT REQUIRED §14; 부분но E4 |
| CRLF / LF normalization guards | **Условие корректного hash verification** (сравнивать одинаковые line endings), **не optional удобство**, но и **не §14 mandate** | Stage 18 §5 B1 (байтовая vs LF-нормализованная идентичность, X10); Stage 19 §2.2 | CONDITIONAL (корректность сравнения хэшей) |

**Обязательное правило выполнено:** runtime dependency closure не классифицирован как optional только из-за соседства с OD-F; но environment identity, signed artifacts, Registry snapshot не объявляются обязательными по §14, так как текст §14 этого не требует.

### 7.5 Вывод реCONCILIATION

- OD-F корректно опционален (Stage 18 §10, Stage 19 §5). §14 не требует ни одного элемента OD-F.
- BLK-08 (Stage 18 §11) фиксирует реальный provenience-пробел (нет environment identity, mutable registry не snapshotted), но помечен как "Optional for hardening" (OD-F) и блокирует "original PASS = YES" только косвенно/опосредованно (Stage 18 §11 таблица: OD-F optional, Blocks original PASS = YES — внутреннее напряжение Stage 18, которое Stage 20 разрешает: §14-предусловие PASS (#5) уже выполнено; полное E5 provenience — усиление, не §14-предусловие).
- Не mandatory элементы D7 не поглощены OD-F: восьмимодульный кодовый манифест и preregistration SHA обязательны и выполнены; Gate/Registry/runtime-closure требуют отдельного owner решения OD-D, а не автоматического вложения в OD-F.

---

## 8. `family_size=633` applicability determination

### 8.1 Первичные данные

- `candidate_family_cells_candidate = 633` в `candidate_family_manifest.json` (внешний staging `D:\ft_userdata\AC11_48H_STAGING\manifests\`, **не в git**, `git ls-tree -r 227c979b…` пуст по этому пути).
- `basis = rc4_release_lock_v1.4.1-rc4` (чёрновик RC4, не FROZEN v1.4.0-AC11).
- `code_literal_version = v1.4.1-rc3` (смешанные версии).
- `unverified_exclusions_count = 29`, пометка "EXCLUSION NOT VERIFIED".
- `source_version = rc4_release_lock_v1.4.1-rc4`, `classification = claim_bearing`.
- `1b8bedf8…` (упоминаемый в Briefing как недопустимый пример) — это `_manifest_hash` внутри `SHA256_MANIFEST.json` (кодовый манифест), **не** хеш claim-bearing family manifest. Точный `family_manifest_sha256` не определен.

### 8.2 Ответы на вопросы Stage 20 §4.2

1. **Часть ли `family_size = 633` текущей AC-11 CI-coverage experimental family?** — **НЕТ.** Frozen v1.4.0-AC11 не содержит `family_size`; семейство F по Multiple Testing Policy §1 — без числа 633.
2. **Кандидат размера отдельной claim-bearing family из Owner Trust Root approval payload?** — **ДА.** `family_size` входит в подписанную полезную нагрузку одобрения (Decision Package §6.1), пример `633` (candidate, не утверждён).
3. **Документ, связывающий candidate manifest с frozen AC-11 task inventory?** — **НЕТ.** Отсутствует.
4. **Совпадение идентификаторов/состава/назначения/SHA-256?** — **НЕТ.** Разные версии, манифесты (`e86c052e…` vs `28913cf6…`), цели.
5. **Обязателен ли `family_size = 633` для исходного AC-11 PASS?** — **НЕТ.** Не требуется §16, §20, D1–D9, Multiple Testing Policy.
6. **Может ли E.6d требовать новую preregistration, противоречащую исходному PASS по frozen v1.4.0-AC11?** — **МОЖЕТ.** E.6d меняет `preregistration_sha256` (зафиксировано `F79AFAF6…`); новая versioned preregistration отводит от целевого исходного PASS.

### 8.3 Определение применимости

`family_size = 633` — unapproved candidate, не является обязательным параметром AC-11, и не является несущественным без проверки (проверено: он принадлежит Owner Trust Root approval payload, а не frozen AC-11). Он становится релевантным только если владелец примет E.6c (утвердит точный состав семьи F) и/или E.6d (утвердит новую versioned preregistration) — решения, не принятые на момент Stage 20. Статус: **UNRESOLVED** (ожидает решения владельца).

---

## 9. Stage 19 adversarial review ( adversarial проверка )

| # | Вопрос проверки | Вердикт | Обоснование + источник |
|---|---|---|---|
| 1 | Правильно ли Stage 19 объявил E.1–E.11 отдельным набором owner decisions? | **VERIFIED** | Briefing §1.2, §2–§4, §6: все E.1–E.11 имеют статус `OWNER DECISION`, не выбраны автоматически. |
| 2 | Не смешал ли он методологические E.6a–E.6d с security authority? | **VERIFIED** | Briefing §3: блок отделен от криптографической и архитектурной безопасности; Decision Package §10.2: методологические решения отделены от архитектурных. |
| 3 | Доказал ли, что `family_size=633` относится к исходному AC-11 PASS? | **CONTRADICTED** | `family_size=633` — candidate из candidate_family_manifest.json (внешний staging, не в git), основан на RC4 (v1.4.1-rc4 DRAFT), не в frozen v1.4.0-AC11. Источники: P16, Decision Package §6.1, Briefing §3 (E.6c). |
| 4 | Доказал ли он, что все E.1–E.11 блокируют текущую remediation? | **CONTRADICTED** | E.1–E.5, E.7–E.11 требуются только для Confirmatory пути C (если OTTR реализован), не для ремедиации. E.6a–E.6d — методология. Источники: Briefing §7.5, Decision Package §8 A/B/C (A≠B≠C). |
| 5 | Правильно ли разделил блокеры remediation, release и Confirmatory? | **PARTIALLY SUPPORTED** | OD-A–OD-F корректно разнесены (OD-A remediation, OD-F optional), но Stage 19 не установил точное соответствие E.1–E.11 к этапам (сделано в Stage 20 §10 матрице). |
| 6 | Обоснована ли классификация OD-F как optional? | **VERIFIED** | Stage 18 §10: OD-F optional; §14 не требует ни одного элемента OD-F. Stage 19 §5 OD-F корректно. |
| 7 | Не попали ли обязательные элементы D7 в optional hardening? | **CONTRADICTED** (в части преувеличения) | D7-обязательные элементы (8-модульный кодовый манифест, preregistration SHA) уже выполнены (§20 #5 DONE) и не являются OD-F hardening. Gate/Registry/runtime-closure требуют OD-D, а не автоматического вложения в OD-F. Источники: §14, D7, Stage 18 §8 E1. |
| 8 | Объявил ли Stage 19 отсутствие Release Lock эквивалентом недействительности D1? | **CONTRADICTED** | Stage 19 §4 OD-B: "D1 is not reopened: T1 remains the owner-designated canonical RC2 source directory". D1 остаётся валидным. |
| 9 | Не смешал ли OWNER_AUTHENTICITY с правом владельца выдавать письменные распоряжения? | **CONTRADICTED** (в части преубеждения Stage 19) | Stage 20 §5.1: OwnWE может издать письменное распоряжение независимо от OTTR; OTTR — отдельная более сильная гарантия для пути C. Нет источника, запрещающего владельцу издавать распоряжение без OTTR. |
| 10 | Не создал ли Stage 19 ложное впечатление, что весь OTTR должен быть реализован до начала любых технических исправлений? | **CONTRADICTED** | Stage 19 §5 последовательность: OD-A (scope) → OD-B → OD-D → remediation; OTTR (E.1–E.11) не входит в prerequisites remediation. |
| 11 | Корректно ли представлены Stage 18 contradictions? | **VERIFIED** | Stage 19 §3.1 перечисляет X9–методологические дефекты Stage 18 без редактирования Stage 18 и без изменения §16/§20 подсчётов. |
| 12 | Не смешаны ли D10–D12 из proposal/decision request с действующими Owner Decisions Log D1–D9? | **PARTIALLY SUPPORTED** (риск конвенции нумерации) | Stage 19 §3: "Proposed D10/D11/D12 items appear only as proposals in AC11_OWNER_DECISION_REQUEST.md; they are not decisions". Однако в `AC11_OWNER_DECISION_REQUEST.md` есть собственная нумерация D1–D13 (D5=версия preregistration, D6=утверждение новой preregistration, D12=семена) — отличная от Owner Decisions Log D1–D9. Stage 20 §3 (P17) фиксирует это разделение. |

Итог adversarial review: Stage 19 корректно зафиксировал OD-A–OD-F и OD Log D1–D9, но преувеличил связующую роль E.1–E.11, E.6, `family_size=633` и Release Lock для ремедиации. Статус `BLOCKED_BY_UNRESOLVED_AUTHORITY` Stage 19 верен как описание текущего состояния, но его интерпретация ("все эти обстоятельства блокируют ремедиацию") не подтверждена первичными источниками.

---

## 10. Lifecycle dependency matrix

Этапы (столбцы):
1. Read-only audit
2. Owner-authorized technical remediation
3. Development / numerical-equivalence testing
4. Final source freeze
5. Manifest regeneration and identity designation
6. Independent critic appointment and review
7. Release Lock creation
8. Six-condition pre-Gate review
9. Real Gate evaluation
10. Seven-condition §20 post-Gate verification
11. Confirmatory A
12. Confirmatory B
13. Final §16 PASS adjudication

Значения: REQUIRED / NOT REQUIRED / CONDITIONAL / OPTIONAL / UNRESOLVED.

| Элемент | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **OD-A — A-P** (protocol-conformance corrections) | NOT REQUIRED | REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **OD-A — A-M** (other manifest-listed source changes) | NOT REQUIRED | REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **OD-A — A-G** (Gate/Registry/data store/provenance wiring) | NOT REQUIRED | CONDITIONAL | NOT REQUIRED | CONDITIONAL | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | REQUIRED | REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **OD-A — A-H** (optional hardening) | NOT REQUIRED | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **OD-B** (canonical RC2 identity, B1/B2) | NOT REQUIRED | REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **OD-C** (new identity designation after freeze) | NOT REQUIRED | CONDITIONAL | NOT REQUIRED | REQUIRED | REQUIRED | REQUIRED | REQUIRED | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **OD-D** (authoritative Gate/Registry/data store/gate_token) | NOT REQUIRED | REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | REQUIRED | REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **OD-E** (independent critic appointment) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | REQUIRED | NOT REQUIRED | REQUIRED | NOT REQUIRED | REQUIRED | REQUIRED | REQUIRED | REQUIRED |
| **OD-F — review↔code/prereg/manifest hash binding** | NOT REQUIRED | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **OD-F — signed critic artifacts** | NOT REQUIRED | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **OD-F — environment identity (E2)** | NOT REQUIRED | OPTIONAL | OPTIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **OD-F — executable runtime dependency closure** | NOT REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **OD-F — runtime fail-closed hash guard** | NOT REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **OD-F — mutable Registry snapshot** | NOT REQUIRED | OPTIONAL | OPTIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **OD-F — CRLF/LF normalization guards** | NOT REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **E.1–E.5** (Ownership Trust Root crypto) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL |
| **E.6a–E.6d** (methodological: S-01, δ, family F, new preregistration) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL |
| **E.7–E.11** (execution trust architecture) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL |
| **D1** (T1 canonical RC2) | NOT REQUIRED | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **D2** (preregistration v1.4.0-AC11 frozen) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **D3** (Reading B AC-N12/AC-P10) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **D4** (12 methods) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **D5** (documented blockers) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **D6** (seed allocation) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **D7** (SHA-256 fixation) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **D8** (conditional confirmatory authorization) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | REQUIRED | REQUIRED | REQUIRED | REQUIRED | REQUIRED | REQUIRED |
| **D9** (critic signoff APPROVED) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | REQUIRED | NOT REQUIRED | REQUIRED | NOT REQUIRED | REQUIRED | REQUIRED | REQUIRED | REQUIRED |
| **§16** (9 conjunctive COMPLETED conditions) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | REQUIRED |
| **§20** (7 preconditions) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | REQUIRED | REQUIRED | REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **Release authority** (Release Lock v1.4.0-AC11+RC2) | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL |
| **OWNER_AUTHENTICITY** | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL |
| **family_size = 633** | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | UNRESOLVED | UNRESOLVED | UNRESOLVED |
| **Source provenance (E1)** | NOT REQUIRED | CONDITIONAL | CONDITIONAL | REQUIRED | REQUIRED | REQUIRED | REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **Runtime provenance (E2/C)** | NOT REQUIRED | OPTIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **Environment provenance (E2)** | NOT REQUIRED | OPTIONAL | OPTIONAL | CONDITIONAL | CONDITIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL | OPTIONAL |
| **Governance provenance (E4)** | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | REQUIRED | CONDITIONAL | REQUIRED | REQUIRED | REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |
| **Release provenance (E5)** | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | CONDITIONAL | REQUIRED | REQUIRED | REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED | NOT REQUIRED |

Пояснения к матрице:
- OD-A (все оси) необходима **до** начала ремедиации (определяет, что можно трогать). A-P/A-M меняют байты манифеста → новые хэши → OD-C (новая идентичность) после freeze. A-H — опциональное усиление, никогда не обязательно.
- OD-B (B1/B2) необходима до ремедиации (цель ремедиации). B2 добавляет git-идентичность, не меняет содержание `28913cf6…`.
- OD-C: решение о правиле принимается до freeze; имя новой идентичности — после финальных байт (стадия 5).
- OD-D необходима до прокладки Gate/Registry (стадия 2) и обязательна для pre-Gate (8) и Gate (9).
- OD-E: назначение критика — после freeze (стадия 6); APPROVED вердикт необходим для pre-Gate (8) и §20 post-Gate (10), а также Confirmatory (11–13).
- OD-F все элементы — OPTIONAL/CONDITIONAL, никогда не REQUIRED по §14.
- E.1–E.11 — REQUIRED/CONDITIONAL только на пути Confirmatory выполнения (если владелец реализует Owner Trust Root архитектуру); не требуются для ремедиации (2), Release Lock (7) или §14.
- D2–D7 уже приняты (DONE); они не являются будущими owner decisions, но их предусловия проверяются на стадиях 8–10.
- D8 уже принято как conditional authorization; выполнение Confirmatory требует満щения всех его предусловий (стадии 8–10).
- D9 critic signoff PENDING — REQUIRED на стадиях 6, 8, 10, 11–13.
- §16 — финальная аддикуация на стадии 13 (все 9 условий conjunctively).
- §20 — пред-Gate ревью (6 условий, стадия 8), реальный Gate (9), post-Gate семиусловная проверка (10).
- Release authority BLOCKED — Release Lock (стадия 7) необходим для release/Confirmatory; создаётся после freeze/manifest/critic/provenance.
- OWNER_AUTHENTICITY — CONDITIONAL только для Confirmatory пути C (если OTTR).
- family_size = 633 — UNRESOLVED; не обязателен для frozen AC-11 PASS.

---

## 11. Minimal owner decision Package A (до технической ремедиации)

Включает **только** действительно обязательные решения, без которых нельзя безопасно начать разрешённую владельцем remediation. Решения, требующиеся только на поздних этапах, не включены.

| Решение | Что решает владелец | Допустимые варианты | Границы |
|---|---|---|---|
| **OD-A — A-P** | Авторизовать protocol-conformance коррекции T1 (версионные пины `v1.3.0-AC11` → `v1.4.0-AC11`, сид-пин `2026112703` → `555774268`, ссылки на preregistration хеш/имя) | AUTHORIZED / DEFERRED / REJECTED | Меняет байты манифеста → OD-C новая идентичность; не менять §16 критерии, DGP-инвентарь, методы, пороги acceptance, не представлять как сохранение `28913cf6…` |
| **OD-A — A-M** | Авторизовать другие изменения манифестных файлов (runtime hash покрытие, `__file__` guards, хардкод путей wrapper, применимость тестов) | AUTHORIZED / DEFERRED / REJECTED | Меняет байты манифеста → OD-C; нет второй статической записи wrapper; line-ending нормализация явно |
| **OD-A — A-G** | Авторизовать прокладку Gate/Registry/data store/provenance wiring | AUTHORIZED / DEFERRED / REJECTED | Зависит от OD-D (авторитетный Gate/Registry); mutable Registry data не в immutable манифест |
| **OD-A — A-H** | Опциональное усиление (hash binding, подписи, CRLF guards, environment lock) | AUTHORIZED / DEFERRED / REJECTED | Не создаёт требований §16/§20; опционально |
| **OD-B** | Подтвердить D1 (T1 канонический RC2) и выбрать рабочее дерево | B1 — оставить T1 рабочим каноническим каталогом / B2 — байт-идентичная версия control-копия на явном пути | D1 не переоткрывается; T2 не redesignate; T3 — другая идентичность |
| **OD-D (частично)** | Гарантировать, что цель ремедиации известна (какое дерево править) | — | Требуется перед началом правок; полное OD-D (Gate/Registry authority) — Package B |

**Не в Package A (требуются только позже):** E.1–E.5 (OTTR криптография), E.6a–E.6d (методология), E.7–E.11 (execution trust), OD-C (имя новой идентичности — после freeze), Release Lock, критик, can_run_confirmatory, Research Status, STOP, семена Confirmatory.

**Явное условие:** любое Package A решение должно содержать предложение, что никакой Gate вызов, никакое confirmatory вычисление, никакого изменения frozen preregistration v1.4.0-AC11 не авторизовано этим решением.

---

## 12. Owner decision Package B (до Gate / release)

Включает решения, необходимые для release identity, source freeze, critic review и Gate. Зависимости и порядок показаны.

| Порядок | Решение | Содержание | Зависимость | Стадия |
|---|---|---|---|---|
| B1 | **OD-C** (правило + имя идентичности) | Принять правило: любое байтовое изменение манифестного файла → новая кодовая идентичность; designate новой идентичности **после** финального freeze; старый `28913cf6…` архивировать как исторический | После OD-A/OD-B/OD-D; после финальных байт | 4 (Freeze) → 5 (Manifest+ID) |
| B2 | **Манифест-регенерация** | Пересчитать агрегат манифеста после всех изменений источника; верифицировать все 8 модулей | После OD-C, финального freeze | 5 |
| B3 | **Source freeze** | Заморозить байты ровно один раз | После ремедиации, до манифест-регенерации | 4 |
| B4 | **OD-D (окончательно)** | Авторитетный Gate путь + хэш; авторитетный Registry путь + хэш; авторитетный `hypotheses.jsonl` data store + правило снимка; статус `gate_token`; явное `permitted_data_sources` (для синтетического эксперимента); регистрация гипотезы `AC-11-CI-COVERAGE` (data mutation, не фейк-ревью) | До прокладки Gate/Registry | 2 (частично) → 5 |
| B5 | **OD-E** (назначение критика) | Назначить именованного независимого критика; материалы ревью: финальная идентичность источника, манифест, frozen preregistration v1.4.0-AC11 SHA `F79AFAF6…`, OD-D идентичность, пути доказательств, сид-производство | После freeze + манифест (стадия 5); до ревью (стадия 6) | 6 |
| B6 | **Independent critic review** | Критик рецензирует точные финальные байты + frozen preregistration; вердикт `critic_id` + `verdict` + `comment` + timestamp в авторитетном реестре/артефакте ревью | После назначения (B5) | 6 |
| B7 | **Проверка provenience рецензии** | Верифицировать идентичность критика и подлинность вердикта перед Release Lock | После ревью (B6) | 6 → 7 |
| B8 | **Release Lock creation** | Выпустить `AC11_RELEASE_LOCK.json` для `v1.4.0-AC11` + RC2 манифест `28913cf6…` (или актуальный финальный кодовый identity); привязать preregistration SHA, кодовый манифест, сиды, task manifest | После freeze/manifest/critic/provenance (B1–B7) | 7 |
| B9 | **Release-bundle alignment** | Выровнять RC1/RC2/RC4 версии; устранить несоответствие (Decision Package §12 B2) | Параллельно B8 | 7 |
| B10 | **Six-condition pre-Gate review** | Проверить §20 #1, #2, #4, #5, #6, #7 (Research Status, STOP, critic, prereg SHA, RC2, семена) | До реального Gate | 8 |

**Элементы Package B, требующие реальной технической реализации (не только записи в Owner Decisions Log):** манифест-регенерация, Release Lock файл, критик (внешнее лицо), Gate/Registry прокладка (технический код). Запись в OD Log сама по себе не реализует эти элементы.

---

## 13. Owner decision Package C (до Confirmatory)

Включает оставшиеся §20 предусловия, D8 conditional authorization, D9 critic signoff, применимые E решения, execution authorization, release authority, runtime security, сида и прочие обязательные предусловия.

| Решение | Содержание | Стадия | Может быть только записью в OD Log? |
|---|---|---|---|
| **§20 #1** | Research Status lifted from PAUSED (владелец + критик + governance) | 10 (post-Gate) → 11 | Нет (изменение статуса управления) |
| **§20 #2** | `autonomous_stop.txt` addressed per governance | 10 → 11 | Нет (изменение файла управления) |
| **§20 #3** | `can_run_confirmatory = ALLOW` (реальный Gate evaluation = ALLOW) | 9 → 10 | Нет (Gate вычисление) |
| **§20 #4** | Independent critic signoff = APPROVED (внешний, без самоподписи, `critic_id`) | 6 (назначение) → 10 (вердикт) | Нет (внешний критик) |
| **§20 #5** | Preregistration v1.4.0-AC11 SHA-256 recorded | Уже DONE (§20 #5) | Уже выполнено |
| **§20 #6** | Canonical code RC2 designated | Уже DONE (D1) | Уже выполнено |
| **§20 #7** | Seed allocation resolved (555774268 A / 2026112704 B) | Уже DONE (D6) | Уже выполнено |
| **D8** | Conditional confirmatory authorization — все предусловия выполнены | 10 | Нет (конкретная'autorisation на выполнение) |
| **D9** | Critic signoff APPROVED (см. §20 #4) | 10 | Нет (внешний вердикт) |
| **E.1–E.5** | Owner Trust Root crypto (к только если владелец выбирает OTTR путь для Confirmatory) | 11–13 | Нет (реализация архитектуры: ключи, якорь, бутстреп, broker, подпись) |
| **E.7** | Trusted bootstrap + broker под отдельным principal | 11–13 (если OTTR) | Нет (техническая реализация) |
| **E.8** | Owner signing interaction | 11–13 (если OTTR) | Нет (владелец подписывает) |
| **E.9** | Execution Authorization (одноразовый `execution_authorization_id`) | 11 (перед первым RNG/DGP шагом) | Нет (подпись владельца + ledger) |
| **E.10** | Consumed-ID ledger с внешним чекпоинтом | 11–13 (если OTTR) | Нет (техническая реализация) |
| **E.11** | Authenticated runtime time (RFC 3161 TSA) или fail-closed BLOCK | 11–13 (если OTTR) | Нет (внешний TSA) |
| **E.6a–E.6d** | S-01 режим, δ, состав семьи F, новая preregistration — **только если владелец выбирает этот путь** (конфликтует с frozen v1.4.0-AC11 PASS при E.6d) | 11–13 (Conditional/UNRESOLVED) | Нет (решения владельца + возможно новая preregistration) |
| **Release authority** | Release Lock для v1.4.0-AC11+RC2 существует и верифицирован | 7 (до Confirmatory) | Нет (Release Lock файл) |
| **Runtime security** | Environment identity, output checkpoint, anti-rollback (E2/E4/E5 усиление) | 11–13 (CONDITIONAL/OPTIONAL, не §14) | Нет (техническая реализация) |
| **Seeds governance** | Confirmatory A `555774268`, Confirmatory B `2026112704` — отдельные owner'autorisation; не переиспользовать | 11 (A), 12 (B) | Нет (отдельные'autorisation) |
| **§16** | Девять conjunctive условий COMPLETED | 13 | Нет (финальная аддикуация на основе результатов) |

**Элементы Package C, которые не могут быть закрыты одной записью в Owner Decisions Log и требуют реальной технической реализации:**
- Owner Trust Root архитектура (E.1–E.5: ключи, якорь, бутстреп, broker, верификация подписи в Gate).
- E.7–E.11: trusted bootstrap, broker под отдельным principal, consumed-ID ledger, runtime TSA, output checkpoint.
- D8/D9: реальная execution authorization и внешний critic вердикт.
- Release Lock: файл блокировки.
- Сиды Confirmatory A/B: отдельные'autorisation, не расходовать `2026112703`.

---

## 14. Explicitly non-binding / optional items (необязательные / необязательные к исполнению)

Нижеперечисленное **не является** обязательным требованием для ремедиации, release или исходного AC-11 PASS по frozen v1.4.0-AC11:

- **OD-F целиком** (все семь элементов) — optional hardening (Stage 18 §10, Stage 19 §5, §14 не требует).
- **E.6b δ** — требуется только если владелец выберет процедуру B/C (эквивалентность); не требуется для фиксированного MC CI band.
- **E.6d новая versioned preregistration** — требуется только если владелец решит отойти от frozen v1.4.0-AC11; конфликтует с целью исходного PASS.
- **External trusted timestamp (M-01)** — локальный timestamp proof записан (§14, `AC11_TIMESTAMP_PROOF.md`); external TSA NOT obtained; owner waiver с зафиксированным residual risk возможен (решение владельца, не обязательно для Stage 20).
- **OWNER_AUTHENTICITY** — требуется только для Confirmatory пути C при выборе OTTR; не является универсальным запретом на read-only или владельческо-разрешённую remediation.
- **Environment identity, Registry snapshot, runtime dependency closure, signed artifacts, CRLF guards** — не требуются §14; усиление provenience (E2/E4/E5), не предусловие PASS.

Ничто из вышеперечисленного не противоречит обязательным документам (L1–L3).

---

## 15. Remaining contradictions and unresolved authority (остаточные противоречия и неопределённая власть)

| # | Проблема | Статус | Источник |
|---|---|---|---|
| U1 | Stage 19 §2.1 утверждает `origin/main` = Stage 18 и отсутствие коммитов после Stage 18. На момент Stage 20 `origin/main` = Stage 19. | Устаревшее утверждение (хронологический артефакт отчётности), не дефект доказательств. | P1, `git rev-parse origin/main` |
| U2 | Точный состав claim-bearing семьи F (E.6c) не определен; `family_manifest_sha256` не задан; `family_size = 633` — unapproved candidate. | **UNRESOLVED** — ждет решения владельца. | P16, Decision Package §6.1, Briefing §3 E.6c |
| U3 | E.6d (утверждение новой versioned preregistration) не утвержден; при выборе конфликтует с целью исходного PASS по frozen v1.4.0-AC11. | **UNRESOLVED** — выбор владельца. | Decision Package §10.2, Briefing §3 E.6d, Preregistration §14 |
| U4 | Вопрос, является ли полный runtime dependency closure обязательным, не разрешён §14; требует OD-D / выбора владельца. | **UNRESOLVED/CONDITIONAL**. | §14, D7, Stage 18 §8 E1 |
| U5 | Внутреннее напряжение Stage 18: BLK-08 помечает provenance closure как "Blocks original PASS = YES", но同時に OD-F optional. | Разрешено Stage 20 §7: §14-предусловие PASS (#5) уже DONE; полное E5 provenience — усиление, не §14-предусловие. | Stage 18 §11 BLK-08; Stage 20 §7 |
| U6 | Нумерация D10–D12 в `AC11_OWNER_DECISION_REQUEST.md` (Path A трек, собственная нумерация D1–D13) отличается от Owner Decisions Log D1–D9. Риск смешения. | Признано Stage 19 §3; Stage 20 §3 P17 разделяет их. | P17, Owner Decisions Log |
| U7 | Release authority BLOCKED: нет Release Lock для v1.4.0-AC11+RC2; существуют только RC3/RC4 DRAFT. | Требует выпуска Release Lock владельцем (Package B8). | P9, P10, Stage 20 §6 |
| U8 | `OWNER_AUTHENTICITY = NOT ESTABLISHED`; OTTR архитектура не развёрнута. | Требует решений E.1–E.11 + технической реализации (Package C). | P6, P7, P8, Briefing STATUS ZERO |
| U9 | `can_run_confirmatory = NOT ALLOW` (вычисление в памяти Gate, не переключаемое одобрением владельца); Research Status = PAUSED; STOP = STOP. | Требует решения владельца вне пакета E.1–E.11 (Briefing §7.3 U9, Decision Package §12.4). | P7 §12.4, Briefing STATUS ZERO |
| U10 | critic signoff = PENDING; внешний критик не назначен; нет APPROVED вердикта. | Требует внешнего critica (D9). | P4 D9, P7 §10.3 |

---

## 16. Prohibited actions and preserved invariants (запрещённые действия и сохранённые инварианты)

### 16.1 Запрещённые действия (Stage 20 — READ-ONLY)

Изменять source code, tests, manifests, frozen preregistration, Owner Decisions Log, создавать/изменять Owner Decisions, менять Release Lock, менять Gate/Registry/data store, создавать owner trust keys/podpisi/approval payloads, создавать/назначать критика, выносить critic verdict, регистрировать гипотезу, менять `permitted_data_sources`, вызывать Gate, запускать `can_run_confirmatory`, выполнять confirmatory/development computations, обращаться к protected holdout, использовать/расходовать/перераспределять семена, создавать demo/paper/real orders, трогать API keys, менять Research Status или STOP, выполнять remediation, запускать Stage 21, принимать решения от имени владельца.

### 16.2 Сохранённые инварианты (без изменений)

| Инвариант | Требуемое значение | Статус Stage 20 |
|---|---|---|
| Frozen preregistration | v1.4.0-AC11 | UNCHANGED |
| Preregistration SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` | UNCHANGED (blob `aa61b566…`) |
| Frozen RC2 manifest aggregate | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` | UNCHANGED |
| Canonical RC2 | D1 binds T1; T2 mirror only; T3 different identity | PRESERVED |
| Confirmatory A seed | `555774268` reserved, unused | UNCHANGED |
| Confirmatory B seed | `2026112704` reserved, unused | UNCHANGED |
| Historical seed | `2026112703` consumed, prohibited | UNCHANGED |
| Research Status | PAUSED | UNCHANGED |
| `autonomous_stop.txt` | `STOP` (6 bytes) | UNCHANGED |
| `can_run_confirmatory` | NOT ALLOW | UNCHANGED |
| Independent critic signoff | PENDING | UNCHANGED |
| §16 | Девять conjunctive COMPLETED условия | PRESERVED (не ослаблены) |
| §20 | Семь предусловий | PRESERVED (не ослаблены) |
| Gate verdict | Никакой не наблюдается | PRESERVED |
| Confirmatory execution | Не autorised by Stage 20 | PRESERVED |

Stage 20 не ослабляет, не переписывает и не переинтерпретирует frozen protocol.

---

## 17. Final verdict (итоговый вердикт)

**Итоговый статус: `PARTIALLY_RECONCILED`.**

Область действия обязательных требований и стадии их применения установлены для большей части д majority элементов (OD-A–OD-F, D1–D9, E.1–E.11, §16, §20, Release authority, OWNER_AUTHENTICITY, provenience слои). Часть остаётся неопределённой, так как зависит от будущих решений владельца, которые Stage 20 не принимает: точный состав семьи F (E.6c), `family_size = 633`, необходимость E.6d (новая preregistration), вопрос о runtime dependency closure, выбор владельцем пути Owner Trust Root (E.1–E.11).

Никакого PASS, GO или APPROVED не выносится. Статус проекта остаётся **PAUSED / NOT ALLOW**: Research Status = PAUSED, `autonomous_stop.txt` = STOP, `can_run_confirmatory` = NOT ALLOW, critic signoff = PENDING, Release authority = BLOCKED, `OWNER_AUTHENTICITY` = NOT ESTABLISHED, ни один confirmatory вызов не выполнен, ни один семя Confirmatory не израсходован.

### Точные решения, которые должен принять владелец сейчас (немедленно)

1. **OD-A** — по каждой оси отдельно: A-P (protocol-conformance коррекции), A-M (другие изменения манифестных файлов), A-G (Gate/Registry/data store/provenance wiring), A-H (опциональное усиление) — AUTHORIZED / DEFERRED / REJECTED, с явным предложением, что ни Gate вызов, ни confirmatory вычисление, ни изменение frozen preregistration v1.4.0-AC11 не авторизовано.
2. **OD-B** — оставить T1 рабочим каноническим каталогом (B1) или'autorizировать байт-идентичную version-controlled копию (B2) на явном пути; D1 не переоткрывать.
3. **OD-D (частично)** — зафиксировать цель ремедиации (какое дерево править) перед началом любых правок.

### Решения, которые можно отложить до Gate / Confirmatory

- **OD-C** — имя новой кодовой идентичности (после финального freeze и байт).
- **Манифест-регенерация и Release Lock** — после freeze, манифеста, критика, проверки provenience (стадия 7).
- **OD-E** — назначение критика (после freeze/манифеста, стадия 6).
- **E.1–E.11** — только если владелец выберет OTTR путь для Confirmatory выполнения (путь C).
- **E.6a–E.6d** — только если владелец решит отойти от frozen v1.4.0-AC11 (S-01 режим, δ, состав семьи F, новая preregistration).
- **can_run_confirmatory = ALLOW**, снятие Research Status PAUSED, устранение STOP — решения владельца вне пакета E.1–E.11 (стадия 10–11).
- **Confirmatory A/B сиды** — отдельные'autorisation, не израсходовывать `2026112703`.

### Обязательные требования перед Confirmatory (Package C)

- Все семь предусловий §20 (включая critic signoff = APPROVED, `can_run_confirmatory = ALLOW`, Research Status lifted, STOP addressed).
- D8 conditional authorization предусловия; D9 critic APPROVED.
- Release Lock для v1.4.0-AC11+RC2 (Release authority не BLOCKED).
- Применимые E.1–E.11 (если OTTR путь), execution authorization (E.9), runtime security.
- Семена и их governance (отдельные'autorisation для A и B).
- Девять условий §16 (финальная аддикуация).

### Утверждения Stage 19, исправленные или уточнённые Stage 20

1. Stage 19 §2.1 (`origin/main` = Stage 18, нет коммитов после Stage 18) — уточнено: на момент Stage 20 `origin/main` = Stage 19 (устаревшее утверждение отчётности).
2. Преубеждение, что все E.1–E.11 блокируют ремедиацию — исправлено: E.1–E.5, E.7–E.11 требуются только для Confirmatory пути C; E.6 — методология.
3. Преубеждение, что `family_size = 633` относится к исходному AC-11 PASS — исправлено: это unapproved candidate из Owner Trust Root approval payload (RC4-based), не часть frozen v1.4.0-AC11.
4. Преубеждение, что отсутствие Release Lock аннулирует D1 — исправлено: D1 валиден, Release Lock — отдельная identity.
5. Преубеждение, что OWNER_AUTHENTICITY запрещает владельцу издавать письменные распоряжения — исправлено: не подтверждено никаким обязательным источником.
6. Преубеждение, что весь Owner Trust Root должен быть реализован до любых технических исправлений — исправлено: OTTR не является prerequisites remediation.
7. Классификация OD-F как optional — подтверждена Stage 20 §7 (§14 не требует элементов OD-F); уточнено, что D7-обязательные элементы (8-модульный манифест, preregistration SHA) уже выполнены, а Gate/Registry требуют OD-D.

### Почему статус проекта остаётся PAUSED / NOT ALLOW

Research Status = PAUSED; `user_data/autonomous_stop.txt` = STOP; `can_run_confirmatory` = NOT ALLOW (вычисление в памяти Gate, не переключаемое одобрением владельца); critic signoff = PENDING (требуется внешний APPROVED, без самоподписи — D9); Release authority = BLOCKED (нет Release Lock для v1.4.0-AC11/RC2); `OWNER_AUTHENTICITY` = NOT ESTABLISHED (OTTR архитектура не развёрнута); ни один Gate вызов не выполнен; ни одно Confirmatory симя не израсходовано. Stage 20 не принимает решений от имени владельца и не меняет ни один из этих инвариантов. Следующий этап определяется результатами Stage 20 и фактическими решениями владельца.

---

*End of Stage 20 report.*
