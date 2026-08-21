# Известные пробелы и дефекты стабилизации

Updated: 2026-08-21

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
6. Шесть принятых размеров имеют разные полные и видимые пропорции. Все десять
   exact current vertical shared masters `01/02/03/04/05/07/08/09/10/11`
   теперь отдельно закреплены как physical-geometry-neutral, а `06` остаётся
   exact-size частью принятого `10+1`. Эти пины не подтверждают composed
   content/visual QA. Exact-SKU promotion shared ID не
   разрешён без отдельного решения, меняющего ten-shared/sixteen-asset
   architecture; молчаливое использование одной фиксированной формы изделия
   также запрещено. Все nonvertical forms остаются uncertified.
7. Ten narrow shared-slide certificates now exist, but they do not unlock the
   full project. A candidate digest, caller-supplied hash, changed asset, or
   changed config cannot extend or preserve those certificates.
8. The missing-source gap is closed at the local preparation layer for all
   `15` selected Artworks: `15` shared masters and `90` deterministic centered
   exact-aspect PNGs pass `45/45` no-render source/routing checks. The locators
   are still disconnected from ordinary renderer execution. Stretch, padding,
   mirror, extrapolation, edge repetition, and invented completion remain
   forbidden. Direct source-use authority is now established for the exact
   byte-pinned all-15 set, but no changed bytes inherit it.
   The repeatable path-redacted provenance observation found all 15 exact
   source hashes and valid JPEG/PNG containers, but no embedded C2PA/JUMBF
   manifest. Signature-backed provenance and external license-audit evidence
   therefore remain unavailable;
   Artwork `2008` also retains a source filename/container mismatch.
   A path-free generator-source integration plan now transport-binds all 16
   source and geometry-policy fingerprints and prepares shared-byte
   revalidation. It does not independently validate the policy hashes and
   remains intentionally disconnected from `project_generator.py` and the
   ordinary entry. Core integration still needs separate explicit authority and
   compatibility review.
9. The actual private one-SKU preflight is `PASS_NO_RENDER`: source integrity
   and exact geometry passed, with one selected and five blocked sizes. Usage
   rights for Artwork `1042` are user-confirmed, while source content review
   and visual QA remain false. Compatibility and usage rights cannot be
   mislabeled as production approval or renderer permission.
10. Phase 10 binds slide findings to contained template and lighting-template
    hashes. All ten exact current vertical shared forms are now neutral-pinned;
    historical `01/02/03/04/07/08/09/10` bytes/configs remain negative
    geometry evidence. Later exact decisions supersede only their respective
    old-byte conflicts. Changed forms return to unproven. Phase 13 rechecks the
    same asset bytes at point of use, but its
    decoder remains technically locked and grants no content or visual approval.
11. The integrated Phase 16 six-size implementation remains unchanged and
    disconnected from rendering. The separate Phase 22 one-SKU selector and
    preflight are `INTEGRATED_LOCAL_NO_PUSH`, and the private locator uses the
    final singular `record` schema. Hydrated PNG is still the only supported
    input; JPEG/WebP and reparse/cloud-placeholder sources remain blocked
    pending a reviewed reader.
12. The selected-SKU-for-all-sizes defect is closed for logical slide `06`: six
    expanded outputs now require six independent exact plans and exact product
    variants. This does not solve source allocation, composed content/visual
    QA, or renderer execution, so renderer and Release remain blocked.
13. Phase 20 records the fixed neutral-redesign treatment and provides only an
    immutable no-I/O planner. Independent review, the staged gate, controlled
    local integration, and all `346/346` post-integration tests passed at commit
    `80711852f96a5066d2a0497361b64ffeca9c32a7`, with no push. Later exact
    decisions complete all eight redesigns; the current planner records ten
    neutral shared forms and zero redesign-required forms. This geometry-only
    completion closes no renderer, content, source, visual-QA, or Release
    blocker by itself.
14. OpenCV `4.14.0` is available only in the versioned isolated target after
    the exact `opencv-python-headless==4.14.0.94` wheel and four synthetic API
    checks passed. The base Python remains `cv2`-absent, and no persistent path
    exposes the isolated target to the generator. Real-image decoder and
    renderer connection remain unreviewed and blocked, as do package emission,
    WB activity, publication, push, and Release.
15. Phase 24 integrates only a locked preparation boundary. The production CLI
    reads no private input and decodes nothing; its portable path/open identity
    checks are partial TOCTOU hardening, not final Win32 handle/AppContainer
    proof. The existing isolated OpenCV target is not a trust anchor. Phase 25
    now has direct user authorization for a separate transient AppContainer,
    self-contained bundle, one fixed synthetic decode, and seven synthetic
    negative-test families, but none of those native steps has executed or
    passed. Real one-shot content inspection remains blocked pending a later
    exact user unlock plus reviewed completed sandbox evidence.
16. Phase 25 R1 is superseded after three P2 findings; R2 fixed those `3/3`
    but is also superseded after one further P2. R3 fixed all `4/4` findings
    and established the exact-copy `420/420` integration baseline, but a staged
    diff-check found one nonsemantic extra EOF blank byte. R3 is superseded
    solely for exact payload hygiene. Immutable 16-file / 191076-byte R4 fixes
    that diff-check finding `1/1`, keeps the other 15 files byte-identical,
    passes `42/42` focused mocked tests plus `14/14` AST parsing, and passes
    final review with `P0/P1/P2 = 0/0/0`. Generator suite cardinality remains
    expected/unchanged at `324`; no fresh R4 full-suite run is claimed. A later
    canonical-status review found one P1 in R4's stale
    isolated/noncanonical-candidate and pending-commit wording. R4 is
    superseded for that wording defect. R5 corrects only the Phase 25 runtime
    `AGENTS.md`, runtime `README.md`, and continuity status wording; preparation
    logic, tests, security semantics, and hard locks are unchanged. R5 is
    integrated by this atomic local commit; no push. The preparation status is
    `PREPARATION_ONLY_NO_NATIVE_EXECUTION`; no operational WinDLL
    backend, downloaded archive, extracted tree, completed external
    manifest/SBOM, created profile, changed ACL, launched worker, or native
    positive/negative result is accepted.
17. Phase 26 R3 is independently approved as immutable preparation-only
    evidence but superseded solely for a staged nonsemantic extra final LF in
    `native_backend.py`. R4 removes exactly that LF (`1958` bytes; SHA-256
    `f59a202...`), keeps the other `16/17` payload files unchanged, and is
    integrated locally by this atomic commit. R1 is rejected
    historical evidence after `P0/P1/P2 = 0/0/3`; R2 fixed those isolated
    findings but is superseded for four canonical-integration blockers:
    isolated-root marker metadata, overly broad AST discovery, a wrong post-
    integration worker-lock root, and stale R1/noncanonical instructions.
    Frozen R3 package/content identity, tests, AST result, and marker/manifest/
    freeze hashes are recorded; review passed `P0/P1/P2 = 0/0/0`. Canonical
    R3 suites passed `370/370 + 77/77 + 19/19 = 466/466`, and its official
    continuity validator returned `PASS_NO_WRITE`. Immutable R4 contains `17`
    marker-bound files / `73853` bytes; marker `9fc...`, manifest `8905...`,
    freeze `d23e...`; focused tests passed `46/46`, AST `15/15`, independent
    review `P0/P1/P2 = 0/0/0`, and staged code mapping is exact `17/17`. The
    fresh R4 canonical suites pass `370/370 + 77/77 + 19/19 = 466/466`, and the
    current official validator returns `PASS_NO_WRITE`. This is not operational
    readiness. CPython SPDX SHA-256 and all
    three exact archive topologies remain `UNSET`; measured/accepted limits,
    external supervisor/Job lifetime, crash-consistent pre-mutation WAL and
    recovery, operational/native backend and workers, exact module/DLL closure,
    causal listener, cleanup evidence, a new immutable package, and explicit
    operational unlock remain Phase 27 blockers.

18. Phase 27 R5 closes the pure supervisor/WAL contract and canonical-mapping
    gate only. R1/R2/R3 are rejected; R4 is superseded solely for canonical
    mapping, with all 16 runtime Python files byte-identical in R5. Frozen R5
    contains `23` marker-bound files / `81292` bytes and `25` package files /
    `85157` bytes; focused `42/42`, AST `21/21`, independent
    `P0/P1/P2 = 0/0/0`, exact mapping, and full safe suites
    `412/412 + 77/77 + 19/19 = 508/508` pass. Protected persistence and
    authentication, live recovery/native ownership, topology/license closure,
    measured limits, operational workers/module/DLL closure, causal evidence,
    and the full operational matrix remain blockers. Phase 28 records the
    separate direct operational authorization, but authority is not readiness:
    Stage A observation, Stage B operational backend/calibration, and the final
    synthetic no-real-image run remain distinct fail-closed gates. Phase 25 is
    still `AUTHORIZED_NOT_YET_EXECUTED`; real/private decode still needs a
    later exact one-shot confirmation.

19. Phase 28 has status `USER_CONFIRMED_AUTHORIZED_NOT_YET_EXECUTED` /
    `TECHNICAL_PREREQUISITES_BLOCKED`. No artifact has been acquired, no
    archive extracted, no bundle built, no profile/ACL/Job/process created, and
    no synthetic native test run. The direct permission is limited to pinned
    official CPython/NumPy/OpenCV inputs, an isolated bundle, a transient
    zero-capability AppContainer, synthetic-only execution, and mandatory
    cleanup/residual proof. Real/private images and every WB, publication,
    Release, or push action remain outside scope.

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
- The Phase 22 exact selector and no-write source preflight passed the staged
  gate and full `368/368` suites and were integrated in the 12-file local commit
  `0448d7ca99fa169b25b4b0e9f295bbd126d8c5f9` without push. The actual private
  run passed integrity and geometry only. A later direct user confirmation
  establishes usage rights for Artwork `1042`; it does not approve content,
  visual QA, render, packaging, WB activity, publication, push, or Release.
- The Phase 23 official-wheel verification, isolated import, and four synthetic
  OpenCV API checks passed without GUI, project/source file I/O, real-image
  decode, render, or OCR. This closes only the isolated dependency-smoke item;
  the base runtime and every execution/Release gate remain unchanged.
- Phase 24 integrated the locked coordinator and strict synthetic PNG ticket at
  local commit `ce20243d53241c0bddf44862dba55ab82c84d558` without push. All
  `378/378` unique safe tests passed, but no private source was read or decoded
  and no content or visual result was approved.
- Phase 25 official artifact selection is verified against primary publication
  facts: normal-GIL CPython `3.13.15` x64 embeddable, NumPy `2.3.5` cp313 x64,
  and headless OpenCV `4.14.0.94` ABI3 x64. This closes only artifact
  selection. Acquisition, extraction, dependency closure, licensing inventory,
  profile isolation, decoder viability, and negative-test evidence remain open.
- These closed stabilization items do not resolve the blocking items
  above and grant no data/source use, profile apply, rendering, OCR, WB action,
  publication, push, or Release permission.

## Важные, но не потеря данных

- `verify_full_face_source_wrap.py` восстановлен из backup и подтверждён заголовком активного `.pyc`, но ещё не выполнен как тест и не включён в active source snapshot.
- `requirements.txt` теперь закрепляет версии, фактически проверенные через
  практический runtime binding. Установка из этого файла по-прежнему не
  разрешена: операционной authority остаются внешние frozen manifests/trees.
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
