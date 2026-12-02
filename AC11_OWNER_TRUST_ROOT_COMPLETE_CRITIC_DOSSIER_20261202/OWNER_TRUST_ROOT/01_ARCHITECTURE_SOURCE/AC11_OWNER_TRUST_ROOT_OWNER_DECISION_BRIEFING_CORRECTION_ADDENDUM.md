# HYBRID 3.0 — AC-11: Owner Trust Root — Correction Addendum к Owner Decision Briefing

**Исправляемый документ:** `AC11_OWNER_TRUST_ROOT_OWNER_DECISION_BRIEFING.md` (разделы E.4, E.7, E.9, E.10, E.11 и итоговая таблица E.1–E.11).  
**Источник первичных документов:** `Mark1l888/GITHUB`, ветка `main` (опубликованные Owner Trust Root пакеты), в т.ч. `AC11_OWNER_TRUST_ROOT_FINAL_CONSISTENCY_ERRATUM.md` (последний consistency erratum).  
**Рабочая директория:** `D:\ft_userdata`  
**Дата:** 02.12.2026  
**Режим проекта:** EXPLORATORY_ONLY; Research Status = PAUSED; `user_data/autonomous_stop.txt` = STOP; holdout закрыт; Confirmatory не запускался; production не изменён.

---

## Примечание к объёму и ограничениям

Данный документ — **только коррекционный аддендум**. Он не переписывает Owner Decision Briefing целиком, не повторяет широкий аудит Owner Trust Root и не принимает никаких решений от имени владельца. Все решения E.1–E.11 остаются со статусом **OWNER DECISION** и ожидают явного выбора владельца.

Ограничения: не изменяется опубликованный Owner Decision Briefing; не изменяются код, Registry, Gate, Runner, манифесты, governance, preregistration, release locks, STOP, Research Status, HoldoutGuard; не создаются ключи, подписи, одобрения и Design Records; не запускаются вычисления; не расходуются семена; не развёртывается архитектура; не принимаются решения от имени владельца.

---

## 1. Executive verdict (исполнительный вердикт)

В опубликованном Owner Decision Briefing обнаружены несогласованности с последним архитектурным consistency erratum (`AC11_OWNER_TRUST_ROOT_FINAL_CONSISTENCY_ERRATUM.md`) в разделах E.4, E.7, E.9, E.10, E.11, а именно:

1. **E.4.** Briefing описывает канонизацию как `json.dumps(sort_keys=True)` + UTF-8 + без лишних пробелов + `ensure_ascii=False` и допускает представление этого как эквивалент RFC 8785 JCS. **Это неверно.** Стандартный Python `json.dumps(sort_keys=True)` не является RFC 8785 JCS (отличия в обработке чисел, NaN/Infinity, правилах экранирования, порядке ключей и отсутствии требования уникальности ключей). RFC 8785 JCS должен быть обязательным алгоритмом канонизации подписываемой JSON payload, а подпись и верификация должны выполняться над идентичными каноническими байтами.
2. **E.7.** Briefing не разделяет неизменяемый доверенный Bootstrap / execution bundle и изменяемое trusted-state; внешний носитель одновременно рассматривается как место для Bootstrap и для изменяемого trusted-state. Также заявлена атомарность «запись в consumed-ID ledger + старт выполнения», что не устойчиво к TOCTOU и не гарантируется между fsync внешнего ledger и CreateProcess.
3. **E.9.** Briefing помещает момент consumption «непосредственно перед первым RNG/DGP шагом», тогда как архитектура требует резервирования/потребления до создания процесса (до CreateProcess) и фиксации `LAUNCH_INTENT` до единственного CreateProcess. Также ошибочно представлен выбор между «отдельной Execution Authorization» и «отсутствием отдельной Execution Authorization» — последний вариант является недопустимым дефектом P1, а не допустимой реализацией.
4. **E.10.** Требуется согласование с erratum: единственный writer trusted-state — брокер; Gate — только читатель; переход `RESERVED → REDEEMED` фиксируется только брокером; crash window между запросом Gate и подтверждением брокера остаётся `NOT ESTABLISHED`; недопустим возврат к упрощённому протоколу, где consumed-ID является единственным replay control.
5. **E.11.** Требуется сохранение строгого разделения OpenTimestamps/M-01 (исторический proof-of-existence) и RFC 3161 TSA (потенциальный источник runtime-времени), а также обязательные требования к верификации TSA; недопустимо утверждать, что наличие RFC 3161 endpoint само по себе доказывает текущее время.

**Итоговый статус:** `OWNER_AUTHENTICITY = NOT ESTABLISHED` (сохранено без изменений). Owner Trust Root **не объявляется готовым к исполнению**. Архитектура не развёрнута; enforceable механизмы не проверены.

---

## 2. E.4 — Canonicalization of signed payloads (P0) — коррекция

### 2.1 Что есть в briefing (требуется исправление)

В разделе E.4 briefing и в итоговой таблице (строка E.4) канонизация полезной нагрузки описана как:
- JSON с `sort_keys`,
- UTF-8,
- без лишних пробелов,
- `ensure_ascii=False`.

Это **недостаточно** для утверждения о соответствии RFC 8785 JCS, и standard Python `json.dumps(sort_keys=True)` некорректно представляется как эквивалент JCS.

### 2.2 Исправленное положение

**2.2.1 Обязательный алгоритм.** Канонизацией подписываемой JSON payload (Ownership Approval / Execution Authorization / дизайн-рекорд) является **RFC 8785 JCS (JSON Canonicalization Scheme)**. JCS является обязательным алгоритмом; любая иная канонизация (в т.ч. «простая сортировка ключей») недопустима для подписываемых полезных нагрузок.

**2.2.2 `json.dumps(sort_keys=True)` не эквивалентен JCS.** Стандартный Python `json.dumps(sort_keys=True)` **не может** выдаваться за RFC 8785 JCS. Отличия, в частности:
- `json.dumps` с параметром по умолчанию `allow_nan=True` может emit `NaN`, `Infinity`, `-Infinity`, которые не являются корректными JSON-числами (RFC 8259) и недопустимы в JCS.
- Формат чисел Python (представление float, экспонента, знаки, ведущие нули) не соответствует каноническому числовому формату RFC 8785.
- Правила экранирования строк Python и JCS различаются (JCS экранирует только обязательные символы RFC 8259; остальной Unicode сохраняется как UTF-8).
- `sort_keys=True` сортирует ключи, но не устанавливает отсутствие несущественных пробелов, канонические разделители и не отвергает некорректные числовые значения.

Для получения JCS-байт необходимо использовать специализированную реализацию RFC 8785 JCS (канонизатор JSON), а не `json.dumps(sort_keys=True)`.

**2.2.3 Отклонение duplicate JSON keys.** JCS определяется над JSON-объектом с уникальными именами членов. Наличие дублирующихся ключей в объекте делает канонизацию неопределённой — такие полезные нагрузки **должны быть отвергнуты** (fail-closed BLOCK) на этапе парсинга/канонизации, до подписания или верификации.

**2.2.4 Отклонение NaN / Infinity и недопустимых числовых значений.** `NaN`, `Infinity`, `-Infinity` и иные некорректные числовые представления не являются валидными JSON-числами и недопустимы в JCS. При их наличии полезная нагрузка отвергается.

**2.2.5 Отклонение неизвестных полей, неоднозначного encoding и некорректного представления payload.**
- Неизвестные / неожиданные поля в подписываемой полезной нагрузке — отвергаются (схема полезной нагрузки фиксирована; любое изменение любого поля инвалидирует подпись).
- Encoding: канонические байты — строго UTF-8 без BOM; неоднозначное или не-UTF-8 представление — отвергается.
- Некорректное представление payload (невалидный JSON, неканоничная序列зация, несоответствие RFC 8785) — отвергается.

**2.2.6 Подпись и верификация над идентичными каноническими байтами.** Подпись вычисляется над JCS-каноническими байтами полезной нагрузки; верификация выполняется над теми же идентичными каноническими байтами. Любое различие в байтах между стороной подписи и стороной верификации → fail-closed BLOCK. Байты, подписанные владельцем, должны быть идентичны байтам, проверяемым брокером/Гейтом.

### 2.3 Что НЕ меняется

- Алгоритм подписи Ed25519 detached (рекомендация пакета по умолчанию, не выбрана автоматически) остаётся без изменения.
- Структура обязательных полей полезной нагрузки (`key_id`, `expiry`/`valid_until`, алгоритм, `signature_ref` и пр. §6 основного пакета) остаётся без изменения.
- Факта отсутствия реализации верификации подписи в текущем Gate (VERIFIED, основной пакет §2.2) не отменяется.

---

## 3. E.7 — Bootstrap / trusted-state separation (P1) и at-most-once / TOCTOU (P0)

### 3.1 Разделение на два объекта (A и B)

В briefing внешний носитель одновременно рассматривается как место для неизменяемого Bootstrap и для изменяемого trusted-state. Это недопустимое смешивание. Исправлено:

#### A. Immutable trusted bootstrap / execution bundle (неизменяемый доверенный бутстроп / бандл выполнения)

- Находится на внешнем носителе владельца (или ином защищённом расположении), **read-only** или иным образом защищён от записи для `hybrid_research`.
- Содержит **закреплённые hashes** всего trusted release bundle (оба раннера, модуль Gate, модули реестра, конфигурацию, интерпретатор Python, зависимости, переменные окружения, пути импорта) и доверенную процедуру проверки/запуска.
- **Не изменяется автономным агентом.** `hybrid_research` не имеет права записи в бандл и в его хеш-пин.
- Брокер может **читать и верифицировать** бандл (пересчитывает хеш каждого компонента перед каждым запуском; несовпадение → fail-closed BLOCK).

#### B. Mutable trusted-state (изменяемое доверенное состояние)

Состав:
- consumed-ID ledger (реестр потреблённых `execution_authorization_id`);
- launch-context state (`CREATED → RESERVED → REDEEMED`);
- revocation list (список отзыва ключей и отдельных одобрений);
- high-water mark (высоководная отметка доверенного времени);
- output checkpoint (внешний чекпоинт хеша результатов/манифеста).

Mutable trusted-state **допускает запись только единственному авторитетному writer — broker service principal**.

### 3.2 Как брокер получает право записи (и почему hybrid_research — нет)

- Брокер работает под отдельной малопривилегированной **Windows service account** (service principal), отличной от `desktop-csdv6uo\hybrid_research` и от учётной записи владельца.
- Право записи в trusted-state (ledger, revocation list, high-water mark, output checkpoint, переход `RESERVED → REDEEMED`) предоставляется брокеру через **NTFS ACL** с отключённым наследованием: запись разрешена только principal брокера; чтение — Gate, runner, владелец.
- `hybrid_research` **не получает** права записи, потому что при модели одного principal процесс под `hybrid_research` мог бы прочитать, изменить, удалить, заменить или откатить журнал — one-time-use де-факто становится многоразовым, модель атакующего 2 (автономный агент под `hybrid_research`) остаётся NOT ESTABLISHED/NOT PROTECTED.
- Владелец **не является конкурирующим writerом trusted-state**: владелец инициирует действие **подписанным внешним запросом** (внешнее/офлайн или аппаратное подписание), брокер проверяет подпись и **самостоятельно выполняет запись**.

### 3.3 Где находится checkpoint (физически / логически)

- Физически: на **внешнем носителе владельца**, отдельном от immutable bootstrap bundle (или в отдельном разделе того же носителя, но с иным режимом доступа — см. §3.4).
- Логически: checkpoint содержит хеш конца (tail) consumed-ID ledger и/или хеш最終го output manifest; является **источником истины** при перезапуске брокера (сверка хеша конца ledger с внешне закреплённым чекпоинтом; несовпадение → ledger повреждён → fail-closed BLOCK).

### 3.4 Что происходит, если внешний носитель отсутствует

Если внешний носитель (с Bootstrap и/или trusted-state) отсутствует, не подключён или недоступен:
- брокер не может прочитать бандл и не может прочитать/записать trusted-state;
- запуск **блокируется** (fail-closed BLOCK); никакое выполнение не инициируется;
- архитектура в текущем окружении **не развёрнута** → enforceable механизм `NOT ESTABLISHED`.

### 3.5 Почему полностью read-only носитель не может быть единственным изменяемым ledger storage

Полностью read-only носитель **не принимает записей**. Изменяемый trusted-state (consumed-ID ledger, launch-context, revocation list, high-water mark, output checkpoint) по определению требует возможности записи. Поэтому:
- нельзя объявить один и тот же USB-носитель одновременно **и** полностью read-only для Bootstrap, **и** единственным изменяемым хранилищем ledger;
- immutable bootstrap bundle — read-only / защищён от записи;
- mutable trusted-state — записывается только брокером (отдельный principal, отдельное 보호еное расположение);
- не declaring один USB-носитель автоматическим решением всех задач: защита от того же principal обеспечивается разделением principal и режимами доступа, а не само по себе наличием носителя.

### 3.6 At-most-once / TOCTOU correction (исправление утверждения об атомарности)

**Утверждение briefing, подлежащее исправлению (строка E.7):** «запись в consumed-ID ledger и старт выполнения атомарны».  
Это утверждение **неверно** и не гарантируется: нельзя заявлять атомарность между fsync внешнего ledger и вызовом `CreateProcess`. Исправлено на единую модель ниже.

#### Единая модель запуска (at-most-once)

```
CONSUMED/RESERVED → LAUNCH_INTENT (durable) → CreateProcess (single call) → LAUNCH_ATTEMPTED → RUNNING → COMPLETED/FAILED
```

При неопределённом исходе допустим статус `INDETERMINATE`.

Требования:
1. **Durable `CONSUMED/RESERVED` до launch.** `execution_authorization_id` фиксируется как consumed в trusted-state ledger до任何 фактического запуска.
2. **Durable `LAUNCH_INTENT` до единственного `CreateProcess`.** Намерение запуска фиксируется耐久 в trusted-state до вызова `CreateProcess`.
3. **Никакого автоматического повторного `CreateProcess` после `LAUNCH_INTENT`.** Повторный вызов создания процесса не выполняется автоматически.
4. **После сбоя autorization остаётся consumed.** One-time-use не отменяется при сбое; повтор требует новой подписанной Execution Authorization.
5. **Неопределённый результат → `INDETERMINATE`.** Если факт создания процесса не установлен (сбой до, во время или сразу после `CreateProcess` до фиксации `RUNNING`), статус — `INDETERMINATE`; результат не авторитетен.
6. **Retry требует новой Execution Authorization и новой подписи владельца.**

Гарантия остаётся **at-most-once launch attempt**, а не exactly-once completion. exactly-once completion строго обеспечить нельзя (при сбое между `CreateProcess` и фиксацией `RUNNING` статус `INDETERMINATE`; любой `INDETERMINATE` приводит к отклонению результата).

Crash window между запросом Gate и подтверждением брокера остаётся `NOT ESTABLISHED` (ERRATUM §2.3); при сбое в этом окне Gate не знает, зафиксировал ли брокер переход, и без подтверждения брокера — fail-closed BLOCK.

---

## 4. E.9 — Execution Authorization semantics (P0) — коррекция

### 4.1 Что есть в briefing (требуется исправление)

В briefing E.9 consumption описан как момент «непосредственно перед первым RNG/DGP шагом», а также представлен ложный выбор между «отдельная Execution Authorization» и «отсутствие отдельной Execution Authorization (названо недопустимым дефектом)». Оба требуют исправления.

### 4.2 Исправленное положение

**4.2.1 Reservation/consumption до создания процесса.** Резервирование и потребление `execution_authorization_id` происходят **до создания процесса** (до `CreateProcess`), а не перед первым RNG/DGP шагом. `LAUNCH_INTENT` фиксируется durably до единственного вызова `CreateProcess`.

**4.2.2 Авторизация может быть потрачена, даже если RNG/DGP не начался.** Потребление Execution Authorization фиксируется на этапе инициации запуска; если выполнение не доходит до первого RNG/DGP шага (сбой, отказ, прерывание), autorization **не возвращается** в свободное состояние. One-time-use не отменяется.

**4.2.3 Отказ после consumption не восстанавливает авторизацию.** При сбое после Consumption ID остаётся consumed. Повтор попытки требует нового `execution_authorization_id` — новой подписанной Execution Authorization с новой подписью владельца.

**4.2.4 Устранение ложного выбора.** Допустим только один вариант: **отдельная одноразовая Execution Authorization** (`execution_authorization_id`, UUID v4, отличный от `design_approval_id`). Вариант «отсутствие отдельной Execution Authorization» — недопустимый дефект P1, исправленный в аддендумах; он **не является** допустимой реализацией и не может प्रस्तावляться как вариант.

**4.2.5 E.9 как решение владельца.** E.9 формулируется как **решение владельца об acceptance обязательного требования отдельной одноразовой Execution Authorization**:
- Valid Design Approval (многоразовый, не авторизующий вычисления) недостаточен для Confirmatory A+B;
- требуется отдельный Execution Authorization **плюс** все независимые предусловия управления (`can_run_confirmatory == ALLOW`, STOP снят, PAUSED снят, критик signoff = APPROVED, release bundle alignment и пр.);
- отказ от этого требования означает, что Confirmatory A+B **не может выполняться** по данной архитектуре.

---

## 5. E.10 — Trusted-state / replay ledger correction (P0) — согласование с erratum

E.10 согласуется с последним consistency erratum (`AC11_OWNER_TRUST_ROOT_FINAL_CONSISTENCY_ERRATUM.md`, §2, §3, §4):

- **Единственный writer trusted-state — брокер.** Gate — только читатель/верификатор; Gate не пишет consumed-ID, не пишет состояние отзыва, не пишет high-water mark, не пишет launch ledger/nonce.
- **Потребление Execution Authorization отдельно от принятия launch-контекста.** Это два независимых понятия (ARCH-CORR §2; SUPPLEMENT §2).
- **Launch-context `CREATED → RESERVED → REDEEMED`.**
- **Единственный writer перехода `RESERVED → REDEEMED` — брокер.** Атомарная фиксация перехода в trusted-state под эксклюзивной блокировкой брокера.
- **Gate допускает выполнение только после положительного подтверждения брокера.** Без подтверждения — fail-closed BLOCK.
- **Crash window между запросом Gate и подтверждением брокера остаётся `NOT ESTABLISHED`.** При сбое брокера после получения запроса Gate, но до durable фиксации REDEEMED и отправки подтверждения, Gate не знает, зафиксировал ли брокер переход; повтор запроса может привести к неопределённому состоянию.
- **После перезапуска брокера одноразовость не снимается.** trusted-state ledger и внешний чекпоинт耐久; брокер не возобновляет неопределённую попытку автоматически; `RESERVED → REDEEMED` для уже зафиксированного `run_id` не повторяется.
- **Durable launch intent до `CreateProcess`** (см. §3.6).

Не возвращаться к упрощённому протоколу, где consumed-ID является единственным replay control. Nonce / PID / подпись токена недостаточны без enforceable механизма уникальности и состояния использования под разделением principal.

---

## 6. E.11 — Runtime time verification criteria (P1) — коррекция

Сохраняется строгое различие:

| Понятие | Содержание | Живой источник текущего времени? |
|---|---|---|
| **OpenTimestamps / M-01** | Историческое proof-of-existence preregistration документа (подтверждает существование и неизменность документа к моменту timestamp proof). | **Нет** — исторический якорь, не эквивалентен RFC 3161 TSA. |
| **RFC 3161 TSA (или équivalent live authenticated time service)** | Time-Stamp Token, привязывающий хеш к времени, подписанный доверенным TSA, если TSA доступен и отвечает. Потенциальный источник аутентифицированного runtime timestamp. | **Да** — потенциальный источник runtime-времени в момент верификации. В текущем окружении не настроен и не доступен. |
| **Expiry enforcement** | Проверка `now <= valid_until` с аутентифицированным временем. | Требует аутентифицированного источника времени; при отсутствии — Gate fail-closed BLOCK. |

Четыре различных понятия времени (A–D) сохраняются без изменений:
- **A** — M-01 timestamping preregistration документа (исторический);
- **B** — Approval issued-at / expiry (`approval_date`, `authorization_date`, `expiry`/`valid_until` в подписанной полезной нагрузке);
- **C** — Trusted current time (доверенное текущее время для проверки `now <= valid_until`);
- **D** — Monotonic rollback-resistant high-water mark (внешнем trusted-state).

**OpenTimestamps/M-01 ≠ RFC 3161 TSA.** Не использовать `TSA/OpenTimestamps` как единый альтернативный источник времени.

### Обязательные требования к верификации RFC 3161 TSA

Если используется RFC 3161 TSA как источник runtime-времени, верификация должна включать:
1. **Свежий непредсказуемый nonce / challenge** — защита от replay запроса/ответа TSA.
2. **Корректный `messageImprint`** — хеш подписываемых данных совпадает с оттиском в TST.
3. **Проверка подписи TSA** — криптографическая верификация подписи Time-Stamp Token доверенным ключом TSA.
4. **Проверка certificate chain и timestamping purpose** — цепочка сертификатов TSA валидна, сертификат имеет расширение timestamping purpose, не отозван, срок действия не истёк.
5. **Проверка `genTime`** — время генерации метки в TST соответствует ожидаемому диапазону и не лежит в будущем.
6. **Учёт `accuracy`** — неопределённость времени (accuracy) учитывается при проверке свежести (`now <= valid_until` с поправкой на accuracy).
7. **Ограничение времени ответа и replay** — ответ TSA получен в установленное время; повторные/устаревшие ответы отвергаются.
8. **Fail-closed BLOCK** — при недоступности TSA, недействительном ответе, ошибке подписи/цепочки/времени или истечении лимита ответа — выполнение блокируется (fail-closed BLOCK).

Не утверждать, что наличие RFC 3161 endpoint само по себе доказывает текущее время. Аутентифицированного источника runtime-времени в текущем окружении не существует → `U3 = NOT ESTABLISHED`; при отсутствии аутентифицированного времени expiry enforcement не надёжна и Gate fail-closed BLOCK.

---

## 7. Consistency matrix (матрица согласованности E.1–E.11)

Строки итоговой таблицы E.1–E.11 соответствуют развернутым разделам 2–6 данного аддендума и опубликованным первичным документам.

| ID | Раздел аддендума | Исправлено | Статус решения |
|---|---|---|---|
| E.1 | — (не изменяется) | — | OWNER DECISION (не выбрано автоматически) |
| E.2 | — (не изменяется) | — | OWNER DECISION |
| E.3 | — (не изменяется) | — | OWNER DECISION |
| E.4 | §2 | RFC 8785 JCS обязателен; `sort_keys=True` не эквивалентен JCS; отклонение duplicate keys, NaN/Infinity, неизвестных полей и некорректного encoding; подпись и верификация над идентичными каноническими байтами | OWNER DECISION (Ed25519 detached — рекомендация, не выбрана автоматически) |
| E.5 | — (не изменяется) | — | OWNER DECISION |
| E.6a–E.6d | — (не изменяются) | — | OWNER DECISION (методологический блок, отделён от безопасности) |
| E.7 | §3 | Разделение immutable bootstrap bundle (A) и mutable trusted-state (B); единственный writer trusted-state — брокер; где находится checkpoint; действие при отсутствии носителя;なぜ read-only ≠ mutable ledger storage; исправление TOCTOU (отказ от Claims об атомарности ledger + CreateProcess) | OWNER DECISION (не развёрнуто, NOT ESTABLISHED, U5/BLOCKED) |
| E.8 | — (не изменяется) | — | OWNER DECISION (разделение broker service identity и owner signing identity сохранено) |
| E.9 | §4 | Consumption до CreateProcess; `LAUNCH_INTENT` до единственного CreateProcess; авторизация тратится даже без RNG/DGP; отказ не восстанавливает autorization; отказ от ложного выбора (отдельная одноразовая Execution Authorization обязательна; Confirmatory A+B невозможен без неё) | OWNER DECISION (не реализован, PROPOSED) |
| E.10 | §5 | Единственный writer — брокер; Gate read-only; потребление отдельно от принятия launch-контекста; `CREATED → RESERVED → REDEEMED`; единственный writer перехода REDEEMED — брокер; Gate после подтверждения брокера; crash window NOT ESTABLISHED; после перезапуска одноразовость сохраняется; durable launch intent до CreateProcess; не упрощённый протокол consumed-ID как единственного replay control | OWNER DECISION (не развёрнуто, NOT ESTABLISHED, U2) |
| E.11 | §6 | Разделение исторического (OpenTimestamps/M-01) и runtime-времени (RFC 3161 TSA); обязательные требования к верификации TSA (nonce, messageImprint, подпись, certificate chain + timestamping purpose, genTime, accuracy, лимит ответа, replay, fail-closed BLOCK); наличие endpoint не доказывает текущее время | OWNER DECISION (аутентифицированный источник времени отсутствует, NOT ESTABLISHED, U3) |

Единый writer trusted-state — брокер (E.7/E.10). Gate — read-only (E.7/E.10). Owner signing identity ≠ broker service identity (E.8). Imm bootstrap ≠ mutable ledger (E.7). Consumption ≠ первый RNG шаг (E.9). Gate не имеет права записи (E.10). Историческое ≠ runtime время (E.11). E.6a–E.6d не изменены.

---

## 8. MANDATORY SELF-REVIEW

Проведена после подготовки аддендума. Проверка не ограничивается ошибками из задания.

### 8.1 Выполненные проверки

1. **Возврат к первоисточникам.** Каждое исправление сведено с `AC11_OWNER_TRUST_ROOT_FINAL_CONSISTENCY_ERRATUM.md` (последний consistency erratum), `AC11_OWNER_TRUST_ROOT_FINAL_CONSISTENCY_SUPPLEMENT.md`, `AC11_OWNER_TRUST_ROOT_FINAL_ARCHITECTURE_CORRECTION_ADDENDUM.md` и опубликованным Owner Decision Briefing. Утверждения основаны на прямой инспекции текста документов.
2. **JCS не подменён `sort_keys=True`.** Проверено独立: §2.2.2 явно утверждает, что стандартный Python `json.dumps(sort_keys=True)` не является RFC 8785 JCS, и перечислены отличия (NaN/Infinity, формат чисел, экранирование, разделители). Требуется специализированная реализация RFC 8785 JCS.
3. **Отсутствие обещания atomic CreateProcess + ledger.** Проверено: §3.6 явно отказывается от претензии на атомарность между fsync внешнего ledger и `CreateProcess`; заявляется только at-most-once launch attempt, не exactly-once completion.
4. **Все crash windows проверены.** Проверены: сбой до фиксации LAUNCH_INTENT (authorization остаётся consumed), сбой после LAUNCH_INTENT до/во время CreateProcess (INDETERMINATE), сбой после CreateProcess до фиксации RUNNING (INDETERMINATE), crash window между запросом Gate и подтверждением брокера (NOT ESTABLISHED, ERRATUM §2.3).
5. **Единственный writer trusted-state.** Проверено: launch ledger/nonce/REDEEMED/output checkpoint — только брокер; Gate — read-only; владелец инициирует через подписанный запрос, не пишет напрямую; `hybrid_research` — без записи; конкурирующих writerов нет.
6. **Разделение immutable bootstrap и mutable ledger.** Проверено: §3.1 разделяет A (immutable bundle, read-only, содержит pinned hashes) и B (mutable trusted-state, запись только брокером); §3.5 объясняет, почему полностью read-only носитель не может быть изменяемым ledger storage.
7. **Согласованность E.9/E.10 с at-most-once launch.** Проверено: модель `CONSUMED/RESERVED → LAUNCH_INTENT → CreateProcess → ...` соблюдается в §3.6 и §5; нет автоматического повторного CreateProcess; после сбоя authorization остаётся consumed; retry требует новой подписи.
8. **E.9 не возвращает consumption к первому RNG шагу.** Проверено: §4.2.1–4.2.2 placement consumption до CreateProcess, а не перед первым RNG/DGP шагом.
9. **E.10 не назначает Gate право записи.** Проверено: §5 ясно — Gate только читатель/верификатор; переход RESERVED→REDEEMED только брокером.
10. **E.11 не смешивает историческое и runtime-время.** Проверено: §6 таблица разделяет OpenTimestamps/M-01 и RFC 3161 TSA; обязательные требования к верификации TSA перечислены; наличие endpoint не утверждается доказательством текущего времени.
11. **Итоговая таблица E.1–E.11 соответствует разделам 2–6.** Проверено §7: каждая строка отражает содержимое соответствующего раздела аддендума.
12. **E.6a–E.6d не изменены.** Проверено: методологический блок не затрагивается.
13. **OWNER_AUTHENTICITY = NOT ESTABLISHED.** Сохранено без изменений (§1 итоговый статус).
14. **Никакое решение не принято от имени владельца.** Все решения остаются OWNER DECISION; аддендум только исправляет формулировки и устраняет противоречия.

### 8.2 Обнаруженные ошибки и исправления

| # | Обнаружено в опубликованном briefing | Исправлено в аддендуме |
|---|---|---|
| 1 | E.4 описывает канонизацию как `json.dumps(sort_keys=True)` + UTF-8 + без пробелов + `ensure_ascii=False` и допускает представление как эквивалент RFC 8785 JCS. | §2: RFC 8785 JCS обязателен; `sort_keys=True` не эквивалентен JCS; обязательна специализированная реализация JCS. |
| 2 | E.4 не указывает отклонение duplicate JSON keys. | §2.2.3: дубликаты ключей отвергаются (fail-closed BLOCK). |
| 3 | E.4 не указывает отклонение NaN/Infinity и недопустимых числовых значений. | §2.2.4: NaN/Infinity и некорректные числа отвергаются. |
| 4 | E.4 не указывает отклонение неизвестных полей, неоднозначного encoding и некорректного представления payload. | §2.2.5: неизвестные поля, не-UTF-8 encoding и некорректный payload отвергаются. |
| 5 | E.4 не утверждает, что подпись и верификация выполняются над идентичными каноническими байтами. | §2.2.6: подпись и верификация над идентичными JCS-байтами; несовпадение → fail-closed BLOCK. |
| 6 | E.7 смешивает неизменяемый Bootstrap и изменяемое trusted-state на одном внешнем носителе. | §3.1: разделение A (immutable bootstrap bundle) и B (mutable trusted-state). |
| 7 | E.7 не определяет, как брокер получает право записи, почему hybrid_research не получает его, где checkpoint, что при отсутствии носителя, почему read-only ≠ mutable ledger. | §3.2–§3.5: определены все пункты; один USB-носитель не declares автоматическим решением всех задач. |
| 8 | E.7 заявляет атомарность «запись в consumed-ID ledger + старт выполнения». | §3.6: отказ отClaims об атомарности между fsync ledger и CreateProcess; модель at-most-once launch attempt, не exactly-once completion. |
| 9 | E.9 помещает consumption «непосредственно перед первым RNG/DGP шагом». | §4.2.1–4.2.2: consumption до CreateProcess; `LAUNCH_INTENT` до единственного CreateProcess. |
| 10 | E.9 представляет ложный выбор между «отдельной Execution Authorization» и её отсутствием. | §4.2.4: отсутствие отдельной Execution Authorization — недопустимый дефект P1, не допустимая реализация. |
| 11 | E.9 не сформулировано как решение владельца об acceptance обязательной отдельной одноразовой Execution Authorization. | §4.2.5: E.9 как решение владельца; отказ означает, что Confirmatory A+B невозможен. |
| 12 | E.10 не согласовано с erratum по 유일한 writer, Gate read-only, CREATED→RESERVED→REDEEMED, crash window NOT ESTABLISHED, одноразовость после перезапуска. | §5: полное согласование с erratum. |
| 13 | E.11 рискует смешением исторического (OpenTimestamps/M-01) и runtime-времени (RFC 3161 TSA); неполные требования к верификации TSA. | §6: строгое разделение; обязательные требования к верификации TSA (8 пунктов); fail-closed BLOCK; наличие endpoint ≠ доказательство текущего времени. |
| 14 | Итоговая таблица E.1–E.11 требует сверки с разделами 2–6. | §7: матрица согласованности сведена с разделами аддендума. |

### 8.3 Оставшиеся NOT ESTABLISHED / NOT VERIFIED условия

- `OWNER_AUTHENTICITY = NOT ESTABLISHED` (сохранено).
- enforceable механизм replay protection (отдельный principal брокера, IPC boundary с проверкой caller identity, запрет прямого запуска runner) — не реализован; не может быть проверен без развёртывания.
- Окно сбоя между запросом Gate и подтверждением брокера — `NOT ESTABLISHED` (ERRATUM §2.3).
- Аутентифицированный источник runtime-времени (RFC 3161 TSA) — отсутствует; `NOT ESTABLISHED` (U3).
- Внешний trusted-state ledger и чекпоинт — не развёрнуты; `NOT ESTABLISHED` (U2).
- Запрет записи `hybrid_research` в authoritative output через NTFS ACL — не настроен; `NOT ESTABLISHED`.
- External trusted bootstrap на носителе владельца — не развёрнут; `EXPECTED_RUNNER_SHA256` отсутствует (U5/BLOCKED).
- Trusted broker под отдельным principal — не развёрнут; не существует службы.
- Owner Trust Root **не готов к исполнению**.

---

## 9. Final unresolved conditions and OWNER_AUTHENTICITY

**OWNER_AUTHENTICITY = NOT ESTABLISHED.**

Не существует криптографически закреплённого доверенного открытого ключа владельца, нет верификации подписи владельца, архитектура корня доверия не развёрнута, trusted broker под отдельным principal не запущен, решения владельца E.1–E.11 не приняты. Никакое подтверждение подлинности владельца не может быть установлено без реализации архитектуры корня доверия, развёртывания trusted broker под отдельным principal, принятия владельцем решений E.1–E.11 и устранения дефектов, указанных в разделах 2–6 исходных документов.

**Owner Trust Root не объявляется готовым к исполнению.**

---

**End of correction addendum.**