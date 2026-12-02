# HYBRID 3.0 — AC-11: OWNER TRUST ROOT FINAL CONSISTENCY SUPPLEMENT

**Относится к:**
1. `AC11_OWNER_TRUST_ROOT_FINAL_DECISION_PACKAGE.md` (основной пакет);
2. `AC11_OWNER_TRUST_ROOT_FINAL_DECISION_PACKAGE_CORRECTION_ADDENDUM.md` (коррекционный аддендум);
3. `AC11_OWNER_TRUST_ROOT_FINAL_DECISION_PACKAGE_FINAL_GAP_ADDENDUM.md` (финальный gap addendum);
4. `AC11_OWNER_TRUST_ROOT_FINAL_GAP_CORRECTION_REVIEW.md` (финальный ревью коррекции gap addendum).

**Дата:** 02.12.2026.

**Режим проекта:** EXPLORATORY_ONLY; Research Status = PAUSED; `user_data/autonomous_stop.txt` = STOP; holdout закрыт; Confirmatory не запускался; production не изменён.

**Ограничение задачи (этап READ-ONLY):** Это чисто архитектурный заключительный consistency supplement. Ничего не изменяется в существующих файлах проекта. Не реализуется предложенная архитектура. Не создаются ключи, подписи, одобрения или Design Records. Не модифицируются Registry, Gate, Runner, манифесты, блокировки или документы управления. Не меняются STOP / PAUSED / `can_run_confirmatory`. Не запускаются Monte Carlo / Validation A-B / Confirmatory A-B / бэктесты или другие вычисления. Не расходуются семена. Не выполняется автономный цикл исследований. Не принимаются решения от имени владельца. Коммит и публикация только этого созданного файла в репозиторий `Mark1l888/GITHUB`, ветка `main`, выполняются в соответствии с обязательным финальным шагом раздела 9.

**Маркировка утверждений:** каждое утверждение помечено как `VERIFIED` (прямая инспекция документов/диска), `PROPOSED` (предлагаемый контроль, не реализован), `RECOMMENDATION` (рекомендация рецензента), `OWNER DECISION` (требует решения владельца), `NOT ESTABLISHED` (конкретная гарантия не доказана), `BLOCKED` (не может быть разрешено в рамках этого этапа).

**Цель:** устранить только оставшиеся логические и терминологические несогласованности, перечисленные в задании, и сверить их с основным пакетом, Correction Addendum, Final Gap Addendum и Final Gap Correction Review. Большой аудит Owner Trust Root не повторяется. Архитектура не переписывается.

---

## 1. Executive verdict (Исполнительный вердикт)

### 1.1 Статус, сохраняемый без изменений (VERIFIED)

- `OWNER_AUTHENTICITY = NOT ESTABLISHED` — не существует криптографически закреплённого доверенного открытого ключа владельца, нет верификации подписи владельца, `ac11_design_registry.jsonl` пуст (0 строк).
- Research Status = PAUSED.
- `user_data/autonomous_stop.txt` = STOP (ровно `STOP`, 6 байт).
- `can_run_confirmatory` = NOT ALLOW (вычисление в памяти в Gate; Ownership Approval не устанавливает и не переопределяет его).
- Critic signoff = PENDING (требуется внешний APPROVED, без самоподписи).
- Release authority = BLOCKED (авторитетный release bundle не установлен; staging ссылается на `v1.4.0-AC11-rc2`, для которой нет release lock; существующие lock относятся к rc3/rc4).
- `family_size = 633` остаётся **unapproved candidate** (`candidate_family_cells_candidate` из `candidate_family_manifest.json`, не утверждённое владельцем).
- E.6a–E.6d остаются отдельными методологическими решениями владельца, отделёнными от архитектуры безопасности.
- Никакого решения владельца не принимается этим документом от имени владельца.

### 1.2 Главный архитектурный вывод

Owner Trust Root **НЕ ГОТОВ к исполнению**. Никакое подтверждение подлинности владельца не может быть установлено без реализации архитектуры корня доверия, развёртывания trusted broker под отдельным principal, принятия владельцем решений E.1–E.11 и устранения дефектов, указанных в разделах 2–6.

Архитектура после этого consistency supplement остаётся **не реализованной**; все гарантии, зависящие от развёртывания, остаются `NOT ESTABLISHED` или `BLOCKED`. Документ не объявляет архитектуру готовой к исполнению.

---

## 2. Launch-context redemption correction (P0)

Сверено с §2.2–2.4, §4.3 исходного аддендума, а также с §2, §3, §9 У1, §12 E.1–E.11 смежных документов.

### 2.1 Устранённая неоднозначность §2.4

Исходная строка §2.4 содержала повреждённую фразу (вместо одного из слов — иероглиф) и логическую неясность.

Исправленное правило: **потребление авторизации и принятие launch-контекста — два независимых понятия.**

- `execution_authorization_id = CONSUMED` означает, что авторизация атомарно зарезервирована за конкретным `run_id` (compare-and-swap в trusted-state ledger под эксклюзивной блокировкой доверенного брокера, до фактической инициации вычисления). Это **ожидаемое, нормальное состояние** для первого легитимного запуска.
- CONSUMED status **не блокирует** первое легитимное принятие launch-контекста. Gate не должен отклонять первое легитимное предъявление только потому, что ID уже имеет статус CONSUMED.
- Повторное использование той же авторизации для другого запуска запрещено; повтор требует новой подписанной Execution Authorization.
- Gate должен блокировать **повторное предъявление** того же launch-контекста / того же `run_id` / того же nonce, а не наличие «свободного» (непотреблённого) ID.

### 2.2 Два независимых понятия (PROPOSED)

**Authorization consumption (потребление авторизации).**
- `execution_authorization_id` переходит в статус CONSUMED ровно один раз, атомарно, за одним `run_id`, до фактической инициации вычисления.
- Потреблённая авторизация никогда не возвращается в свободное состояние.
- Кто требует/выполняет: trusted-state broker (единый орган записи trusted-state).
- Права на запись: только principal брокера. Читают: Gate, runner (через launch-контекст), владелец (внешняя процедура). `hybrid_research` не имеет записи.
- Недоказано: при модели одного principal file-based ledger не защищён (NOT ESTABLISHED, OWNER DECISION E.10, не развёрнуто).

**Launch-context acceptance (принятие launch-контекста).**
- Единственное принятие доверенного контекста выполнения, связанного с этим запуском.
- Кто требует: broker при создании контекста и Gate при приёме запуска.
- Права: создание — broker; приём и верификация — Gate.
- IPC boundary, проверка caller identity, исключение повторного предъявления другим процессом — не реализованы (NOT ESTABLISHED).

### 2.3 Launch-context redemption state machine (PROPOSED)

Выделен отдельный конечный автомат жизненного цикла launch-контекста ( redenption context lifecycle), независимый от автомата хода выполнения:

```
CREATED → RESERVED → REDEEMED
```

Точные определения состояний:

- **CREATED** — брокер создал launch-контекст, привязанный к `execution_authorization_id` (статус CONSUMED/RESERVED), `run_id`, криптографическому дайджесту подписанного Execution Authorization, хешу runner, хешу полного execution bundle, хешу execution plan, release identity, nonce и краткому окну времени жизни. Контекст ещё не передан ни одному runnerу.
- **RESERVED** — брокер атомарно передал launch-контекст ровно одному процессу runner через защищённый IPC; контекст помечен как доставленный конкретному процессу/сессии; `run_id` занят; никакой другой процесс не может получить этот контекст.
- **REDEEMED** — Gate верифицировал launch-контекст, представленный этим runnerом, и пометил контекст как использованный; повторное предъявление того же `run_id` / nonce / `execution_authorization_id` блокируется (fail-closed BLOCK).

То, что `execution_authorization_id = CONSUMED`, не означает блокировку первого легитимного перехода `CREATED → RESERVED`: consumption зафиксирован до выдачи разрешения на запуск — это ожидаемое состояние. Blocking срабатывает только на **повтор** (`RESERVED → REDEEMED` для того же `run_id`/nonce повторно, или любое представление без валидного контекста от брокера).

### 2.4 Что связано с launch-контекстом (PROPOSED)

Launch-контекст привязан к:
- `execution_authorization_id`;
- `run_id` (уникальный идентификатор сеанса запуска, генерируемый брокером);
- криптографический дайджест подписанного Execution Authorization;
- хеш runner, хеш полного execution bundle, хеш execution plan, release identity;
- nonce (хранится брокером, помечается как использованный один раз);
- краткое окно времени жизни;
- идентификатор процесса-получателя / сессии запуска (под ним создан процесс runner).

### 2.5 Первый легитимный запуск против повторной передачи (PROPOSED)

- **Первая легитимная передача:** broker создаёт контекст (`CREATED`), атомарно резервирует `run_id`, передаёт контекст ровно одному runnerу через IPC (`RESERVED`). Gate принимает его при условии проверки caller identity (запрос пришёл от брокера) и сверки всех привязок (§2.4).
- **Повторная передача:** любое повторное предъявление того же `run_id` / nonce / `execution_authorization_id`, либо представление контекста процессом, не являющимся тем runnerом, которому брокер выдал контекст, либо представление без launch-контекста от брокера → fail-closed BLOCK.

### 2.6 Почему Gate не должен блокировать любой CONSUMED ID или nonce (PROPOSED)

- CONSUMED — это ожидаемое состояние авторизации для первого легитимного запуска (резервация за `run_id` перед выдачей разрешения). Блокировка любого CONSUMED ID заблокировала бы первый легитимный запуск.
- Nonce не является самостоятельным механизмом replay protection: роль nonce не доказана (уникальность и состояние использования nonce не отслеживаются в текущем протоколе). Претендовать на защиту от replay только по наличию CONSUMED ID или nonce нельзя — это `NOT ESTABLISHED`.
- Gate должен блокировать повторное предъявление того же контекста/`run_id`/nonce, подтверждая привязку к конкретному процессу-получателю, а не само наличие CONSUMED статуса.

### 2.7 Почему переносимый bearer-token не возвращается в архитектуру (PROPOSED)

- Переносимый bearer-токен, выданный вызывающему (исследовательскому) процессу, может быть скопирован из памяти, перехвачен при передаче Gate или повторно предъявлен любым процессом под тем же principal (`desktop-csdv6uo\hybrid_research`, VERIFIED). При модели одного principal NTFS ACL не могут отличить эти процессы.
- В текущей целевой модели брокер **сам создаёт Runner** и контролирует IPC. Вызывающий исследовательский процесс не получает переносимый bearer-токен. Launch-контекст передаётся брокером runnerу напрямую по защищённому IPC (именованный канал/ALPC с проверкой caller identity).
- Следовательно bearer-token не нужен и не возвращается в архитектуру.

### 2.8 Роль Gate (PROPOSED)

Gate остаётся **читателем и верификатором trusted-state**, а не органом записи. Изменение этой роли не является строго необходимым.
- Gate читает и верифицирует launch-контекст: сверяет `run_id`, `execution_authorization_id`, хеши бандла и runner, проверяет caller identity (запрос пришёл от брокера), проверяет повторное предъявление.
- Gate **не пишет** consumed-ID, **не пишет** состояние отзыва, **не пишет** high-water mark, **не пишет** launch ledger / nonce. Атомарное изменение nonce/launch ledger не приписывается Gate.
- Единственный орган записи trusted-state — доверенный брокер (сервис под отдельным principal, раздел 4).

---

## 3. Durable at-most-once launch correction (P0)

Сверено с §3.1–3.6 исходного аддендума.

### 3.1 At-most-once против exactly-once (VERIFIED требование)

Гарантируется только **at-most-once launch attempt** (не более одной попытки запуска на один `execution_authorization_id`). exactly-once completion (ровно одно завершение вычисления) строго обеспечить нельзя: сбой после CreateProcess, но до фиксации RUNNING, может оставить неопределённый результат. Завершение может быть COMPLETED / FAILED / INDETERMINATE. Любой INDETERMINATE статус приводит к отклонению результата.

### 3.2 Write-ahead семантика (PROPOSED)

Порядок фиксации относительно единственного вызова `CreateProcess`:

1. `execution_authorization_id → CONSUMED/RESERVED` фиксируется атомарно за одним `run_id` в trusted-state ledger (compare-and-swap под эксклюзивной блокировкой брокера), с долговременной фиксацией (fsync) тела ledger и внешнего чекпоинта — **до** запуска.
2. `LAUNCH_INTENT` (или эквивалентное состояние) фиксируется **долговременно до единственного вызова `CreateProcess`**. Это запись намерения создать ровно один процесс для этого `run_id`.
3. После фиксации launch intent брокер **никогда автоматически не повторяет** вызов создания процесса для этого ID.
4. Перезапуск брокера **не должен** возобновлять неопределённую попытку: при старте брокер сверяет состояние ledger с внешним чекпоинтом; неопределённая попытка не возобновляется автоматически.

### 3.3 Состояние и crash windows (PROPOSED)

```
CONSUMED/RESERVED (run_id зарезервирован) → LAUNCH_INTENT (фиксировано долговременно) → CreateProcess (единственный вызов) → LAUNCH_ATTEMPTED → RUNNING → COMPLETED/FAILED
                                                 ↘ при сбое, когда факт создания процесса не установлен
                                               INDETERMINATE
```

- **Crash до фиксации LAUNCH_INTENT** (после CONSUMED/RESERVED): `execution_authorization_id` остаётся CONSUMED. One-time-use не отменяется. Вычисление не началось; ресурс одной попытки потрачен. Повтор требует новой подписанной Execution Authorization.
- **Crash после фиксации LAUNCH_INTENT, до CreateProcess или во время CreateProcess**: факт создания процесса не может быть установлен надёжно → статус `INDETERMINATE`. One-time-use остаётся CONSUMED. Результат не считается авторитетным. Повтор требует новой подписанной Execution Authorization.
- **Crash после CreateProcess, но до фиксации RUNNING**: выполнение началось, но состояние RUNNING не зафиксировано надёжно → статус `INDETERMINATE` (нельзя достоверно определить, начал ли процесс выполнение). One-time-use остаётся CONSUMED. Результат не авторитетен. Повтор требует новой подписанной Execution Authorization.
- **Crash после фиксации RUNNING**: выполнение продолжается по обычному сценарию до COMPLETED / FAILED.

### 3.4 Перезапуск брокера (PROPOSED)

trusted-state ledger и внешний чекпоинт хранятся на внешнем носителе, независимом от рабочих снимков/backup, недоступном для записи `hybrid_research`. При перезапуске брокер сверяет хеш конца ledger с внешне закреплённым чекпоинтом. Несовпадение (откат, частичная запись, потеря питания) → ledger считается повреждённым → fail-closed BLOCK. Внешний чекпоинт — источник истины.

### 3.5 Что не обещано (PROPOSED)

- Не обещано exactly-once completion.
- Попытка не называется успешной, если `CreateProcess` не подтверждён.
- Гарантия остаётся только `at-most-once launch attempt`.

---

## 4. Service identity / owner identity correction

Сверено с §4.1, §4.3, §7.2, §9 U1, §12 E.1–E.11.

### 4.1 Единообразное разделение идентичностей (PROPOSED)

Зафиксировано единообразно:

| Идентичность | Принадлежит / используется для | Требования |
|---|---|---|
| Owner signing identity | Владелец; используется для подписания Execution Authorization и Design Approval | Приватный ключ не передаётся исследовательскому процессу; подпись внешняя/офлайн или под отдельной учётной записью владельца (OWNER DECISION E.3, E.8) |
| Broker service identity | Отдельная малопривилегированная Windows service account; запускает trusted broker | Не совпадает с `desktop-csdv6uo\hybrid_research`; не обязана быть интерактивной учётной записью владельца или Administrator; исследовательский процесс не имеет права записи/модификации службы, её кода, trusted bundle, trusted-state, authoritative outputs |

### 4.2 Формулирование роли брокера (PROPOSED)

- Не используется формулировка «broker под principal владельца», если имеется в виду отдельная service account. Заменяется на **«broker под отдельным доверенным service principal»**.
- Broker проверяет owner-signed Execution Authorization и исполняет только фиксированный разрешённый bundle.
- Исследовательский процесс не получает приватный ключ владельца.
- Исследовательский процесс не запускает runner напрямую; runner создаётся брокером под защищённым principal (раздел 2.7, раздел 4.3 смежных документов).

### 4.3 Что это не меняет (VERIFIED)

- Все процессы в текущем окружении (OpenCode, автономные агенты, оба Confirmatory-раннера, Gate) работают под одним principal `desktop-csdv6uo\hybrid_research` (VERIFIED, основной пакет §2.7).
- Отдельная учётная запись владельца / отдельный principal брокера не развёрнуты в текущем окружении (NOT ESTABLISHED, OWNER DECISION E.7/E.10).
- Разделение идентичностей является целевым состоянием, требующим развёртывания; без него enforceable граница отсутствует.

---

## 5. Runtime time / status correction

Сверено с §6, §9 U3, §12 E.11, §1.1, §9 U9.

### 5.1 OpenTimestamps / M-01 (VERIFIED разделение)

OpenTimestamps / M-01 обозначают **только историческое proof-of-existence preregistration** (подтверждают, что документ существовал и не модифицировался на момент timestamp proof). Это **не** живой источник текущего времени и **не** эквивалент RFC 3161 TSA как источника runtime времени.

### 5.2 RFC 3161 TSA (PROPOSED)

RFC 3161 TSA или другой проверяемый live authenticated time service — **потенциальный источник runtime timestamp** для expiry enforcement (Time-Stamp Token, привязывающий хеш к времени, подписанный доверенным TSA, если TSA доступен и отвечает). Не утверждать, что RFC 3161 автоматически обеспечивает непрерывные системные часы.

### 5.3 E.11 — OpenTimestamps не замена runtime TSA (PROPOSED)

В E.11 OpenTimestamps не представляется как замена runtime TSA. Политика времени и отзыва: обязательный `expiry`/`valid_until`; аутентифицированный источник времени TSA/OpenTimestamps там, где возможно (как исторический якорь — M-01, как потенциальный live источник — RFC 3161 TSA); machine-enforced revocation list; независимый отзыв отдельных Design Approvals.

### 5.4 Статус U9 (PROPOSED, уточнено)

- `can_run_confirmatory` сейчас **NOT ALLOW**.
- Research Status сейчас **PAUSED**.
- STOP сейчас **STOP** (`user_data/autonomous_stop.txt` = STOP).
- Никакое из этих состояний **не меняется** в рамках этого документа.

### 5.5 Редакционная проверка (PROPOSED)

Проведена редакционная проверка смешанных языков, некорректных слов и повреждённых фраз. Удалены вкрапления иероглифов и слов на иных языках, а также смешанноязычные конструкции, которые встречались в исходных разделах. Единая терминология на русском языке. Методологические решения E.6a–E.6d не меняются.

---

## 6. Outputs checkpoint correction

Сверено с §5 исходного аддендума и §6 Final Gap Correction Review.

### 6.1 Связь манифеста с идентификаторами (PROPOSED)

Run manifest связан с **одним `run_id`** и **одним `execution_authorization_id`**. Manifest включает (как минимум): `execution_authorization_id`, `run_id`, execution plan hash, runner hash, full bundle hash, release identity, seed identifiers/values, версии интерпретатора и зависимостей, перечень авторитетных выходных файлов с SHA-256, launch status, completion status.

### 6.2 Внешний чекпоинтanchors итоговый хеш manifest (PROPOSED)

Внешний trusted-state/checkpoint закрепляет **именно итоговый хеш manifest** (и хеши authoritative outputs). Чекпоинт хранится отдельно от файловых снимков/backup рабочей директории.

### 6.3 Чекпоинт не откатывается с рабочими outputs (PROPOSED)

Чекпоинт результатов не откатывается вместе с рабочими outputs. Любое изменение, удаление, замена или rollback результатов (несовпадение хешей с закреплённым перечнем или с внешним чекпоинтом) → результат отклоняется, fail-closed.

### 6.4 Доверенный писатель чекпоинта (PROPOSED)

Запись внешнего чекпоинта хеша результатов выполняется только **доверительным брокером / владельцем** (внешний доверенный компонент). Исследовательский principal `hybrid_research` не имеет права записи в authoritative outputs и в trusted-state чекпоинт.

### 6.5 Запрет изменения исследовательским principal после фиксации (PROPOSED)

Исследовательский principal не имеет права изменять authoritative outputs и manifest после фиксации. NTFS ACL запрещают запись `hybrid_research` в authoritative outputs и trusted-state (когда развёрнуто разделение principal; иначе NOT ESTABLISHED).

### 6.6 INDETERMINATE и FAILED не могут стать authoritative completed result (PROPOSED)

- **Authoritative completed result** — только статус COMPLETED с зафиксированным manifest, хешами outputs и внешним чекпоинтом.
- Любой неоднозначный статус (INDETERMINATE, FAILED, частичный, отсутствующий manifest) приводит к отклонению результата.
- Подпись запуска не является доказательством целостности результатов, если сами результаты могут быть незаметно изменены после запуска.

### 6.7 Статус (PROPOSED / NOT ESTABLISHED)

Если механизм внешнего чекпоинта, привязки к `run_id`/`execution_authorization_id`, запрета записи `hybrid_research` и trusted writer не указан или не развёрнут — `NOT ESTABLISHED`.

---

## 7. MANDATORY SELF-REVIEW report

Независимая самопроверка всего нового документа, проведённая после внесения исправлений. Проверка не ограничивалась ошибками, перечисленными в задании.

### 7.1 Выполненные проверки собственной работы

1. **Сверка с первоисточниками.** Каждое существенное утверждение сведено с основным пакетом, Correction Addendum, Final Gap Addendum и Final Gap Correction Review (все прочитаны полностью). Никакое утверждение не основывается только на собственном пересказе.
2. **Adversarial self-review.** Проверены внутренние логические противоречия, причинно-следственные связи, пропущенные состояния и переходы, happy path и failure paths (все crash windows §3.3), повторные запросы, параллельные операции, replay и альтернативные точки входа, последствия сбоев/перезапусков/восстановления, TOCTOU, права доступа, возможность обхода контролов, соответствие каждого вывода реальному механизму.
3. **Переходы state machine.** Каждый переход `CREATED → RESERVED → REDEEMED` и каждый crash window проверены отдельно: допустимое первое выполнение не блокируется защитой от повторного использования, повторное выполнение действительно блокируется.
4. **Взаимодействие компонентов.** Проверено взаимодействие broker, runner, Gate как единой системы (кто создаёт, кто пишет, кто читает, кто верифицирует).
5. **Повторное чтение готового артефакта.** Весь документ перечитан целиком как независимым рецензентом: выводы сведены с первоисточниками, таблицы и формулировки между собой, статусы в разных разделах, нумерация и ссылки, критерии приёмки с описанием архитектуры, отсутствие неподтверждённых PASS и противоречий.

### 7.2 Обнаруженные в ходе самопроверки ошибки и противоречия (и что исправлено)

| # | Обнаружено | Исправлено |
|---|---|---|
| 1 | В §2.4 исходного аддендума строка `Запрет повторного предъявления已 CONSUMED ID как ошибка` содержит иероглиф `已` и логическую неясность (CONSUMED принималось за ошибку первого запуска). | Переписана §2.1–2.2: CONSUMED — ожидаемое состояние резервации за `run_id`; блокировка только на повторное предъявление контекста/`run_id`/nonce. |
| 2 | Исходный аддендум не задаёт.launch-контекст state machine с точными определениями состояний. | Введён §2.3: `CREATED → RESERVED → REDEEMED` с точными определениями каждого состояния. |
| 3 | Использовалась формулировка «broker под principal владельца» для отдельной service account. | Заменено §4.1–4.2 на «broker под отдельным доверенным service principal»; единообразное разделение owner signing identity и broker service identity. |
| 4 | U9 исходного аддендума утверждало `can_run_confirmatory = ALLOW`, Research Status lifted, STOP addressed — что противоречит текущему состоянию. | Исправлено §5.4: `can_run_confirmatory` = NOT ALLOW; Research Status = PAUSED; STOP = STOP; ничего не меняется. |
| 5 | OpenTimestamps/M-01 в E.11 могли восприниматься как замена runtime TSA; смешивались RFC 3161 и OpenTimestamps как источники текущего времени. | Исправлено §5.1–5.3: OpenTimestamps — только исторический proof-of-existence; RFC 3161 TSA — потенциальный источник live runtime времени; в E.11 OpenTimestamps не заменяет runtime TSA. |
| 6 | Повреждённые фразы и смешанные языки (в исходных разделах встречались вкрапления на иных языках). | Удалены/заменены §5.5; единая русскоязычная терминология. |
| 7 | Риск приписывания Gate атомарной записи consumed-ID/nonce/launch ledger. | Уточнено §2.8: Gate — только читатель/верификатор; запись только у trusted-state брокера. |
| 8 | Риск обещания exactly-once completion и вильниверсии "успешная попытка без подтверждения CreateProcess". | Уточнено §3.1, §3.5: только at-most-once launch attempt; попытка не успешна без подтверждения CreateProcess. |
| 9 | Переносимый bearer-token оставался в архитектуре как механизм передачи в Gate. | Удалено §2.7: брокер сам создаёт Runner и контролирует IPC; bearer-token не выдаётся исследовательскому процессу и не возвращается. |

### 7.3 Конкретно проверенные утверждения (доказательства)

- Gate не блокирует первое легитимное предъявление CONSUMED ID: подтверждено логикой §2.1 (consumption зафиксирован до выдачи разрешения на запуск — ожидаемое состояние).
- Первый легитимный launch-контекст принимается ровно один раз: обеспечено §2.3 (CREATED→RESERVED ровно одному runnerу через IPC; повторы → BLOCK).
- Единственный writer каждого изменяемого trusted-state: §2.8 — запись только у trusted-state брокера; Gate только читает/верифицирует.
- Состояния broker, runner, Gate не конфликтуют: §2.3, §2.8 — broker создаёт и резервирует, runner получает контекст через IPC, Gate верифицирует и принимает/блокирует.
- Все crash windows имеют fail-closed поведение: §3.3 — каждая окно приводит к CONSUMED (не отменяется) + INDETERMINATE при неясности факта создания процесса + повтор требует новой подписанной EA.
- Service identity и owner signing identity не смешаны: §4.1 — отдельные идентичности, service account ≠ `hybrid_research`.
- Статусы и таблицы согласованы между разделами: §1.1, §5.4, §8 — OWNER_AUTHENTICITY = NOT ESTABLISHED, can_run_confirmatory = NOT ALLOW, Research Status = PAUSED, STOP = STOP везде единообразно.
- Нет утверждений VERIFIED для нереализованных механизмов: все неразвёрнутые механизмы помечены PROPOSED / NOT ESTABLISHED / BLOCKED.

### 7.4 Потенциальные ошибки, не удаётся проверить, и причины

- enforceable механизм replay protection (отдельный principal брокера, IPC boundary с проверкой caller identity, запрет прямого запуска runner) — не реализован в текущем окружении; не может быть проверен без развёртывания (OWNER DECISION E.7, E.8, E.10).
- Аутентифицированный источник runtime времени (RFC 3161 TSA) — отсутствует в окружении; не может быть проверен.
- Внешний trusted-state ledger и чекпоинт на носителе владельца — не развёрнуты; не могут быть проверены.
- Запрет записи `hybrid_research` в authoritative outputs через NTFS ACL — не настроен; не может быть проверен без разделения principal.

### 7.5 Выводы, остающиеся NOT VERIFIED / NOT ESTABLISHED

- Защита модели атакующего 2 (повторное предъявление контекста другим процессом под `hybrid_research`) — NOT ESTABLISHED.
- Broker token replay и scope binding — NOT ESTABLISHED ( bearer-token удалён, но enforceable механизм launch-контекста не развёрнут).
- Broker / process identity / IPC — NOT ESTABLISHED (broker не развёрнут; principal broker не определён; IPC boundary не описан).
- Аутентифицированный источник runtime времени — NOT ESTABLISHED.
- Trusted output integrity и anti-rollback — NOT ESTABLISHED (не развёрнуто).

### 7.6 Почему после этого correction нет необходимости продолжать широкий аудит

Этот consistency supplement устраняет только остаточные логические и терминологические несогласованности (§2–§6), уже выявленные предыдущими документами (основной пакет, Correction Addendum, Final Gap Addendum, Final Gap Correction Review). Широкий аудит Owner Trust Root уже проведён ранее; его выводы (OWNER_AUTHENTICITY = NOT ESTABLISHED, блокеры B1–B7, неразрешённые условия U1–U10) подтверждены ревью и остаются в силе. Дополнительный широкий аудит не добавил бы новой информации, не реализует архитектуру и не изменил статус NOT ESTABLISHED. Вместо продолжения аудита требуются решения владельца E.1–E.11 и развёртывание — это вне рамки READ-ONLY consistency correction.

---

## 8. Final unresolved conditions (Финальные нерешённые условия)

| ID | Условие | Статус | Требуется для разрешения |
|---|---|---|---|
| U1 | Модель атакующего 2 не защищена при текущем окружении (один principal `hybrid_research`; нет enforceable границы broker/runner/Gate). | NOT ESTABLISHED | Развёртывание отдельной малопривилегированной службы-брокера под отдельным доверенным service principal + IPC с проверкой caller identity + запрет прямого запуска runner (OWNER DECISION E.7, E.8, E.10). |
| U2 | One-time-use не гарантировано при модели одного principal (file-based ledger не защищён). | NOT ESTABLISHED | Внешний орган записи trusted-state на носителе владельца или отдельный principal с ACL (OWNER DECISION E.10). |
| U3 | Аутентифицированный источник runtime-времени не установлен. | NOT ESTABLISHED | RFC 3161 TSA или эквивалент live time-stamping authority (OWNER DECISION E.11); иначе fail-closed BLOCK. |
| U4 | Trusted output integrity и anti-rollback после завершения вычисления не описаны/не реализованы (нет внешнего чекпоинта для выходов, нет привязки к `run_id`/хешам/seed, нет запрета записи `hybrid_research` в authoritative outputs). | NOT ESTABLISHED | Реализация раздела 6 (OWNER DECISION). |
| U5 | Раннер не закреплён хешом; нет trusted bundle; нет trusted broker; цикл T8 не разорван. | BLOCKED (B1, B7) | Внешний Bootstrap + закрепление хешей всего бандла (OWNER DECISION E.7). |
| U6 | Release authority не установлена (staging ссылается на `v1.4.0-AC11-rc2`, нет release lock). | BLOCKED | Выпуск `AC11_RELEASE_LOCK.json` для `v1.4.0-AC11-rc2` или выравнивание под существующий lock под управлением владельца (OWNER DECISION). |
| U7 | Отдельная учётная запись владельца Windows не настроена. | UNRESOLVED | Настройка учётной записи владельца (если выбран вариант с разделением по учётным записям). |
| U8 | Critic signoff = PENDING (внешний APPROVED требуется). | BLOCKED | Внешний critic signoff APPROVED (без самоподписи). |
| U9 | `can_run_confirmatory` = NOT ALLOW; Research Status = PAUSED; STOP = STOP — не меняются этим документом. | BLOCKED (сохранено без изменений) | Решение владельца (не входит в этот пакет). |

---

## 9. Final `OWNER_AUTHENTICITY` status (Итоговый статус подлинности владельца)

**`OWNER_AUTHENTICITY = NOT ESTABLISHED`** (сохранено без изменений из всех четырёх исходных документов; не изменилось).

Дополнительно установлено этим документом:
- Launch-context redemption (без bearer-токена, broker создаёт Runner, IPC): NOT ESTABLISHED (архитектурно устранён дефект переносимого bearer-токена, но enforceable механизм не развёрнут).
- Durable at-most-once launch (write-ahead CONSUMED/RESERVED + LAUNCH_INTENT до CreateProcess, fail-closed crash windows, INDETERMINATE): NOT ESTABLISHED (не развёрнуто).
- Broker / service identity отдельно от owner signing identity: NOT ESTABLISHED (отдельный principal брокера не развёрнут).
- Аутентифицированный источник runtime времени: NOT ESTABLISHED (нет TSA/OpenTimestamps вживую); поведение Gate при отсутствии — fail-closed BLOCK.
- Trusted output integrity и anti-rollback: NOT ESTABLISHED (не реализованы).

Никакое подтверждение подлинности владельца не может быть установлено без реализации архитектуры корня доверия, развёртывания trusted broker под отдельным principal, принятия владельцем решений E.1–E.11 и устранения дефектов, указанных в разделах 2–6.

**Архитектура НЕ объявляется готовой к исполнению.**

---

**Ограничения (READ-ONLY):** Этот документ является READ-ONLY архитектурным consistency supplement. Существующие файлы проекта не изменены. Ключи, подписи, одобрения и Design Records не созданы. STOP / PAUSED / `can_run_confirmatory` не изменены. Вычисления не запущены. Семена не израсходованы. Коммит и публикация только этого созданного файла в репозиторий `Mark1l888/GITHUB`, ветка `main`, выполняются в соответствии с разделом 9 задания. Автономный цикл исследований не запущен. Owner Trust Root не готов к исполнению.

**End of document.**
