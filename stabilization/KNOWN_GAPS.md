# Известные пробелы и дефекты стабилизации

Updated: 2026-08-11

## Блокирующие или удерживающие Release

1. `profile_aware_preflight_engine_candidate_v0_1.py` в immutable rescue старого
   worktree по-прежнему не проходит Python AST и не изменяется. Исправленная
   копия существует только в явно quarantined `legacy-15x11` и не является
   текущим pipeline.
2. Старые live-конфиги с абсолютным путём и Batch 58/60 остаются superseded
   evidence. Новые base-конфиги безопасны для validation, но их visual tuning
   и физическая геометрия ещё не имеют production approval.
3. Product Readiness и Release остаются заблокированы. Per-SKU планировщик уже
   доказывает состав `10 shared + 1 exact-size slide 06` на синтетических файлах,
   но копирование пакета и запись Release-манифеста технически заблокированы.
4. Phase 5 уже доказывает точное выделение 1 см с каждой стороны — 2 см
   суммарно по ширине и высоте, 35×44→33×42 — и разбиение source на девять
   непересекающихся областей. Pure integer-pixel partition теперь доказан, но
   Hero projection и visual QA ещё не приняты.
5. Source-wrap band и фактическая физическая глубина изделия являются разными
   по смыслу полями, но по прямому уточнению пользователя оба равны ровно 1 см.
   Прежнее значение 1.7 см отменено. Числовой конфликт Hero устранён, однако
   side/corner projection, camera mapping и visual QA всё ещё требуют
   отдельного доказательства; один config-параметр `wrap_thickness` не является
   authority.
6. Шесть принятых размеров имеют разные полные и видимые пропорции. До renderer
   unlock восемь заблокированных shared masters
   `01/02/03/04/07/08/09/10` должны быть переработаны в geometry-neutral form и
   отдельно закреплены review/pin. Только точные vertical-конфигурации `05` и
   `11` сейчас закреплены как physical-geometry-neutral, а `06` остаётся
   exact-size частью принятого `10+1`. Exact-SKU promotion shared ID не
   разрешён без отдельного решения, меняющего ten-shared/sixteen-asset
   architecture; молчаливое использование одной фиксированной формы изделия
   также запрещено. Все nonvertical forms остаются uncertified.
7. Two narrow shared-slide certificates now exist, but they do not make the
   full project pass. A candidate digest, caller-supplied hash, changed asset,
   or changed config cannot extend or preserve those certificates.
8. The current input model provides one artwork source while the six accepted
   sizes have different exact ratios. Renderer unlock requires a reviewed
   selected-SKU or six-size source locator; crop, stretch, padding, mirror,
   extrapolation, edge repetition, or invented completion cannot substitute.
9. The path-free Phase 9 contract and isolated Phase 11 locator can prove six
   local raster/geometry/hash pairings, but no real ignored locator or source set
   has been reviewed. Compatibility must not be mislabeled as content or
   provenance approval.
10. Phase 10 binds slide findings to contained template and lighting-template
    hashes. Phase 12 pins only `05/vertical` and `11/vertical` as neutral.
    Phase 15 separately pins the exact current `07/vertical` and `08/vertical`
    bytes as negative geometry-bearing conflicts; changed forms return to
    unproven. Phase 13 rechecks the same asset bytes at point of use, but its
    decoder remains technically locked and grants no content or visual approval.
11. The integrated Phase 16 implementation adds the exact ignore rule and an
    aggregate-only no-write preflight, while the render generator remains
    disconnected. No real locator/source set has been selected or
    content-reviewed. Hydrated PNG is the only supported input; JPEG/WebP and
    reparse/cloud-placeholder sources remain blocked pending a reviewed reader.
12. The selected-SKU-for-all-sizes defect is closed for logical slide `06`: six
    expanded outputs now require six independent exact plans and exact product
    variants. This does not solve source allocation, Hero projection, visual QA,
    or the remaining shared-slide conflicts, so renderer and Release remain
    blocked.
13. Phase 20 records the fixed neutral-redesign treatment and provides only an
    immutable no-I/O planner. Independent review, the staged gate, controlled
    local integration, and all `346/346` post-integration tests passed at commit
    `80711852f96a5066d2a0497361b64ffeca9c32a7`, with no push. None of the eight
    redesigned configs/assets or their future neutral pins exists yet. The
    planner therefore closes no renderer, content, source, visual-QA, or
    Release blocker by itself.

## Закрыто 2026-08-11 без разблокировки production

- Canonical stabilization integration of the exact Phase 5–18 delta is
  complete at local commit
  `4198196f0c54cf42827e7075eed98650c9a76d9e`. Independent review, the corrected
  68-file v2r1 gate, explicit staged safety checks, and `331/331` post-stage
  tests passed. Together with the separate `10/10` focused gate tests, the
  total verified count is `341/341`; the canonical worktree is clean and no
  push occurred. The Phase 17 package is historical evidence only.
- The Phase 18 continuity validator passed independent review, canonical
  integration, and its post-payload run. It can detect index/state drift; it
  still cannot decide a disputed business fact or repair documents
  automatically.
- These closed stabilization items do not resolve the twelve Release blockers
  above and grant no data/source use, profile apply, rendering, OCR, WB action,
  publication, push, or Release permission.

## Важные, но не потеря данных

- `verify_full_face_source_wrap.py` восстановлен из backup и подтверждён заголовком активного `.pyc`, но ещё не выполнен как тест и не включён в active source snapshot.
- `requirements.txt` не закрепляет версии библиотек; lock-файл можно создавать только после проверки рабочего окружения.
- GitHub connector сейчас не видит приватный repository; последний remote-state известен только по локальным cached refs.
- Стабилизационный worktree уже закрывает `.env`, private-key patterns, live
  generator config и `outputs/`. Старые рабочие корни нельзя очищать или bulk-stage,
  потому что их собственное состояние и история остаются небезопасными.
- Source Vault не построен: builder script находится только во внешнем смешанном
  evidence-workspace за пределами канонического worktree, не является authority,
  а подтверждённого готового vault нет.
- Реальный local binding locator, реальные profile workspaces и executable
  runner не создавались. Planned runner/override остаются BLOCKED stubs до
  отдельного reviewed unlock.
- Current source validation is pinned to the accepted matrix facts, but the
  workbook scanner still derives some validation fields from seller-article
  syntax and does not pin complete Upload/WB workbook hashes. Production unlock
  requires explicit Upload columns and reviewed source-file hashes; article
  text remains only the exact join identity.

## Правило обработки

Ни один из этих пробелов не разрешает подменять текущие authority, придумывать данные, снимать Release block или изменять evidence snapshots.
